"""Settings only: models, planner preference, API endpoints. Edit model names here."""

# Provider: "gemini" | "openrouter" | "mistral"
# The planner picks from these keys, so the "role" text matters.
ALL_MODELS = {
    "gemini-planner": {
        "provider": "gemini",
        "name": "Google Gemini 3.5 Flash",
        "id": "gemini-3.5-flash-lite",
        "role": "intent orchestration, fast direct answers, and summaries",
    },
    "gemini-coder": {
        "provider": "gemini",
        "name": "Google Gemini 3.1 Flash",
        "id": "gemini-3.1-flash-lite",
        "role": "code implementation, algorithms, and technical tasks",
    },
    "nemotron-550b": {
        "provider": "openrouter",
        "name": "Nvidia Nemotron 550B",
        "id": "nvidia/nemotron-3-ultra-550b-a55b:free",
        "role": "in-depth reasoning, critical analysis, and detailed writing",
    },
    "gemini-slides": {
        "provider": "gemini",
        "name": "Google Gemini 3.1 Flash",
        "id": "gemini-3.1-flash-lite",
        "role": "slide-by-slide presentation decks and structured outlines",
    },
}

# Primary planner preference: Gemini Flash-Lite is fastest and free
PLANNER_PREFERENCE = ["gemini-planner", "gemini-coder", "nemotron-550b", "gemini-slides"]

BASE_URLS = {
    "mistral": "https://api.mistral.ai/v1",
    "openrouter": "https://openrouter.ai/api/v1",
}

# Keep low: failed free-tier calls can still count against daily quotas.
MAX_RETRIES = 2
