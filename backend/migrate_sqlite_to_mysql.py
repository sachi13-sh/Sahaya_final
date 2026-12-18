import os

from sqlalchemy import MetaData, create_engine, func, select
from sqlalchemy.engine import Engine

from app.database import Base, DATABASE_URL, engine
from app import models  # noqa: F401


def migrate(source_url: str, target_engine: Engine) -> None:
    source_engine = create_engine(source_url, pool_pre_ping=True)
    try:
        with source_engine.connect() as source:
            if source_engine.dialect.name != "sqlite":
                raise RuntimeError("The source database must be SQLite.")

            source_metadata = MetaData()
            source_metadata.reflect(bind=source)
            missing_tables = set(Base.metadata.tables) - set(source_metadata.tables)
            if missing_tables:
                raise RuntimeError(
                    "Source database is missing tables: "
                    + ", ".join(sorted(missing_tables))
                )

            Base.metadata.create_all(bind=target_engine)
            with target_engine.connect() as target:
                populated_tables = [
                    table.name
                    for table in Base.metadata.sorted_tables
                    if target.execute(
                        select(func.count()).select_from(table)
                    ).scalar_one()
                ]
            if populated_tables:
                raise RuntimeError(
                    "Target database is not empty. Refusing to duplicate or "
                    "overwrite data in: "
                    + ", ".join(populated_tables)
                )

            migrated_counts = []
            with target_engine.begin() as target:
                for table in Base.metadata.sorted_tables:
                    rows = source.execute(
                        select(source_metadata.tables[table.name])
                    ).mappings().all()
                    if rows:
                        target.execute(table.insert(), [dict(row) for row in rows])
                    migrated_counts.append((table.name, len(rows)))

            for table_name, count in migrated_counts:
                print(f"{table_name}: migrated {count} rows")
    finally:
        source_engine.dispose()


def main() -> None:
    if engine.dialect.name != "mysql":
        raise SystemExit(
            "Set DATABASE_URL to a MySQL connection URL before running migration."
        )

    source_url = os.getenv("SOURCE_DATABASE_URL", "sqlite:///./sahaya.db")
    migrate(source_url, engine)
    print("Migration complete.")


if __name__ == "__main__":
    main()
