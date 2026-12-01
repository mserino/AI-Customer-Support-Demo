# AI customer support

A course from [Datalumina](https://learn.datalumina.com/docs/customer-support-automation)

An AI customer support app that reads Gmail messages, answers questions using a
knowledge base, and escalates complex issues to a human.

Built around the fictional Harbor & Pine store, the application combines
Anthropic models with Python decision rules to handle product questions,
troubleshooting, and support requests. Supabase PostgreSQL stores tickets,
messages, processing events, and knowledge-base entries.

## How it works

1. The poller checks Gmail for inbox messages without the `ai-processed` label.
2. Guards skip messages sent by the support account, automated replies, and bulk mail.
3. A classifier identifies the topic, customer language, and need for human help.
4. A support agent reads relevant knowledge-base sections and drafts a response.
5. Python rules decide whether to send the answer or escalate the request.
6. The app replies in the original Gmail thread and records the outcome in the database.

Escalated conversations receive an acknowledgement and the `needs-human` label.
The bot skips further messages in those threads until a colleague removes the
label. Replacement and shipping actions are recorded as proposals for a human;
the app does not fulfill orders or issue refunds.

## Project structure

- `app/poller.py` — recurring inbox polling and error logging.
- `app/pipeline.py` — message processing, replies, and ticket updates.
- `app/gmail.py` and `app/guards.py` — Gmail integration and message filtering.
- `app/ai/` — classification, agent tools, structured outputs, and decision rules.
- `app/db.py` — PostgreSQL queries and knowledge-base access.
- `app/main.py` — FastAPI application with a `/health` endpoint.
- `knowledge_base/` — editable Markdown support content.
- `scripts/` — Gmail setup utilities and knowledge-base loading and seeding.
- `supabase/migrations/` — database schema migrations.

## Running the poller

The project uses Python 3.13 or newer and `uv`. Configure `.env` with the Gmail
OAuth credentials, `DATABASE_URL`, and `ANTHROPIC_API_KEY`. Apply the database
migration and seed the knowledge base before processing customer messages.
The Anthropic API account needs available credits.

```bash
uv sync
uv run python -m app.poller
```

The poller sends real email replies through the configured Gmail account.
Use a dedicated test inbox while developing. Set `POLL_INTERVAL_SECONDS` in
`.env` to adjust the polling frequency, and stop the process with Ctrl+C.

## Knowledge base

The six files in `knowledge_base/` contain the Harbor & Pine example policies
from the [Datalumina knowledge-base lesson](https://learn.datalumina.com/docs/customer-support-automation/knowledge-base),
restated for this project. Each `##` heading becomes one database entry; the
filename without `.md` is its section identifier.

These are tutorial policies, so customize them before using them for a real business.

The two scripts have separate responsibilities:

- `scripts/load_knowledge_base.py` parses and validates the Markdown locally.
  Running it prints counts without loading settings or accessing the database.
- `scripts/seed_knowledge_base.py` loads those entries and inserts or updates
  the `knowledge_base` table in one transaction, using `DATABASE_URL` from the
  application settings. It does not create tables or apply migrations.

When ready, run these commands from the project root:

```bash
# Optional local preview (no database connection):
uv run python -m scripts.load_knowledge_base

# Write the entries to the configured database:
uv run python -m scripts.seed_knowledge_base
```

Before seeding, configure `.env` and apply the existing database migration to
the intended database. The table needs its unique `(section, title)` constraint.

Expected counts are 3 brand-and-tone, 2 escalation-rules, 5 paddle-boards,
3 returns-and-warranty, 4 shelving, and 3 shipping entries: 20 total.

Repeated seeds update matching entries, including edits previously made in a
dashboard. Renaming or removing a Markdown entry does not remove its old
database row. Once dashboard editing is in use, manage content there unless
you intentionally want to restore the file versions.

The application reads stored content with `app.db.list_sections()` and
`app.db.get_section(section)`.
