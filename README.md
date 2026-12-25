# Lead Router — inbox → CRM with duplicate detection

Demo for the "AI agent for business workflow" gig. Invented data only.

Takes inbound emails (JSONL), extracts lead fields, scores them, dedupes
against the existing CRM, and routes each to the right pipeline stage.
Fails safe: unparseable emails go to `review_queue.jsonl`, never dropped.

## Run

```bash
python lead_router.py --inbox sample_inbox.jsonl --crm crm.json
```

## What it demonstrates

- Field extraction (name, company, email, intent) via regex/heuristics
- Duplicate detection: exact email match + fuzzy name+company match
- Scoring: budget signals, urgency words, company size hints
- Routing: hot → `crm.hot`, warm → `crm.warm`, review → review queue
- Idempotent: running twice produces zero duplicates

## Files

- `lead_router.py` — the agent
- `sample_inbox.jsonl` — 8 invented inbound emails (incl. 2 duplicates,
  1 ambiguous, 1 spam-ish)
- `crm.json` — pre-existing contacts (2 overlap with inbox = dedupe test)

## More demos

- [demo-lead-router](https://github.com/MilanSharma/demo-lead-router) — inbox → CRM lead routing with dedupe + scoring
- [demo-invoice-extractor](https://github.com/MilanSharma/demo-invoice-extractor) — invoice data extraction with validation
- [demo-support-chatbot](https://github.com/MilanSharma/demo-support-chatbot) — support chatbot with error recovery + human handoff

Built by Milan Sharma — AI automation, Python, n8n.
