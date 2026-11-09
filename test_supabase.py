
import os
import psycopg2
from dotenv import load_dotenv

load_dotenv(override=True)

print("Checking Supabase configuration...")
print("Host:", os.getenv("SUPABASE_HOST"))
print("User:", os.getenv("SUPABASE_USER"))
print("Password configured:", bool(os.getenv("SUPABASE_DB_PASSWORD")))

try:
    conn = psycopg2.connect(
        host=os.getenv("SUPABASE_HOST"),
        port=int(os.getenv("SUPABASE_PORT")),
        dbname=os.getenv("SUPABASE_DATABASE"),
        user=os.getenv("SUPABASE_USER"),
        password=os.getenv("SUPABASE_DB_PASSWORD"),
        sslmode="require",
        connect_timeout=15
    )

    print("SUCCESS: Connected to Supabase!")

    cursor = conn.cursor()
    cursor.execute("SELECT current_database(), current_user")
    print("Database details:", cursor.fetchone())

    cursor.close()
    conn.close()

except Exception as e:
    print("Connection failed:", type(e).__name__)
    print(str(e))
