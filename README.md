# TALLY Engine

TALLY Engine is an independent Python backend and Streamlit dashboard for reviewing synthetic timesheets before invoicing. The product idea originated with the team behind the Ramp × Berkeley hackathon project [TALLY](https://github.com/kaiiitlynng/tally). TALLY Engine was implemented independently.

## Hackathon prototype

The team prototype illustrates how employees submit time and how partners resolve billing issues. The [prototype README and screenshot gallery](docs/prototype.md) cover both roles and the full demo cycle.

![Prototype invoice review showing a suggested hours correction and its dollar impact](docs/screenshots/partner-invoice-review.png)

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

## Where to start on the backend

The working Python engine already handles imports in `tally/ingest.py`, anomaly checks in `tally/detect.py`, and billing, approval, and export in `tally/billing.py`. Run the sample walkthrough above to trace one entry through all three.

Start the next milestone by saving review batches in SQLite. Give each batch a stable ID, save its original entries, and record each approved correction as an event with the reviewer, reason, and before/after values. When a batch reopens, reconstruct its current entries from those records and use the existing billing functions to export it. Test this by approving the sample 40-to-4-hour correction, closing and reopening the batch, and checking that the original hours, approved hours, $3,600 decrease, and audit event all survive.

Once that workflow persists, the separate prototype frontend can connect through a small API for importing a batch, viewing its review state, approving a correction, and exporting the invoice. Add role permissions before exposing employee and partner actions to multiple users.

## Planned

Persistent review batches, authenticated reviewers, configurable thresholds, and additional invoice formats. The MVP uses one Streamlit browser session per review. Export the audit before switching to another timesheet or closing the session.

## Verify

```sh
python -m pytest -q
python -m tally.evaluate
git log --oneline
```

Read the [architecture and interview notes](docs/architecture.md) and the [evaluation report](docs/evaluation.md).
