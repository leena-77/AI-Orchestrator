"""The plan -> execute -> combine flow. No Streamlit code: progress goes through callbacks."""
import time

from planner import build_prompt, parse_plan

GREETINGS = {
    "hi", "hello", "hey", "salam", "assalam o alaikum", "assalamualaikum",
    "how are you", "who are you", "what can you do", "help",
    "test", "hy", "hlo", "kia hal hai", "kya haal hai", "good morning", "good evening"
}


def is_simple_greeting(text: str) -> bool:
    clean = text.strip().lower().rstrip("?!., ")
    return clean in GREETINGS or (len(clean.split()) <= 2 and clean.split()[0] in {"hi", "hello", "hey", "salam"})


def run(registry, user_input, say=print, warn=print):
    """Returns (tasks, results).
    say(text): progress messages. warn(text): model failure messages."""
    if is_simple_greeting(user_input):
        tasks = [{"model": registry.planner, "instruction": f"Respond helpfully and warmly to: {user_input}"}]
    else:
        say(f"Analyzing intent with {registry.planner}...")
        try:
            plan_text = registry.ask_retry(registry.planner, build_prompt(user_input, registry.models), json_mode=True)
        except Exception:
            # Fallback to safe ask if JSON mode or planner call glitches
            plan_text, _ = registry.safe_ask(registry.planner, build_prompt(user_input, registry.models))

        tasks = parse_plan(plan_text, user_input, registry.models, registry.planner)

    if len(tasks) == 1 and not is_simple_greeting(user_input):
        say(f"Direct response via {tasks[0]['model']}...")
    elif len(tasks) > 1:
        say(f"Orchestrating {len(tasks)} sub-tasks across specialist models...")

    results = []
    for i, t in enumerate(tasks, 1):
        if len(tasks) > 1:
            say(f"Task {i}/{len(tasks)} running on {t['model']}...")
        t0 = time.time()
        out, used = registry.safe_ask(
            t["model"],
            t["instruction"],
            on_error=lambda n, e: warn(f"{n} failed: {e}"),
        )
        results.append(
            {
                "model": used,
                "instruction": t["instruction"],
                "output": out,
                "secs": round(time.time() - t0, 1),
            }
        )
    return tasks, results
