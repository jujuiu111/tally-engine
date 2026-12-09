# Synthetic evaluation

Run `python -m tally.evaluate` from the project root. The labeled set has 11 current entries and six prior entries. Labels identify expected row-and-rule pairs and independently specify known billing corrections. An entry can carry multiple labels.

| Metric | Result |
| --- | ---: |
| True positives | 7 |
| False positives | 1 |
| False negatives | 1 |
| Precision | 87.5% |
| Recall | 87.5% |
| Original invoice | $8,630.00 |
| Ground-truth invoice | $4,070.00 |
| Gross known financial discrepancy | $4,560.00 |
| Gross discrepancy on correctly flagged rows | $4,480.00 |

The false positive is row 10. “QA handoff” is acceptable in the fixture context but triggers the short-description rule. The false negative is row 11, where the negotiated rate was $100 and the supplied $120 falls within the 25% rate tolerance.

Financial coverage counts each row once when any expected rule is correctly predicted. It measures known discrepancies surfaced for review. The figure uses the labeled corrected values. The detector does not infer the correct amount for every surfaced discrepancy. This small hand-authored fixture exercises rule behavior and cannot estimate performance on real invoices.
