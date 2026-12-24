# Troubleshooting

## `GROQ_API_KEY` not found

Copy `.env.example` to `.env`, set your key, and restart the app. Environment variables are read at startup.

## Authentication or rate-limit errors from Groq

Check the key is valid and that you have not exceeded your Groq quota. Wait a minute and retry if rate limited.

## PDF text comes out empty or garbled

Scanned-image PDFs have no embedded text. Run OCR first, or paste the text manually. Password-protected PDFs must be unlocked before upload.

## Fields missing in parsed output

The schema supplies safe defaults (`Not specified`, empty lists) when the source text does not mention a field. Check whether the input actually contains that information.

## Streamlit port already in use

Run `streamlit run app.py --server.port 8502` to use a different port.

## Tests fail to import modules

Run pytest from the repository root so local modules are on the import path: `python -m pytest tests/ -v`.
