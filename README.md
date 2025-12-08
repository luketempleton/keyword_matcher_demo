# keyword_matcher_demo
# Opportunity Keyword Finder – Web App (Demo Version)

A local Streamlit web application that allows you to:

- Upload an **opportunities dataset - or any text based database that you wish to group by a theme (includes a column with the name 'summary')  ** (CSV or XLSX)
- Provide **keyword themes** using a simple YAML file
- Apply configurable **fuzzy matching** (Strict / Medium / Broad)
- Download the results as an Excel file and a text summary

Why This Exists:

This project solves a common problem: quickly filtering large qualitative based datasets by thematic relevance. Instead of manual review, analysts can define themes in YAML and let the tool automatically surface matching rows using fuzzy keyword scoring. The demo here illustrates the underlying logic in a simple, self-contained web app.

---

## ✨ Features

- Upload `.csv` or `.xlsx` files
- Use a YAML file to define themes and their keywords
- Fuzzy matching with three strictness levels
- Generates:
  - A filtered table of matched rows
  - A summary of matches by theme
  - A summary of top entities
  - Downloadable Excel workbook
  - Downloadable text summary

All processing happens locally on your machine via `http://localhost:8501`.

---

## 🧠 How It Works

The app consists of:

- A **Streamlit UI** (`web_app/streamlit_app.py`) for:
  - File upload
  - YAML input / upload
  - Match strictness selection
  - Triggering the analysis
  - Downloading outputs

- A **matching engine** (`web_app/engine.py`) that:
  - Loads the dataset with pandas
  - Loads YAML themes from a file or text input
  - Normalises and combines text fields
  - Performs fuzzy matching with RapidFuzz
  - Builds:
    - A matched dataset
    - Summary by theme
    - Summary of top entities
  - Writes results into an in-memory Excel file and a text report

---

## 📦 Installation & Running

Clone the repository and set up a virtual environment:

```bash
git clone https://github.com/<YOUR-USERNAME>/keyword_matcher_demo.git
cd keyword_matcher_demo

python3 -m venv .venv
source .venv/bin/activate  # macOS / Linux
# .venv\Scripts\Activate.ps1  # Windows PowerShell

pip install --upgrade pip
pip install -r requirements.txt

python -m streamlit run web_app/streamlit_app.py

