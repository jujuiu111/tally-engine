# TALLY Engine

TALLY Engine is an independent Python backend and Streamlit dashboard for reviewing synthetic timesheets before invoicing. The product idea originated with the team behind the Ramp × Berkeley hackathon project [TALLY](https://github.com/kaiiitlynng/tally). TALLY Engine was implemented independently.

## Run locally

Use Python 3.12 from this directory.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Sample data opens by default. Under **Review entries**, select row 2, enter 4 hours, and provide a reviewer name and reason. Check the approval box and apply the change. The current invoice decreases by $3,600. The **Export** tab provides the invoice CSV and audit JSON.

For uploads, use synthetic CSV, XLSX, or XLS files. Map the six fields in the dashboard. Use ISO dates or native Excel date cells, plain decimal numbers, and one currency (USD). Historical uploads use canonical headers. See [sample timesheet](data/timesheet.csv) and [sample history](data/history.csv).

The app runs with built-in explanations. To enable optional OpenAI explanations, copy `.env.example` to `.env`, enter your API key locally, and enable API explanations in the sidebar. The API call runs only when you request an explanation. The response is advisory text. Keep `.env` local.

## Implemented

- CSV and first-sheet Excel ingestion, editable column mapping, and row-level validation.
- Decimal billing, versioned approvals, line exclusion and restoration, invoice CSV, and audit JSON.
- Rules for decimal errors, exact duplicates, excessive daily hours, unusual rates, and vague tasks. Historical comparisons use earlier records for the same employee and project.
- Synthetic fixtures, reproducible evaluation, and automated backend and dashboard tests.

## Planned

Persistent review batches, authenticated reviewers, configurable thresholds, and additional invoice formats. The MVP uses one Streamlit browser session per review. Export the audit before switching to another timesheet or closing the session.

## Verify

```sh
python -m pytest -q
python -m tally.evaluate
git log --oneline
```

Read the [architecture and interview notes](docs/architecture.md) and the [evaluation report](docs/evaluation.md).
