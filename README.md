# Tally

Tally helps small professional-services firms catch billing mistakes before time entries become client invoices. The Ramp × Berkeley hackathon team built a clickable prototype with partner and employee views, seeded demo data, and a full monthly billing cycle.

🌐 **Live prototype:** https://tally-invoicing.vercel.app

📂 **Figma design:** [figma.com/design/tally](https://figma.com/design/tally)

[Original team repository](https://github.com/kaiiitlynng/tally)

## Original prototype table of contents

1. [The problem](https://github.com/kaiiitlynng/tally#the-problem)
2. [Who it's for](https://github.com/kaiiitlynng/tally#who-its-for)
3. [Core features](https://github.com/kaiiitlynng/tally#core-features)
4. [Screenshots](https://github.com/kaiiitlynng/tally#screenshots)
5. [A walkthrough of the billing cycle](https://github.com/kaiiitlynng/tally#a-walkthrough-of-the-billing-cycle)
6. [Product decisions](https://github.com/kaiiitlynng/tally#product-decisions)
7. [Tech stack](https://github.com/kaiiitlynng/tally#tech-stack)
8. [How it was built](https://github.com/kaiiitlynng/tally#how-it-was-built)
9. [Architecture](https://github.com/kaiiitlynng/tally#architecture)
10. [Running it locally](https://github.com/kaiiitlynng/tally#running-it-locally)
11. [Project structure](https://github.com/kaiiitlynng/tally#project-structure)
12. [Scope and limitations](https://github.com/kaiiitlynng/tally#scope-and-limitations)

## The prototype

Employees upload or enter time and answer questions about individual entries. Partners check submissions, review flagged invoice lines, preview the dollar impact of corrections, and open approved invoices from previous billing cycles. The demo uses seeded browser data and simulated integrations.

### Try the billing cycle

1. Open the live prototype in **View as Partner** and select **Ready for Review**.
2. Open an invoice and review the suggested change from 20 hours to 2. The preview shows the line amount changing from $12,400 to $1,240.
3. Use **More options** to ask the employee about the entry. Switch to **View as Employee** and reply in **Messages**.
4. Switch back to the partner view, finish the review, and find the invoice under **Approved Invoices**.

Read the [full prototype README](docs/prototype.md) for the product decisions, architecture, and demo limitations.

## Screenshots

### Partner home

![Partner home](docs/screenshots/partner-home.png)

### Clients and projects

![Clients and projects](docs/screenshots/partner-projects.png)

### Time entries

![Time entries](docs/screenshots/partner-time-entries.png)

### Invoice review

![Invoice review](docs/screenshots/partner-invoice-review.png)

### Approved invoices

![Approved invoices](docs/screenshots/partner-approved-invoices.png)

### Manage team

![Manage team](docs/screenshots/partner-manage-team.png)

### Employee home

![Employee home](docs/screenshots/employee-home.png)

### Employee messages

![Employee messages](docs/screenshots/employee-messages.png)

## TALLY Engine

This repository contains an independent Python implementation of timesheet ingestion, anomaly detection, and approval-based invoice review. Run the Streamlit dashboard below to try it with synthetic data.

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
