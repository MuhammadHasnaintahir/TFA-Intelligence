# TFA Intelligence

A local ERP reporting demo for a fictional textile business. Explore six inventory items and five purchase orders through a FastAPI dashboard and English or Roman Urdu keyword prompts.

## Quick start on Windows

Install Python 3.11 or 3.12. Open PowerShell in the folder containing this README.

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn backend.main:app
```

Open http://127.0.0.1:8000/ or explore http://127.0.0.1:8000/docs. Stop with Ctrl+C.

## Try these reports

| Question | Expected result |
| --- | --- |
| Kitna stock kam hai? | Cotton yarn needs 18 units, packing cartons 15 and indigo dye 12. |
| Stock value | PKR 462,050 at unit cost |
| Vendor spend | Loom Works leads with PKR 118,000. |
| Business overview | Five orders total PKR 280,000. |

Shortfall is the quantity required to reach each item's minimum. It does not account for outstanding deliveries. Vendor bars are relative to the largest vendor.

## How it works

The browser fetches GET /api/dashboard. FastAPI runs two fixed SQL reports in memory using SQLite and a one-row DUAL view. POST /api/chat accepts a JSON body such as `{"question":"Vendor spend"}`. Keywords select a report. All figures come from SQL and Python.

### Optional local AI

Start an OpenAI-compatible local server in LM Studio at http://127.0.0.1:1234 and load a model. In PowerShell set the actual model ID before launching the backend.

```powershell
$env:TFA_MODEL = "your-local-model-id"
.\.venv\Scripts\python.exe -m uvicorn backend.main:app
```

The server sends a report summary to the local model for one suggested action. Review AI suggestions before acting. If the model is unavailable, the underlying report still works. The environment variable is read from the shell. The example file is for reference only.

### Oracle APEX

For a separate demo, create two Classic Report regions and paste the contents of database/demo.sql and database/purchases.sql into their respective SQL Query sources. Each query contains synthetic rows. The Python app has no live Oracle connection. There is no APEX application export in this repository.

## Tests

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

This demo has no login. Keep it on localhost and use synthetic data only. For GitHub, upload the extracted project files with README.md at the repository root. Exclude virtual environments, credentials and company exports.
