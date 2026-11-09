
import os
import sqlite3
import psycopg2
from psycopg2 import sql
from dotenv import load_dotenv

from pathlib import Path

load_dotenv(override=True)

BASE_DIR = Path(__file__).resolve().parent
SQLITE_DB = BASE_DIR / "students.db"

SUPABASE_DB_URL = os.getenv("SUPABASE_DB_URL")

if not SUPABASE_DB_URL:
    raise ValueError("SUPABASE_DB_URL is missing from .env")



def migrate():

    if not SQLITE_DB.exists():
        raise FileNotFoundError("students.db not found")

  if not SUPABASE_DB_URL:
    raise ValueError("Supabase database URL is missing")

    sqlite_conn = sqlite3.connect(str(SQLITE_DB))
    sqlite_conn.execute("PRAGMA integrity_check")

    pg_conn = None

    try:
        pg_conn = psycopg2.connect(
    SUPABASE_DB_URL,
    sslmode="require",
    connect_timeout=15
)
        pg_cursor = pg_conn.cursor()

        sqlite_cursor = sqlite_conn.cursor()

        sqlite_cursor.execute("""
            SELECT name FROM sqlite_master
            WHERE type='table'
            AND name NOT LIKE 'sqlite_%'
            ORDER BY name
        """)

        tables = [row[0] for row in sqlite_cursor.fetchall()]

        print("\n===== MIGRATION PRECHECK =====")

        # Check every destination table and column.
        for table in tables:

            pg_cursor.execute("""
                SELECT column_name
                FROM information_schema.columns
                WHERE table_schema = 'public'
                AND table_name = %s
            """, (table,))

            pg_columns = {row[0] for row in pg_cursor.fetchall()}

            sqlite_cursor.execute(
                f'PRAGMA table_info("{table}")'
            )

            sqlite_columns = {
                row[1] for row in sqlite_cursor.fetchall()
            }

            if not pg_columns:
                raise Exception(f"Missing PostgreSQL table: {table}")

            if sqlite_columns != pg_columns:
                raise Exception(f"Column mismatch: {table}")

            pg_cursor.execute(
                sql.SQL("SELECT COUNT(*) FROM {}.{}").format(
                    sql.Identifier("public"),
                    sql.Identifier(table)
                )
            )

            destination_count = pg_cursor.fetchone()[0]

            if destination_count != 0:
                raise Exception(
                    f"{table} is not empty. "
                    "Migration cancelled to prevent duplicates."
                )

        print("All destination tables are empty.")
        print("All column names match.")

        # All data is transferred inside one transaction.
        print("\n===== STARTING MIGRATION =====")

        total_records = 0
        transferred = {}

        for table in tables:

            sqlite_cursor.execute(
                f'SELECT * FROM "{table}"'
            )

            columns = [
                description[0]
                for description in sqlite_cursor.description
            ]

            insert_query = sql.SQL(
                "INSERT INTO {}.{} ({}) "
                "OVERRIDING SYSTEM VALUE VALUES ({})"
            ).format(
                sql.Identifier("public"),
                sql.Identifier(table),
                sql.SQL(", ").join(
                    sql.Identifier(col) for col in columns
                ),
                sql.SQL(", ").join(
                    sql.Placeholder() for _ in columns
                )
            )

            table_count = 0

            while True:
                rows = sqlite_cursor.fetchmany(500)

                if not rows:
                    break

                pg_cursor.executemany(insert_query, rows)
                table_count += len(rows)

            transferred[table] = table_count
            total_records += table_count

            print(f"Transferred {table}: {table_count} records")

        # Update auto-generated ID sequences.
        for table in tables:

            pg_cursor.execute(
                "SELECT pg_get_serial_sequence(%s, %s)",
                (f"public.{table}", "id")
            )

            sequence = pg_cursor.fetchone()[0]

            if sequence:
                pg_cursor.execute(
                    sql.SQL("SELECT MAX({}) FROM {}.{}").format(
                        sql.Identifier("id"),
                        sql.Identifier("public"),
                        sql.Identifier(table)
                    )
                )

                max_id = pg_cursor.fetchone()[0]

                if max_id is not None:
                    pg_cursor.execute(
                        "SELECT setval(%s, %s, true)",
                        (sequence, max_id)
                    )

        # Verify transferred record counts.
        print("\n===== VERIFYING MIGRATION =====")

        for table, expected_count in transferred.items():

            pg_cursor.execute(
                sql.SQL("SELECT COUNT(*) FROM {}.{}").format(
                    sql.Identifier("public"),
                    sql.Identifier(table)
                )
            )

            actual_count = pg_cursor.fetchone()[0]

            if actual_count != expected_count:
                raise Exception(
                    f"Verification failed for {table}: "
                    f"expected {expected_count}, got {actual_count}"
                )

            print(f"VERIFIED: {table} = {actual_count}")

        # Commit only after all checks succeed.
        pg_conn.commit()

        print("\n================================")
        print("MIGRATION COMPLETED SUCCESSFULLY")
        print("Total records:", total_records)
        print("Total tables:", len(tables))
        print("================================")

    except Exception as error:

        if pg_conn:
            pg_conn.rollback()

        print("\nMIGRATION FAILED")
        print("Reason:", str(error))
        print("PostgreSQL transaction rolled back.")

    finally:

        sqlite_conn.close()

        if pg_conn:
            pg_conn.close()


if __name__ == "__main__":
    migrate()
