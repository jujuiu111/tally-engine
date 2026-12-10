# Tally

Tally helps small professional-services firms catch billing mistakes before time entries become client invoices. The Ramp × Berkeley hackathon team built a clickable prototype with partner and employee views, seeded demo data, and a full monthly billing cycle.

🌐 **Live prototype:** https://tally-invoicing.vercel.app

📂 **Figma design:** [figma.com/design/tally](https://www.figma.com/design/eWPRE9opW6vilWvEk4bOZB/Tally--BBS-x-Ramp-Hackathon?node-id=40-4&t=KJivWUrtgT1gvfiF-1)

**[Python billing engine](#tally-engine)** · [Run it locally](#run-locally)

The live demo showcases the browser prototype. The Python engine runs timesheet validation, anomaly detection, and approval-based invoice review locally.

## Table of contents

1. [The problem](#the-problem)
2. [Who it's for](#who-its-for)
3. [Core features](#core-features)
4. [Screenshots](#screenshots)
5. [A walkthrough of the billing cycle](#a-walkthrough-of-the-billing-cycle)
6. [Product decisions](#product-decisions)
7. [Tech stack](#tech-stack)
8. [How it was built](#how-it-was-built)
9. [Architecture](#architecture)
10. [Running it locally](#running-it-locally)
11. [Project structure](#project-structure)
12. [Scope and limitations](#scope-and-limitations)
13. [Tally Engine](#tally-engine)

## The problem

Small professional-services firms (accounting, forensic advisory, consulting) bill clients by the hour. At the end of every month, a partner has to:

- chase employees for timesheets, which arrive late and in different spreadsheet formats
- read hundreds of time entries looking for typos ("20 hours" when someone meant 2), vague descriptions ("emails"), and days that don't add up
- message people to ask what an entry meant, then wait for answers across email and chat
- build and send an invoice per client, hoping nothing slipped through

A single typo can overbill a client by thousands of dollars. Catching it costs the partner hours of unbillable review time, and missing it costs the firm the client's trust.

## Who it's for

| Role | Demo persona | What they need from Tally |
| --- | --- | --- |
| Partner (firm owner or manager) | Vanessa Hart | Know who still owes time, review invoices quickly, and approve them with confidence. Not a billing specialist. |
| Employee (team member) | Nora Chen | Log time with as little friction as possible and answer billing questions in context. |

Use the View as Partner / View as Employee switch in the top bar to move between the two.

## Core features

### 1. Time collection that meets people where they are

- Upload a timesheet (Excel/CSV) or enter hours directly from one shared "Add time" dialog.
- Column mapping: Tally matches spreadsheet columns to its own fields, so each employee can keep their own format.
- Unmatched rows are held, not dropped. If an imported row names a project Tally doesn't know, it waits in "Time waiting for a project" until the partner assigns it.
- Validation and soft warnings while entering time (e.g. a very long day). The employee can confirm a warning, and that confirmation travels with the entry into review.

### 2. Invoice review with Tally

The centerpiece. When the partner opens an invoice, Tally works through each issue it found and turns it into one plain yes/no question:

> Did Nora mean 2 hours, not 20?
> [Change to 2 hours] [20 is correct]

- Issue types: likely hours typos, vague descriptions, days over the firm's daily-hours limit, and warnings the employee already confirmed.
- Every question shows the dollar impact before the partner decides.
- More options lets the partner edit the hours themselves or ask the employee, which sends the question straight into Messages.
- "Tally's reasoning" (collapsed by default) explains in plain sentences how the invoice was built and passes three tie-out checks.
- The invoice itself supports inline edits, "No charge" lines, removals with a reason, and an "Edited by" marker that preserves the original values.

### 3. Partner ↔ employee messaging

- Questions from review land in the employee's Messages with the time entry attached.
- When the employee replies, the partner gets a notification and the flag updates to "Response received".
- Entry and project links in a thread jump to the right table, filtered to the right billing period, with the entry highlighted.
- Per-person unread counts and a notification bell for both roles.

### 4. Team reminders

- Manage Team shows each person's timesheet status for the period: Submitted, Due soon, Not submitted, or Overdue · n days. All statuses are derived from submission data, not set by hand.
- One button, "Remind 2 people", preselects exactly who's outstanding.
- Automatic reminders (1 week before / 1 day before / 1 day after the deadline).
- Projects still missing time can't enter review. Their card offers "Remind Ryan" instead.

### 5. Approve, send and keep a record

- A send-to-client email preview before anything goes out.
- Approved Invoices shows the current cycle first, then a read-only archive of past cycles grouped by month.
- Current and past projects, with "View entries" on past work.

### 6. Firm setup

- New project flow in three steps: client details, assigned team, billing frequency, invoice template, and per-person custom rates.
- Billing rules: rate card, daily-hours threshold presets, scheduled rate changes for next year.
- Team: add and remove members. Integrations: simulated Gmail connect. Data & privacy: clear Tally's working data.
- Personal Profile and Notifications settings for both roles.

## Screenshots

### Partner view

#### Home

The next action first, with review and reminder cards that say exactly what's waiting.

![Partner view — Home](docs/screenshots/partner-home.png)

#### Clients & Projects

Each project's status at a glance. A project still missing time offers "Remind Ryan" instead of "Review invoice".

![Partner view — Clients & Projects](docs/screenshots/partner-projects.png)

#### Time Entries

Every submitted hour in one table, filtered to the current billing period by default, with entries that need review marked.

![Partner view — Time Entries](docs/screenshots/partner-time-entries.png)

#### Invoice Review

![Partner view — Invoice Review](docs/screenshots/partner-invoice-review.png)

#### Manage Team

Who has submitted, who is due soon, and one button to remind everyone outstanding.

![Partner view — Manage Team](docs/screenshots/partner-manage-team.png)

#### Approved Invoices

The current cycle, then a read-only archive of past months.

![Partner view — Approved Invoices](docs/screenshots/partner-approved-invoices.png)

### Employee view

#### Home

Upload this month's timesheet, and see questions from the partner.

![Employee view — Home](docs/screenshots/employee-home.png)

#### Messages

The partner's question arrives with the time entry attached, ready for a reply.

![Employee view — Messages](docs/screenshots/employee-messages.png)

## A walkthrough of the billing cycle

The partner's sidebar mirrors the monthly workflow as a four-step stepper:

```text
Clients & Projects  →  Time Entries  →  Ready for Review  →  Approved Invoices
   set up work          collect time      fix issues           send & archive
A five-minute demo path:
```

Partner Home: see "Review 2 invoices" and "Remind 2 people to submit".

1. Manage Team: send a reminder to the people who are outstanding.
2. Ready for Review: open an invoice and answer Tally's questions. Choose "Ask Nora" on one.
3. Switch to View as Employee: Nora sees the question in Messages and replies.
4. Switch back: the partner is notified, resolves the last question, previews the email, and sends.
5. Approved Invoices: the invoice now sits in the current cycle, above past months.

The demo clock is fixed at June 1, 2025, reviewing May 2025 time, with timesheets due June 3.

## Product decisions

The full record lives in `ITERATIONS.md`. A few that shaped the product:

| Decision | Why |
| --- | --- |
| Questions, not alerts. Each issue is a yes/no question with a before → after preview, instead of a "decimal error" warning. | Partners are not billing specialists. Plain questions with visible consequences lead to faster, safer decisions. |
| Remove copy aggressively. One pass removed 33 strings and rewrote 67, cutting jargon like "flag" and "invoice impact". | Every extra word slowed a non-technical user down. Buttons now name their result ("Change to 2 hours", "Ask Nora"). |
| Incomplete projects can't be reviewed. | An invoice built on missing time is wrong by definition. The product nudges the partner to remind the person instead. |
| Hold unmatched imports instead of failing the upload. | Real spreadsheets are messy. Nothing an employee logged should silently disappear. |
| Upload first, manual entry second. | Most employees already track time in a spreadsheet. Asking them to retype it is the biggest source of late timesheets. |
| Read-only history. | Firms need to answer client questions about past invoices without any risk of editing a closed record. |
| Home leads with the next action, not a dashboard of stats. | Both roles should reach their main job in one click. |
| Accessibility floor. 12px minimum text, WCAG AA contrast, visible focus rings, prefers-reduced-motion respected. | The audience includes older firm owners. Readability is part of trust in a financial tool. |

## Tech stack

| Layer | Choice | Why |
| --- | --- | --- |
| UI framework | React 19 | Component model fits a screen-heavy app with lots of shared pieces (tables, cards, dialogs). |
| Language | TypeScript | A typed data model (Project, Entry, Flag, Invoice) keeps billing math and status logic consistent across 13 pages. |
| Build tool | Vite 6 | Fast dev server with hot reload, simple production build. |
| Routing | React Router 7 | Role-aware routes: partner-only pages redirect employees home and vice versa. Deep links carry state (?invoice=, ?tab=, ?add=enter). |
| Styling | Tailwind CSS v4 + design tokens | All colors, radii, shadows, type sizes and motion live in one file (src/styles/tokens.css), so components carry no raw values. |
| Design system | Light variant of a Stripe-inspired system | Calm, trustworthy look appropriate for a financial tool. |
| Typography | DM Sans (UI) + Doto (numbers and accents) | Clean, readable body text with a distinctive dot-matrix face for figures. |
| Linting | Oxlint | Fast Rust-based linter. |
| Design source | Figma (via the Figma MCP server) | The Figma file is the source of truth for layout, structure and copy. |

There is no backend. All data is seeded in the browser so the prototype can be demoed anywhere with no setup.

## How it was built

- Design in Figma. The team designed 30 desktop screens (1280px) covering both roles, plus a coded prototype layer describing behavior for states that had no frame (follow-up questions, approval, message threads).
- Design to code. The Figma file was read directly through the Figma MCP server, so spacing, copy and structure come from the design file instead of being eyeballed from screenshots. Each Figma frame maps to a page or component (the mapping is recorded in CLAUDE.md).
- AI-assisted engineering. Development used Claude Code as a pair programmer, guided by a project brief (CLAUDE.md) that sets strict rules: which Figma frame to read, never guess a value Figma provides, and log every change.
- Spec v2 features. Features without frames (inline invoice editing, tie-out checks, held import rows, rate schedules, custom time requests) were built from a written spec.
- Restyle and iterate. The app was restyled onto a token-based design system, then refined over 11 rounds of owner feedback: navigation, review panel, messaging, team reminders, settings, and a dedicated copy-reduction pass. Each round is documented with what changed, why, and who it helps in ITERATIONS.md, including ideas that were tried and reverted.
- Verify every change. Every change was checked with a full TypeScript build, and most were checked in the browser.

## Architecture

```text
┌──────────────────────────────────────────────┐
            │ DemoProvider (React context)                 │
            │  · role: partner | employee                  │
            │  · store: projects, entries, flags, invoices,│
            │    messages, notifications, team, prefs      │
            └───────────────┬──────────────────────────────┘
                            │
            ┌───────────────▼──────────────┐
            │ AppShell: Sidebar + Header   │
            │ (role-aware nav, bell, switch)│
            └───────────────┬──────────────┘
                            │ React Router
   ┌──────────┬─────────────┼──────────────┬─────────────┐
   ▼          ▼             ▼              ▼             ▼
 Home     Time Entries   Review / :id   Messages     Settings …
            │               │
            ▼               ▼
      sections/time/*   sections/review/*
```

- One data model (src/data/store.ts) holds seed data and pure helper functions: invoice totals, daily-hours flags, submission status, unread logic, custom rates. Pages read from it rather than duplicating logic.
- Derived, not stored. Statuses like "Overdue · 2 days", "Time missing" and daily-hours flags are computed from the underlying data, so they can't contradict each other.
- Flag copy is generated per issue type in src/sections/review/flagCopy.ts, so every question, explanation and button label follows the same pattern.
- Shared building blocks: one table style (tableStyles.ts), one dialog (Modal.tsx, which returns focus to its trigger on close), one pill, one button set.
- Closed cycles live separately in src/data/history.ts and render read-only.

## Running it locally

These commands apply to the React prototype source. For this checkout, see [TALLY Engine setup](#run-locally).

Requires Node 20+.

```sh
npm install
npm run dev       # start the dev server at http://localhost:5173
npm run build     # type-check and build for production
npm run preview   # serve the production build
npm run lint      # run Oxlint
```

Demo data resets on every page reload.

## Project structure

React prototype source layout.

```text
src/
├── App.tsx                 # role-aware routes
├── components/             # shared UI: AppShell, Sidebar, Header, Modal, Button, Pill, NotificationBell, tableStyles
├── pages/                  # one file per screen (PartnerHome, TimeEntries, InvoiceReview, TeamReminders, …)
├── sections/               # feature pieces grouped by area
│   ├── home/               # Home cards: projects snapshot, review and remind cards
│   ├── time/               # Add time dialog, import, column mapping, entries table and filters
│   ├── review/             # invoice document, review panel, flag copy, Tally's reasoning, send modal
│   ├── team/               # submission stats, team table, reminder modal
│   ├── clients/            # project cards, New project flow
│   ├── messages/           # New message modal
│   └── settings/           # shared settings layout, profile, rate schedule
├── data/
│   ├── store.ts            # data model, seed data, business logic
│   ├── history.ts          # archived billing cycles
│   └── workflow.ts         # sidebar billing stepper
└── styles/tokens.css       # design tokens: color, radius, type scale, motion

CLAUDE.md                   # build brief: Figma frame → component map, rules, change log
ITERATIONS.md               # design iterations: what changed, why, who it helps
docs/screenshots/           # README screenshots of the current app
```

## Scope and limitations

This is a front-end prototype built to test the product experience, not a production system.

- Issue detection is simulated. Flags are seeded, plus a rule-based daily-hours check. A production version would run a model over each entry against the firm's history and billing rules.
- No backend or persistence. Data lives in memory and resets on reload.
- Integrations are simulated. Gmail connect, file import and email sending are mocked.
- Desktop only, matching the 1280px Figma designs.
- Single demo firm (Hartwell & Knox Forensic Advisory) with five team members.

## What's next

- Real AI review: score each entry against the employee's history, the project scope, and firm rules.
- Accounting integrations (QuickBooks) and real email delivery.
- Multi-firm accounts, authentication and permissions.
- Analytics on review time saved and dollars corrected per cycle.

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
