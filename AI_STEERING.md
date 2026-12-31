# How AI was steered
Built with Claude. Requirements and data came from me; the code was written by the AI.

| My direction | What changed |
|---|---|
| Four features: typo search, telling companies apart, filters, no-match help | First Flask version with sample data (the AI assumed Indian companies) |
| Use my companies.csv | Fields matched to the file; type and address removed; test searches showed noisy matches, so the AI raised the threshold from 72 to 80 |
| Assessment criteria; design for launch on filesure.in | Redesigned page, input limits, paging, shareable URLs, split modules, tests |

## What I checked and changed myself
(Add your own observations here.)
