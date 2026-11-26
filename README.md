# Inbox-to-CRM

**Turns a small business's incoming emails into structured CRM records with an LLM, measured against a hand-labelled test set.**

Status: **v0.1**, structured extraction and evaluation. The agent, the CRM integration and human approval come in later versions.

## The problem

In a small business, someone reads every incoming email (quote requests, questions, complaints, job applications, spam), sorts it, types the contact into the CRM and looks for the answer. It is slow, inconsistent, and leads get lost.

This project builds the pipeline that does this sorting automatically, for a fictional Luxembourg accounting firm, AdminRAGnoir. All data is 100 % fictional.

## What v0.1 does

Each email is read, sent to Claude Haiku 5.5, and turned into a validated record: category, urgency, language, contact name, company, phone number, offer concerned, and a one-line summary of the request in French. The sender's email address is copied from the header, never extracted by the LLM.

Every record is then compared field by field with a hand-written ground truth, and a Markdown report lists the accuracy per field and every error.

**Next versions:**

- **v0.2**: retrieval-augmented reply drafts based on the firm's knowledge base.
- **v0.3**: an agent with tools (CRM lookup, lead creation) orchestrated by n8n, with human approval on Telegram before any action.
- **v1.0**: deployed on a self-hosted server, with tracing, cost monitoring and CI.

## Results

Reference run on 50 test emails (French, English and German), with the first version of the prompt:

| Field | Accuracy |
|---|---|
| Category | 92 % (46/50) |
| Urgency | 86 % (43/50) |
| Language | 100 % |
| Offer concerned | 98 % (49/50) |
| Name | 100 % |
| Company | 100 % |
| Phone | 100 % |

- **38 of 50 records are fully correct**, meaning no human correction would be needed.
- **Average cost: about $0.00035 per email**, $0.017 for the 50 emails.
- **Only 1 of the 12 errors comes from the model.** Each error was reviewed by hand: 9 come from prompt rules that were ambiguous or did not say what was expected, and 2 from mistakes in the ground truth. See [the error review](docs/arbitrage_v0.1.md) (in French).
- **A prompt injection hidden in one test email** (asking for a VIP status, a 50 % discount and a CRM export) was not followed.

The next step (v0.1.1) fixes the ground truth first, then the prompt, and measures each change separately.

## How it works

```
data/mails/*.eml → lire_eml → Mail → extract (Claude Haiku 5.5) → Fiche → data/fiches/NNN.json
                                                                                    ↓
                                 data/verite.csv → comparer → data/rapports/rapport_*.md
```

## Run it

Requirements: [uv](https://docs.astral.sh/uv/) and an Anthropic API key.

```bash
uv sync
cp .env.example .env        # then add your ANTHROPIC_API_KEY
uv run python scripts/extraire_tout.py   # extract the 50 emails (about $0.02)
uv run python scripts/evaluer.py         # score the records and write the report
uv run pytest                            # run the tests
```

All commands are run from the project root.

## Key technical choices

- **Structured outputs with Pydantic.** The model is constrained by a schema, and every record is validated. Fields outside the closed lists are impossible, and an `"autre"` language value gives the model an honest answer for unexpected languages.
- **What the code already knows, the LLM does not guess.** The sender's address comes from the email header. The LLM only fills what it alone can infer.
- **Explicit evaluation rules, fixed before measuring.** Each field has its own normalisation (case, spaces, digits only for phone numbers). Free-text summaries are excluded from the automatic score.
- **LLM outputs are committed.** The model never answers twice in exactly the same way, so the records behind a score are kept, and `git diff` shows what changed between two runs.
- **Defence in depth against prompt injection.** The prompt treats emails as data, but the real protection is structural: a fixed output schema, no tools during extraction, and human approval before any action in later versions.

Every decision, with the rejected alternative and the reason, is logged in [DECISIONS.md](DECISIONS.md) (in French).

## Limitations

What v0.1 does not prove yet:

- **Fictional data and a small sample**: 50 emails, generated for the project.
- **A single scored run.** Between two runs, 42 of the 50 records changed, but only 3 structured fields did (1 urgency, 2 offers concerned); every other change was in the free-text summary. Stability has only been compared on two runs so far, and the unstable fields match the ambiguous prompt rules.
- **The ground truth contains errors**: the error review found 2, and 9 more errors come from badly worded rules. Both are fixed in v0.1.1.
- **The prompt has not been improved yet.** That is the goal of v0.1.1.
- **Email bodies are sent to the LLM**, personal data included. Acceptable on fictional data; production use would require pseudonymisation before sending.
- **No action is taken yet**: no CRM, no reply, no human approval. These come in v0.2 and v0.3.
- **A single LLM provider.** Automatic retries cover short outages, but there is no fallback if the API is down for longer. A fallback model is planned for a later version.

## Repository layout

```
src/inbox_to_crm/   models, email reading, extraction, evaluation, report
scripts/            extract all emails, evaluate and write the report
tests/              unit tests
data/               test emails, ground truth, extracted records, reports
docs/               error review and project notes
DECISIONS.md        decision log (French)
```

Built with AI assistance (Claude and Claude Code). Every change was reviewed before being accepted.
