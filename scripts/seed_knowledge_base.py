"""Upsert Markdown knowledge into the database selected by DATABASE_URL."""

from collections import Counter

from scripts.load_knowledge_base import load


def main() -> None:
    # Validate every file before opening a database connection.
    rows = load()
    from app import db

    with db.connect() as conn:
        # db.connect uses autocommit; explicitly make the seed atomic.
        with conn.transaction():
            with conn.cursor() as cursor:
                cursor.executemany(
                    """
                    insert into knowledge_base (section, title, content)
                    values (%s, %s, %s)
                    on conflict (section, title) do update
                      set content = excluded.content, updated_at = now()
                    """,
                    rows,
                )
    for section, count in Counter(row[0] for row in rows).items():
        print(f"{section}: {count} entries")
    print(f"Seeded {len(rows)} entries.")


if __name__ == "__main__":
    main()
