"""Planner logic: build the planning prompt and parse the JSON plan. Pure Python."""
import json


def build_prompt(user_input, models):
    model_list = "\n".join(f'- "{k}": {v["role"]}' for k, v in models.items())
    return f"""You are an intelligent AI task orchestrator.
User request: {user_input}

Available specialist models:
{model_list}

Analyze the user's request:
1. If the request is a simple greeting (e.g. 'hello', 'hi'), casual conversation, or a single straightforward question, do NOT split into multiple sub-tasks. Return EXACTLY 1 task assigned to the primary planner model.
2. If the request requires multi-step deliverables or distinct tasks (e.g. concept explanation + code implementation + presentation slides), break it into 2 to 4 distinct sub-tasks and assign each to the best matching specialist model.
3. If more than 4 tasks are needed, distribute them evenly across the active models (e.g. 2 tasks per model).
4. Each instruction must be completely self-contained because models execute independently.
5. If slides are requested, format them slide-by-slide (Slide 1: title, bullet points).

Respond ONLY with valid JSON in this exact format:
{{"tasks": [{{"model": "model_key", "instruction": "what this model should do"}}]}}"""


def parse_plan(plan_text, fallback_instruction, models, planner):
    """Extract the {...} JSON from the reply. On any problem, use one task on the planner."""
    try:
        start, end = plan_text.index("{"), plan_text.rindex("}") + 1
        tasks = json.loads(plan_text[start:end])["tasks"]
        model_keys = list(models.keys())
        for i, t in enumerate(tasks):
            if t.get("model") not in models:
                t["model"] = model_keys[i % len(model_keys)] if model_keys else planner
        return tasks if tasks else [{"model": planner, "instruction": fallback_instruction}]
    except Exception:
        return [{"model": planner, "instruction": fallback_instruction}]
