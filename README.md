# StudyFlow AI — AI Learning Assistant

A Python learning assistant that creates day-by-day study plans, tracks completed lessons, and stores progress locally. It includes an offline demo mode so the full UI can be tested without an LLM API call.

## Features
- Streamlit dashboard and learning-plan interface
- Gemini structured JSON generation (requires a Gemini API key and available quota)
- Offline demo plan generation for development and demos
- Pydantic models and validation
- JSON-based local progress storage

## Setup

```bash
python -m venv .venv
```

Activate the environment, then install dependencies:

```bash
# Windows PowerShell
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and add your Gemini API key. Never commit `.env`.

## Run the UI

```bash
streamlit run streamlit_app.py
```

Choose **Offline demo** in the sidebar to test without using the Gemini API. Choose **Gemini** to generate a plan using the configured API key.

## Run the command-line version

```bash
python main.py
```

## Project structure

```text
AIStudyAssistant/
├── app/
│   ├── __init__.py
│   ├── ai_service.py
│   ├── assistant.py
│   ├── models.py
│   ├── storage.py
│   └── tools.py
├── data/
├── streamlit_app.py
├── main.py
├── requirements.txt
├── .env.example
└── .gitignore
```
