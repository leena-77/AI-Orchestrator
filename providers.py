"""Talks to the APIs. No Streamlit code here, so it can be reused or tested on its own."""
import re
import time

from google import genai
from google.genai import types
from openai import OpenAI

from config import ALL_MODELS, BASE_URLS, MAX_RETRIES, PLANNER_PREFERENCE


def strip_think(text):
    """Some models (e.g. Qwen) put <think>...</think> in the output; remove it."""
    return re.sub(r"<think>.*?</think>", "", text or "", flags=re.DOTALL).strip()


class Registry:
    """Builds clients from the keys you have and exposes ask / ask_retry / safe_ask."""

    def __init__(self, keys):
        self.clients = {}
        if keys.get("mistral") and keys["mistral"].strip():
            self.clients["mistral"] = OpenAI(api_key=keys["mistral"].strip(), base_url=BASE_URLS["mistral"])
        if keys.get("openrouter") and keys["openrouter"].strip():
            self.clients["openrouter"] = OpenAI(api_key=keys["openrouter"].strip(), base_url=BASE_URLS["openrouter"])
        if keys.get("gemini") and keys["gemini"].strip():
            self.clients["gemini"] = genai.Client(api_key=keys["gemini"].strip())

        self.models = {k: v for k, v in ALL_MODELS.items() if v["provider"] in self.clients}
        self.planner = next(
            (k for k in PLANNER_PREFERENCE if k in self.models),
            next(iter(self.models), None),
        )

    @property
    def ready(self):
        return bool(self.models)

    def ask(self, name, prompt, json_mode=False):
        m = self.models[name]
        if m["provider"] == "gemini":
            cfg = types.GenerateContentConfig(response_mime_type="application/json") if json_mode else None
            r = self.clients["gemini"].models.generate_content(model=m["id"], contents=prompt, config=cfg)
            return r.text
        extra = {"response_format": {"type": "json_object"}} if json_mode else {}
        r = self.clients[m["provider"]].chat.completions.create(
            model=m["id"],
            messages=[{"role": "user", "content": prompt}],
            **extra,
        )
        content = getattr(r.choices[0].message, "content", "") or ""
        return strip_think(content)

    def ask_retry(self, name, prompt, json_mode=False, tries=MAX_RETRIES):
        for i in range(tries):
            try:
                return self.ask(name, prompt, json_mode)
            except Exception:
                if i == tries - 1:
                    raise
                time.sleep(2)

    def safe_ask(self, name, prompt, on_error=None):
        """Try the chosen model, then the planner, then any other active model.
        Returns (text, label). on_error(model_name, exception) is called on each failure."""
        seen, last_err = set(), None
        for n in [name, self.planner, *self.models]:
            if n in seen:
                continue
            seen.add(n)
            try:
                return self.ask_retry(n, prompt), (n if n == name else f"{n} (fallback)")
            except Exception as e:
                last_err = e
                if on_error:
                    on_error(n, e)
        raise last_err
