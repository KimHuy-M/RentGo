# Development API

Use a disposable PostgreSQL 16 database. From the repository root set DATABASE_URL to its PostgreSQL connection URI in your environment. Never commit credentials. Apply database/001.sql once, then database/002.sql once with psql -X -v ON_ERROR_STOP=1. Use a separate restricted runtime database account in deployment.

    python -m pip install -r backend/requirements.txt
    python -m uvicorn backend.app:app --host 127.0.0.1

Open http://127.0.0.1:8000/docs. Register with international phone and a password of 12–128 characters. Log in and enter the returned bearer token in Authorize. Sessions expire after 12 hours. For a trusted first administrator only, a database operator must verify the account and insert its UUID into rentgo.membership with role admin. Never expose that operation publicly. The admin can grant owner rights to a separate registered account. Weekdays run Monday 1 through Sunday 7. Use timezone-aware timestamps. Record actual full cancellation Cash before selecting paid. Withdrawal evidence must document both parties' consent.

Run python -m pytest backend/test_api.py only against an isolated test database with fixture creation privileges. Tests persist fictional rows. The original root api.py and Start.bat still run the independent SQLite prototype.

Development only. Do not expose publicly or enter real documents. Pending work includes verified phone recovery, throttling, restricted locked-account support, private evidence storage, detailed consent validation, pickup and return, grace and no-show automation, changes and replacements, refunds, complaints, reviews, moderation and push delivery. Locked users currently cannot access protected routes.