# RentGo | First working rental demo

Extract the ZIP. On Windows with Python 3.11+ installed, double-click Start.bat. If the browser opens early, refresh. Alternatively run python demo.py and open http://127.0.0.1:8765. Stop with Ctrl+C. Records persist in demo.db beside the script when started from this folder.

Approve Honda Click. Reserve the suggested 24 hours for $12. Try the same interval again to see conflict protection. Simulate pickup with $8 and return with $0. Completed retains $4 due. Handover is simulated immediately so a presentation does not require waiting a day.

Run python -m unittest -v in this folder. Tests use disposable databases. All money is stored in USD cents. Times use UTC+7. Vehicles have unrestricted operating hours in this example.

Optional FastAPI adapter: install fastapi and uvicorn in a virtual environment, stop demo.py and run python -m uvicorn api:app --port 8765. Both adapters use SQLite. postgres.sql is an independent draft for PostgreSQL interval protection, not yet connected.

Optional Android emulator preview only: run flutter create rentgo_preview, enter that directory, run flutter pub add webview_flutter and copy ../main.dart over lib/main.dart. Allow Internet and local HTTP in the debug Android manifest only. Start demo.py on the host and run flutter run. This experimental WebView shell is not the native Figma implementation. Use the desktop browser for the full demo including dialogs.

Never expose this server publicly or use real documents. All roles share one local simulation without authentication. No real payments or identity uploads. Next implement authenticated roles, PostgreSQL persistence, native Flutter screens, operating hours, evidence and audit records, cancellation, no-show, extensions, replacements, refunds and admin support. See Notion 07 for graduation checks. Only the Python core has automated tests.
