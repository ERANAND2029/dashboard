# Airbnb Listings - Monterrey Dashboard

Interactive Plotly Dash dashboard visualizing Airbnb property locations in Monterrey by minimum nights and price range.

## Local Setup

```bash
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

Then open http://127.0.0.1:8006 in your browser.

## Deploy on Render

1. Push this repository to GitHub.
2. On [Render](https://render.com/), create a **New Web Service** (or **New Blueprint** using `render.yaml`) connected to your repo.
3. Use these settings:
   - **Runtime**: Python
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:server`
