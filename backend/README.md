# Development API

Use a disposable PostgreSQL 16 database. From the repository root set DATABASE_URL to its PostgreSQL connection URI in your environment. Never commit credentials. Apply database/001.sql once, then database/002.sql and database/003.sql in order with psql -X -v ON_ERROR_STOP=1. Use a separate restricted runtime database account in deployment.

    python -m pip install -r backend/requirements.txt
    python -m uvicorn backend.app:app --host 127.0.0.1

Open http://127.0.0.1:8000/docs. Register with international phone and a password of 12–128 characters. Log in and enter the returned bearer token in Authorize. Sessions expire after 12 hours. For a trusted first administrator only, a database operator must verify the account and insert its UUID into rentgo.membership with role admin. Never expose that operation publicly. The admin can grant owner rights to a separate registered account. Weekdays run Monday 1 through Sunday 7. Use timezone-aware timestamps. Record actual full cancellation Cash before selecting paid. Withdrawal evidence must document both parties' consent.

Run python -m pytest backend only against an isolated test database with fixture creation privileges. Tests persist fictional rows. The original root api.py and Start.bat still run the independent SQLite prototype.

## Rental operations

Run python -m backend.worker alongside the API with the same DATABASE_URL. Supervise and restart it on failure. It checks deadlines and reminders every 15 seconds, removes expired sessions and eligible documents, and attempts push delivery. Use /docs for request bodies. Upload private files as multipart with kind NID, passport, license, consent or another required label. Pickup requires the original document and acknowledgement. Return can leave a balance. Positive net_due means the customer owes cash. Negative means the owner owes a refund.

For SMS recovery configure RENTGO_SMS_URL and RENTGO_SMS_KEY. The trusted HTTPS gateway receives phone, code and expires_minutes. For push configure RENTGO_PUSH_URL and RENTGO_PUSH_KEY. The gateway receives token, message and id. Both use bearer authentication. Deduplicate push by notification id and device. Remove device registration before signing out. No provider credentials are committed. Never log recovery codes. Recovery expires in ten minutes. Use verified test phone numbers only.

Development only. Use fictional evidence. Before live deployment implement phone verification, approve privacy and retention rules, configure delete_after, protect storage and backups, scan uploads, enforce request size at the proxy, restrict runtime database privileges and configure TLS. No live delivery has been verified. Locked accounts currently require external support. Root Start.bat remains the separate SQLite demo.