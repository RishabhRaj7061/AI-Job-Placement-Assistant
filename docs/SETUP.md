# Setup

## Prerequisites

- Python 3.10 or newer
- A Groq API key

## Install

```bash
git clone https://github.com/RishabhRaj7061/AI-Job-Placement-Assistant.git
cd AI-Job-Placement-Assistant
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Configure

```bash
cp .env.example .env
```

Edit `.env` and set `GROQ_API_KEY` to your own key.

## Run

```bash
streamlit run app.py
```

Then open the local URL Streamlit prints (usually http://localhost:8501).

## Verify

```bash
python -m pytest tests/ -v
```
