# Paige - PaperLeaf Books Support

A customer-support chat agent built with Python, Google ADK, Gemini Flash-Lite and Streamlit.

## Files
- `paige/agent.py` - Paige's instructions, guardrails and the `create_ticket` tool (ADK `root_agent`)
- `paige/faq.py` - loads the FAQ Google Sheet (CSV) when the agent starts; `faq_cache.csv` is a backup copy
- `paige/tickets_store.py` - saves tickets (TKT-1001, TKT-1002...) to `tickets.csv`
- `app.py` - Streamlit website (passcode, chat bubbles, suggested questions, tickets sidebar)
- `test_tricky.py` - sends tricky messages to Paige and prints her replies

## Run on a laptop
Put `GOOGLE_API_KEY=...` and `APP_PASSCODE=...` in `.env`, then:
```
.venv\Scripts\python.exe -m streamlit run app.py
.venv\Scripts\adk.exe web
```

## Deploy (Streamlit Community Cloud)
Main file: `app.py`. Secrets:
```
GOOGLE_API_KEY = "your key"
APP_PASSCODE = "your passcode"
```
