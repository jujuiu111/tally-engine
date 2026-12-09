# Tally hackathon prototype

This page records the team’s front-end demo. Its React architecture, setup commands, and feature descriptions apply to the prototype. See the [TALLY Engine README](../README.md) for the Python application.

Tally checks a small firm's time entries before they go out as client invoices. It catches billing mistakes, explains each one in plain English, and lets the partner fix it in one click.

Built for the Ramp x BBS Hackathon. Tally is a working, clickable front-end prototype with two roles (partner and employee), seeded demo data, and a full monthly billing cycle you can walk through end to end.

[Live prototype](https://tally-invoicing.vercel.app) · [Figma design reference](https://figma.com/design/tally) · [Original team repository](https://github.com/kaiiitlynng/tally)

Invoice review: Tally asks "Did Nora mean 2 hours, not 20?" and shows the $12,400 → $1,240 impact


## The problem

Small professional-services firms (accounting, forensic advisory, consulting) bill clients by the hour. At the end of every month, a partner has to:

chase employees for timesheets, which arrive late and in different spreadsheet formats
read hundreds of time entries looking for typos ("20 hours" when someone meant 2), vague descriptions ("emails"), and days that don't add up
message people to ask what an entry meant, then wait for answers across email and chat
build and send an invoice per client, hoping nothing slipped through
A single typo can overbill a client by thousands of dollars. Catching it costs the partner hours of unbillable review time, and missing it costs the firm the client's trust.


## Who it's for

Role	Demo persona	What they need from Tally
Partner (firm owner or manager)	Vanessa Hart	Know who still owes time, review invoices quickly, and approve them with confidence. Not a billing specialist.
Employee (team member)	Nora Chen	Log time with as little friction as possible and answer billing questions in context.
Use the View as Partner / View as Employee switch in the top bar to move between the two.


## Core features

1. Time collection that meets people where they are
Upload a timesheet (Excel/CSV) or enter hours directly from one shared "Add time" dialog.
Column mapping: Tally matches spreadsheet columns to its own fields, so each employee can keep their own format.
Unmatched rows are held, not dropped. If an imported row names a project Tally doesn't know, it waits in "Time waiting for a project" until the partner assigns it.
Validation and soft warnings while entering time (e.g. a very long day). The employee can confirm a warning, and that confirmation travels with the entry into review.
2. Invoice review with Tally
The centerpiece. When the partner opens an invoice, Tally works through each issue it found and turns it into one plain yes/no question:

Did Nora mean 2 hours, not 20?
[Change to 2 hours] [20 is correct]

Issue types: likely hours typos, vague descriptions, days over the firm's daily-hours limit, and warnings the employee already confirmed.
Every question shows the dollar impact before the partner decides.
More options lets the partner edit the hours themselves or ask the employee, which sends the question straight into Messages.
"Tally's reasoning" (collapsed by default) explains in plain sentences how the invoice was built and passes three tie-out checks.
The invoice itself supports inline edits, "No charge" lines, removals with a reason, and an "Edited by" marker that preserves the original values.
3. Partner ↔ employee messaging
Questions from review land in the employee's Messages with the time entry attached.
When the employee replies, the partner gets a notification and the flag updates to "Response received".
Entry and project links in a thread jump to the right table, filtered to the right billing period, with the entry highlighted.
Per-person unread counts and a notification bell for both roles.
4. Team reminders
Manage Team shows each person's timesheet status for the period: Submitted, Due soon, Not submitted, or Overdue · n days. All statuses are derived from submission data, not set by hand.
One button, "Remind 2 people", preselects exactly who's outstanding.
Automatic reminders (1 week before / 1 day before / 1 day after the deadline).
Projects still missing time can't enter review. Their card offers "Remind Ryan" instead.
5. Approve, send and keep a record
A send-to-client email preview before anything goes out.
Approved Invoices shows the current cycle first, then a read-only archive of past cycles grouped by month.
Current and past projects, with "View entries" on past work.
6. Firm setup
New project flow in three steps: client details, assigned team, billing frequency, invoice template, and per-person custom rates.
Billing rules: rate card, daily-hours threshold presets, scheduled rate changes for next year.
Team: add and remove members. Integrations: simulated Gmail connect. Data & privacy: clear Tally's working data.
Personal Profile and Notifications settings for both roles.

## Screenshots

### Partner home

![Partner home](screenshots/partner-home.png)

### Clients and projects

![Clients and projects](screenshots/partner-projects.png)

### Time entries

![Time entries](screenshots/partner-time-entries.png)

### Invoice review

![Invoice review](screenshots/partner-invoice-review.png)

### Approved invoices

![Approved invoices](screenshots/partner-approved-invoices.png)

### Manage team

![Manage team](screenshots/partner-manage-team.png)

### Employee home

![Employee home](screenshots/employee-home.png)

### Employee messages

![Employee messages](screenshots/employee-messages.png)


## A walkthrough of the billing cycle

The partner's sidebar mirrors the monthly workflow as a four-step stepper:

Clients & Projects  →  Time Entries  →  Ready for Review  →  Approved Invoices
   set up work          collect time      fix issues           send & archive
A five-minute demo path:

Partner Home: see "Review 2 invoices" and "Remind 2 people to submit".
Manage Team: send a reminder to the people who are outstanding.
Ready for Review: open an invoice and answer Tally's questions. Choose "Ask Nora" on one.
Switch to View as Employee: Nora sees the question in Messages and replies.
Switch back: the partner is notified, resolves the last question, previews the email, and sends.
Approved Invoices: the invoice now sits in the current cycle, above past months.
The demo clock is fixed at June 1, 2025, reviewing May 2025 time, with timesheets due June 3.


## Product decisions

The full record lives in ITERATIONS.md. A few that shaped the product:

Decision	Why
Questions, not alerts. Each issue is a yes/no question with a before → after preview, instead of a "decimal error" warning.	Partners are not billing specialists. Plain questions with visible consequences lead to faster, safer decisions.
Remove copy aggressively. One pass removed 33 strings and rewrote 67, cutting jargon like "flag" and "invoice impact".	Every extra word slowed a non-technical user down. Buttons now name their result ("Change to 2 hours", "Ask Nora").
Incomplete projects can't be reviewed.	An invoice built on missing time is wrong by definition. The product nudges the partner to remind the person instead.
Hold unmatched imports instead of failing the upload.	Real spreadsheets are messy. Nothing an employee logged should silently disappear.
Upload first, manual entry second.	Most employees already track time in a spreadsheet. Asking them to retype it is the biggest source of late timesheets.
Read-only history.	Firms need to answer client questions about past invoices without any risk of editing a closed record.
Home leads with the next action, not a dashboard of stats.	Both roles should reach their main job in one click.
Accessibility floor. 12px minimum text, WCAG AA contrast, visible focus rings, prefers-reduced-motion respected.	The audience includes older firm owners. Readability is part of trust in a financial tool.

## Tech stack

Layer	Choice	Why
UI framework	React 19	Component model fits a screen-heavy app with lots of shared pieces (tables, cards, dialogs).
Language	TypeScript	A typed data model (Project, Entry, Flag, Invoice) keeps billing math and status logic consistent across 13 pages.
Build tool	Vite 6	Fast dev server with hot reload, simple production build.
Routing	React Router 7	Role-aware routes: partner-only pages redirect employees home and vice versa. Deep links carry state (?invoice=, ?tab=, ?add=enter).
Styling	Tailwind CSS v4 + design tokens	All colors, radii, shadows, type sizes and motion live in one file (src/styles/tokens.css), so components carry no raw values.
Design system	Light variant of a Stripe-inspired system	Calm, trustworthy look appropriate for a financial tool.
Typography	DM Sans (UI) + Doto (numbers and accents)	Clean, readable body text with a distinctive dot-matrix face for figures.
Linting	Oxlint	Fast Rust-based linter.
Design source	Figma (via the Figma MCP server)	The Figma file is the source of truth for layout, structure and copy.
There is no backend. All data is seeded in the browser so the prototype can be demoed anywhere with no setup.


## How it was built

Design in Figma. The team designed 30 desktop screens (1280px) covering both roles, plus a coded prototype layer describing behavior for states that had no frame (follow-up questions, approval, message threads).
Design to code. The Figma file was read directly through the Figma MCP server, so spacing, copy and structure come from the design file instead of being eyeballed from screenshots. Each Figma frame maps to a page or component (the mapping is recorded in CLAUDE.md).
AI-assisted engineering. Development used Claude Code as a pair programmer, guided by a project brief (CLAUDE.md) that sets strict rules: which Figma frame to read, never guess a value Figma provides, and log every change.
Spec v2 features. Features without frames (inline invoice editing, tie-out checks, held import rows, rate schedules, custom time requests) were built from a written spec.
Restyle and iterate. The app was restyled onto a token-based design system, then refined over 11 rounds of owner feedback: navigation, review panel, messaging, team reminders, settings, and a dedicated copy-reduction pass. Each round is documented with what changed, why, and who it helps in ITERATIONS.md, including ideas that were tried and reverted.
Verify every change. Every change was checked with a full TypeScript build, and most were checked in the browser.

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
One data model (src/data/store.ts) holds seed data and pure helper functions: invoice totals, daily-hours flags, submission status, unread logic, custom rates. Pages read from it rather than duplicating logic.
Derived, not stored. Statuses like "Overdue · 2 days", "Time missing" and daily-hours flags are computed from the underlying data, so they can't contradict each other.
Flag copy is generated per issue type in src/sections/review/flagCopy.ts, so every question, explanation and button label follows the same pattern.
Shared building blocks: one table style (tableStyles.ts), one dialog (Modal.tsx, which returns focus to its trigger on close), one pill, one button set.
Closed cycles live separately in src/data/history.ts and render read-only.

## Running it locally

Requires Node 20+.

npm install
npm run dev       # start the dev server at http://localhost:5173
npm run build     # type-check and build for production
npm run preview   # serve the production build
npm run lint      # run Oxlint
Demo data resets on every page reload.


## Project structure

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

Issue detection is simulated. Flags are seeded, plus a rule-based daily-hours check. A production version would run a model over each entry against the firm's history and billing rules.
No backend or persistence. Data lives in memory and resets on reload.
Integrations are simulated. Gmail connect, file import and email sending are mocked.
Desktop only, matching the 1280px Figma designs.
Single demo firm (Hartwell & Knox Forensic Advisory) with five team members.

## What's next

Real AI review: score each entry against the employee's history, the project scope, and firm rules.
Accounting integrations (QuickBooks) and real email delivery.
Multi-firm accounts, authentication and permissions.
Analytics on review time saved and dollars corrected per cycle.
