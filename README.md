# AI Orchestrator

A small Streamlit app where one model **plans** and specialist models **execute**.
The planner splits your request into sub-tasks, assigns each one to the best available model,
and the results are combined in a glassmorphism chat UI.

Providers (all have free tiers): **Mistral**, **OpenRouter**, **Google Gemini**.
You only need one key; the app uses whichever models your keys unlock.
If a model fails, the task falls back to another active model and the error is shown.

## Project structure

| File | Purpose |
|---|---|
| `app.py` | Streamlit entry point, wires the modules together |
| `config.py` | Models, planner preference, API URLs |
| `providers.py` | API clients, `ask` / retry / fallback (no Streamlit code) |
| `planner.py` | Planner prompt and JSON plan parsing |
| `orchestrator.py` | Plan -> execute -> combine flow |
| `ui.py` | Hero card, badges, chat rendering |
| `sidebar.py` | API key inputs and model panel |
| `styles.css` | Glassmorphism styling |

## Setup

```bash
pip install -r requirements.txt
cp keys.env.example keys.env      # then paste your keys into keys.env
streamlit run app.py
```

Keys can also be pasted in the sidebar. Never commit `keys.env` (it is in `.gitignore`).

## Get free API keys

- Mistral: console.mistral.ai (Experiment plan, phone verification, no card)
- OpenRouter: openrouter.ai/keys (free models are limited per day)
- Gemini: aistudio.google.com/apikey

## Notes

- Model IDs change often. Edit them in `config.py`, or use the "List ... models" buttons in the sidebar.
- Free tiers have rate limits; one request makes several API calls (1 planner + 2 to 4 workers).
