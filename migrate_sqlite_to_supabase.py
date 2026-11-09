
import os
import sqlite3
from pathlib import Path

import psycopg2
from psycopg2 import sql
from dotenv import load_dotenv


# ==========================================
# CONFIGURATION
# ==========================================


BASE_DIR = Path(__file__).resolve().parent
SQLITE_DB = BASE_DIR / "students.db"
load_dotenv(BASE_DIR / ".env", override=True)
SUPABASE_DB_URL = os.getenv("SUPABASE_DB_URL")

TABLES = [
    "students",
    "timetables",
    "faculty",
    "holidays",
    "library_books",
    "campus_locations",
    "announcements",
    "assignments",
    "attendance",
    "student_queries",
    "password_reset_requests",
    "college_info",
    "campus_content",
    "placement_companies",
    "college_events",
    "assignment_submissions",
    "faculty_requests",
    "faculty_access_requests",
]


# ==========================================
# VALIDATE CONFIGURATION
# ==========================================

def validate_configuration():

    if not SQLITE_DB.exists():
        raise FileNotFoundError(
            f"SQLite database not found: {SQLITE_DB}"
        )

    if not SUPABASE_DB_URL:
        raise ValueError(
            "SUPABASE_DB_URL missing from .env file"
        )


# ==========================================
# CONNECT TO DATABASES
# ==========================================

def migrate():

    validate_configuration()

    sqlite_conn = sqlite3.connect(str(SQLITE_DB))
    sqlite_conn.row_factory = None

    pg_conn = None

    try:

        print("\n========== DATABASE CONNECTION ==========")

        pg_conn = psycopg2.connect(
            SUPABASE_DB_URL,
            sslmode="require",
            connect_timeout=15
        )

        print("SUCCESS: Connected to Supabase!")
        print("SUCCESS: Connected to SQLite!")

        with pg_conn.cursor() as pg_cursor:

            # ==================================
            # STEP 1: MIGRATION PRECHECK
            # ==================================

            print("\n========== MIGRATION PRECHECK ==========")

            migration_data = {}

            for table in TABLES:

                sqlite_cursor = sqlite_conn.execute(
                    f'PRAGMA table_info("{table}")'
                )

                sqlite_columns = [
                    column[1]
                    for column in sqlite_cursor.fetchall()
                ]

                if not sqlite_columns:
                    raise Exception(
                        f"SQLite table missing: {table}"
                    )

                pg_cursor.execute(
                    """
                    SELECT column_name
                    FROM information_schema.columns
                    WHERE table_schema = 'public'
                    AND table_name = %s
                    ORDER BY ordinal_position
                    """,
                    (table,)
                )

                pg_columns = [
                    row[0] for row in pg_cursor.fetchall()
                ]

                if not pg_columns:
                    raise Exception(
                        f"Supabase table missing: {table}"
                    )

                if set(sqlite_columns) != set(pg_columns):
                    raise Exception(
                        f"Column mismatch in table: {table}\n"
                        f"SQLite: {sqlite_columns}\n"
                        f"PostgreSQL: {pg_columns}"
                    )

                sqlite_count = sqlite_conn.execute(
                    f'SELECT COUNT(*) FROM "{table}"'
                ).fetchone()[0]

                pg_cursor.execute(
                    sql.SQL("SELECT COUNT(*) FROM {}").format(
                        sql.Identifier("public", table)
                    )
                )

                pg_count = pg_cursor.fetchone()[0]

                print(
                    f"{table}: SQLite={sqlite_count} | "
                    f"Supabase={pg_count}"
                )

                # Prevent accidental duplicate migration.
                if pg_count != 0:
                    raise Exception(
                        f"ABORTED: {table} already contains "
                        f"{pg_count} PostgreSQL records. "
                        "No migration performed."
                    )

                migration_data[table] = {
                    "columns": sqlite_columns,
                    "count": sqlite_count
                }

            print("\nPRECHECK PASSED!")
            print("All target tables are empty.")
            print("All table columns match.")

            # ==================================
            # STEP 2: MIGRATE DATA
            # ==================================

            print("\n========== STARTING MIGRATION ==========")

            total_records = 0

            for table in TABLES:

                columns = migration_data[table]["columns"]

                rows = sqlite_conn.execute(
                    f'SELECT * FROM "{table}"'
                ).fetchall()

                if not rows:
                    print(f"SKIPPED: {table} (0 records)")
                    continue

                insert_query = sql.SQL(
                    "INSERT INTO {} ({}) VALUES ({})"
                ).format(
                    sql.Identifier("public", table),

                    sql.SQL(", ").join(
                        sql.Identifier(col)
                        for col in columns
                    ),

                    sql.SQL(", ").join(
                        sql.Placeholder()
                        for _ in columns
                    )
                )

                pg_cursor.executemany(
                    insert_query.as_string(pg_conn),
                    rows
                )

                migrated_count = len(rows)
                total_records += migrated_count

                print(
                    f"SUCCESS: {table} - "
                    f"{migrated_count} records migrated"
                )

            # ==================================
            # STEP 3: RESET AUTO-INCREMENT
            # ==================================

            print("\n========== RESETTING SEQUENCES ==========")

            for table in TABLES:

                columns = migration_data[table]["columns"]

                if "id" not in columns:
                    continue

                pg_cursor.execute(
                    "SELECT pg_get_serial_sequence(%s, %s)",
                    (f"public.{table}", "id")
                )

                sequence = pg_cursor.fetchone()[0]

                if not sequence:
                    continue

                pg_cursor.execute(
                    sql.SQL("SELECT MAX(id) FROM {}").format(
                        sql.Identifier("public", table)
                    )
                )

                max_id = pg_cursor.fetchone()[0]

                if max_id is not None:

                    pg_cursor.execute(
                        "SELECT setval(%s, %s, true)",
                        (sequence, max_id)
                    )

                    print(
                        f"Sequence updated: {table} "
                        f"(next ID: {max_id + 1})"
                    )

            # ==================================
            # STEP 4: VERIFY MIGRATION
            # ==================================

            print("\n========== VERIFYING DATA ==========")

            for table in TABLES:

                sqlite_count = migration_data[table]["count"]

                pg_cursor.execute(
                    sql.SQL("SELECT COUNT(*) FROM {}").format(
                        sql.Identifier("public", table)
                    )
                )

                pg_count = pg_cursor.fetchone()[0]

                if sqlite_count != pg_count:
                    raise Exception(
                        f"VERIFICATION FAILED: {table}\n"
                        f"SQLite={sqlite_count}, "
                        f"Supabase={pg_count}"
                    )

                print(
                    f"VERIFIED: {table} "
                    f"({pg_count} records)"
                )

        # Commit only after all checks succeed.
        pg_conn.commit()

        print("\n========================================")
        print("       MIGRATION SUCCESSFUL!")
        print("========================================")
        print(f"Total records migrated: {total_records}")
        print("All records verified successfully.")
        print("Your SQLite data is now in Supabase.")
        print("========================================\n")

    except Exception as error:

        if pg_conn:
            pg_conn.rollback()

        print("\n========== MIGRATION FAILED ==========")
        print(str(error))
        print("All PostgreSQL migration changes rolled back.")
        print("Your original SQLite database is unchanged.")

    finally:

        sqlite_conn.close()

        if pg_conn:
            pg_conn.close()


# ==========================================
# RUN MIGRATION
# ==========================================

if __name__ == "__main__":
    migrate()
