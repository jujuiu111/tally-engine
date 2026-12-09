# Architecture

```mermaid
flowchart LR
    Upload["CSV / Excel"] --> Parse["Pandas table + manual mapping"]
    Parse --> Validate["Pydantic validation"]
    Validate --> Original["Immutable original entries"]
    History["Earlier employee/project records"] --> Detect["Deterministic rules"]
    Original --> Review["Approved changes"]
    Review --> Detect
    Detect --> Advisory["Rule or optional LLM explanation"]
    Review --> Export["Invoice CSV and audit JSON"]
```

## Key decisions

**Pandas and Pydantic own different boundaries.** Pandas represents imported tables and handles Excel parsing. CSV records are checked for exact field counts before they enter the DataFrame, so an extra cell cannot silently shift mapped values. Pydantic validates field types, bounds, and decimal precision. A batch with a validation error cannot enter review. Source row IDs refer to record positions with headers at row 1. CSV cells retain text through parsing, including leading zeros in identifiers. Excel identifiers with leading zeros should be stored as text.

**Rounding happens on each invoice line.** Billing uses Decimal and rounds half up to cents before summing. A negative correction delta means the current amount goes down. Line exclusion contributes zero. These conventions make the total reproducible and ensure amounts reconcile with exported line items. The invoice contains USD line items across the supplied projects, without taxes or discounts.

**Rules provide evidence and suggested changes.** Duplicates use exact employee, project, date, numeric values, and normalized description. The first occurrence is kept as a candidate original. Daily hours sum across projects and flag every line when the total exceeds 12. Short or generic descriptions get a completeness flag. Historical comparisons require at least three earlier rows for the same employee and project. Decimal rules check powers of ten against a 15% band around the historical median. The rate rule flags changes above the largest of four median absolute deviations, 25% of the median, or $10. Median and median absolute deviation reduce the effect of isolated historical outliers. Dollar effects use the same line calculator and may overlap. Daily and description flags leave the amount unspecified because their corrections depend on human evidence.

**Approvals are the only mutation path.** A frozen original and change overlay preserve the initial validated values. Each committed correction records the original, prior and new state, reviewer, UTC timestamp, reason, and signed dollar delta. CSV output escapes formula-like text. The MVP audit is append-only through the review API and downloadable within the session. It is session-scoped and the reviewer name is self-reported. Source files remain the record of raw formatting and unmapped columns.

**Optional AI is isolated.** The provider receives rule evidence and verification guidance. Returned text has no tools and no connection to corrections, export, or billing. Missing keys and provider failures use the same local guidance. Detection and invoice export therefore remain reproducible offline.

## Interview walkthrough

Start with row 2 in the sample. Prior Atlas work clusters around 4 hours for this employee. The detector flags the 40-hour entry for decimal and daily-hours review. The editor previews the signed effect using the billing function. An explicit approval records the correction and triggers a rerun. Rules then use the updated line and the invoice export still reconciles to the audit delta.

A useful scaling discussion is how to move the overlay and events into a database transaction with a batch identifier and revision check while retaining the pure billing and detector functions. The evaluation also shows a threshold tradeoff through one concise legitimate description and one contract discrepancy below the rate threshold.
