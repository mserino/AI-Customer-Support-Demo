# AI customer support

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
