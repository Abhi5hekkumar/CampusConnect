# GNIT College Help Desk — Updated Streamlit package

This package contains the revised full application code based on the supplied `app.py`.
It retains the existing student, faculty, administrator, chatbot, voice, attendance,
timetable, assignments, library, announcements, campus information, placement,
submission, and account-security features.

## Important before replacing your project

1. Back up your complete current project folder.
2. **Keep your existing `students.db` (if using local SQLite), `faqs.csv`, `campus_images/`, and `screenshots/`.** These files/data were not part of the code upload and are not included in this package.
3. Replace your existing `app.py` with this package's `app.py`.
4. Replace/update `requirements.txt` with this package's requirements.
5. Keep your existing Streamlit secrets and `.env` private; do not copy secrets into GitHub.
6. Install dependencies and run the app using the commands below.

## Run locally (Mac/Linux)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Run locally (Windows)

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

## Configuration

Create a local `.env` from `.env.example`, or set values in Streamlit Cloud's **Secrets**.

- `GROQ_API_KEY`: enables AI responses and Groq audio transcription. Without it, the portal still loads, but AI features are disabled.
- `TURSO_DATABASE_URL` and `TURSO_AUTH_TOKEN`: configure the Turso/libSQL database. If both are absent, local SQLite (`students.db`) is used.
- `ADMIN_USERNAME` and `ADMIN_PASSWORD`: creates the administrator account if it does not exist. The configured password is synchronized at startup only when it does not match the existing password.
- `SMTP_*`: optional password-reset email settings.

Do not commit `.env`, Streamlit secrets, or any student database.

## What was repaired

- Unified SQLite and Turso row handling so query results support `row['column']` consistently.
- Normalized database connections and closed connections when their context ends.
- Database schema/admin/public-information initialization is cached once per Streamlit process instead of running on every interaction.
- Administrator password hashing is no longer repeated on each Streamlit rerun.
- FAQ loading is cached and gracefully handles a missing or malformed FAQ file.
- Missing Groq configuration no longer prevents the rest of the portal from opening.
- User-facing email/chatbot errors no longer expose raw technical details.
- Increased local SQLite connection timeout slightly for better tolerance of brief locks.

## Database/data preservation

The application does not delete or recreate your existing database. Schema additions use `CREATE TABLE IF NOT EXISTS` and `ALTER TABLE` checks. Still, test against a backup first before deploying to a production database.

## GitHub cleanup

The included `.gitignore` excludes local databases, credentials, Python caches, virtual environments, and old phase backup files. Review your Git history before publishing: removing a secret from the latest commit does not remove it from previous commits.
