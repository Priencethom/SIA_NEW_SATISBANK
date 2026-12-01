# Local requirements and startup

## Environment

The application uses Flask and mysql-connector-python from requirements.txt. The connector is pinned to the actually tested 26.7.0 version because the previous range excluded this working environment. validation/dependency_checks.json verifies installed versions against the declarations. Werkzeug password hashing is supplied through Flask. The tested Python and installed library versions are recorded in validation/environment.json. The application uses modern Python syntax, including dictionary union-era features in prior utilities. Python 3.10 or later is recommended for the current project and test utilities.

The local database is satisbank_new on MariaDB, provided here through XAMPP. Use the existing database prepared in Phases 3–7. Starting the application does not import CSVs or migrate the schema.

## Startup

1. Open a terminal in New_Satisbank.
2. Start the existing MariaDB/MySQL instance in XAMPP.
3. Install runtime dependencies into your chosen Python environment.

~~~powershell
python -m pip install -r requirements.txt
~~~

4. Configure environment variables for the intended local database account. Supply actual values privately. The source supports SATISBANK_DB_HOST, SATISBANK_DB_USER, SATISBANK_DB_PASSWORD and SATISBANK_DB_NAME. Local defaults remain compatible with the original XAMPP setup. These defaults require review before deployment.
5. Set SATISBANK_SECRET_KEY to a privately generated stable random secret if sessions must survive application restarts. Without it, a process-local secret is generated and existing sessions expire on restart.
6. Start the application.

~~~powershell
python app.py
~~~

Open http://127.0.0.1:5000/login in a browser. The development server binds to the local interface. Debug is disabled by default. SATISBANK_DEBUG=1 explicitly enables local debugging.

SATISBANK_HTTPS=1 adds the Secure session-cookie flag. Enable it when serving through HTTPS. The local HTTP demonstration uses the existing HttpOnly and SameSite=Lax settings.

## Optional demonstration recovery

SATISBANK_DEMO_MODE=1 and SATISBANK_DEMO_EMAILS enable recovery only for the configured demonstration email allowlist. An account must also be marked is_demo in the database. The endpoint does not establish real account ownership and is unsuitable for production password recovery. Ordinary accounts remain excluded. Tests alter this flag only in the disposable test database.

## Tests

The isolated Phase 8 suite also uses installed Edge, Chrome when available, websocket-client and Beautiful Soup. Requirements for this tooling are in requirements-test.txt in this directory.

~~~powershell
python -m pip install -r database/phase8/requirements-test.txt
python -B database/phase8/scripts/verify.py
~~~

The suite needs the creating Windows security context to decrypt the protected Phase 8 backup and permission to create a disposable test database. It checks the restore, runs record-changing tests in that database, removes it, and compares the live database read-only.

## Troubleshooting

A database-unavailable message means the local database service, host/port, account permissions or schema should be checked. Server logs use a generic connection message to avoid exposing connector details. Provide credentials through your terminal environment and avoid committing private environment files.

A missing catalog or recommendation empty state can be expected. Current data has zero operational bank releases, verified satisfaction records and confirmed map locations. Database source connectivity and real-world evidence availability are separate checks.

If port 5000 is occupied, identify the application using it before starting another development server. The Flask CLI can use a separately selected local port. Never terminate another process merely to run a test.

A session invalidated after restart requires sign-in again when using the default generated signing secret. Production hosting needs a stable private secret, HTTPS, a reviewed database account, a production WSGI server and a genuine recovery process.

