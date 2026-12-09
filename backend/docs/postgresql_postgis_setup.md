# Local PostgreSQL 19 and PostGIS setup

The Django backend reads `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, and
`DB_PORT`. Copy [`.env.example`](../.env.example) to `.env` and set the real
PostgreSQL password. The committed examples never contain credentials.

## Create the database and enable PostGIS

Run these commands in PowerShell after replacing the password in the local
environment, or execute the SQL in pgAdmin's Query Tool:

```powershell
$env:PGPASSWORD = "your_password"
& "C:\Program Files\PostgreSQL\19\bin\psql.exe" -h 127.0.0.1 -p 5432 -U postgres -d postgres -v ON_ERROR_STOP=1 -c "CREATE DATABASE civora_db;"
& "C:\Program Files\PostgreSQL\19\bin\psql.exe" -h 127.0.0.1 -p 5432 -U postgres -d civora_db -v ON_ERROR_STOP=1 -c "CREATE EXTENSION IF NOT EXISTS postgis;"
& "C:\Program Files\PostgreSQL\19\bin\psql.exe" -h 127.0.0.1 -p 5432 -U postgres -d civora_db -v ON_ERROR_STOP=1 -c "SELECT PostGIS_Version();"
& "C:\Program Files\PostgreSQL\19\bin\psql.exe" -h 127.0.0.1 -p 5432 -U postgres -d civora_db -v ON_ERROR_STOP=1 -c "SELECT ST_AsText(ST_SetSRID(ST_MakePoint(77.44, 28.67), 4326));"
Remove-Item Env:PGPASSWORD
```

If the database already exists, the `CREATE DATABASE` command reports a
duplicate-database error; continue with the extension and verification
commands. The expected spatial result is `POINT(77.44 28.67)`.

## Initialize the existing Civora schema

The Django compatibility models are intentionally unmanaged because the
existing Alembic schema owns the tables and preserves existing data. For a
new empty Civora database, run the existing Alembic migrations once:

```powershell
cd backend
$env:DATABASE_URL = "postgresql+psycopg://postgres:your_password@127.0.0.1:5432/civora_db"
..\.venv\Scripts\python.exe -m alembic upgrade head
```

Do not run destructive reset commands. For a database containing existing
Civora data, take a backup and inspect the Alembic revision before upgrading.

## GeoDjango on Windows

PostGIS provides the PostgreSQL extension and server-side spatial functions,
but GeoDjango also loads client-side GDAL/GEOS/PROJ libraries. The current
machine has the PostGIS DLLs but does not expose a GDAL DLL to Python; with
`USE_GEODJANGO=true`, Django currently fails with:

`Could not find the GDAL library (tried gdal308 ... gdal300)`

Install a compatible GDAL runtime (for example through OSGeo4W), add its `bin`
directory to the process `PATH`, or set `GDAL_LIBRARY_PATH` to the full GDAL
DLL path. Then run:

```powershell
$env:USE_GEODJANGO = "true"
cd backend
..\.venv\Scripts\python.exe manage.py check
```

The production Docker image installs GDAL, GEOS, and PROJ packages and
enables GeoDjango through `USE_GEODJANGO=true`.

## Django database verification

After the database and GDAL runtime are ready:

```powershell
cd backend
..\.venv\Scripts\python.exe manage.py check
..\.venv\Scripts\python.exe manage.py shell -c "from django.db import connection; connection.ensure_connection(); print(connection.vendor, connection.settings_dict['NAME'])"
..\.venv\Scripts\python.exe -m pytest -q
```
