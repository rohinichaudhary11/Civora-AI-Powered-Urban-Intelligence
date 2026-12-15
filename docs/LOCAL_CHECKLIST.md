# Local verification checklist

Use this checklist before sharing a Civora demo.

- [ ] Install frontend dependencies and confirm the Vite development server starts.
- [ ] Create the backend environment and install `backend/requirements.txt`.
- [ ] Run `python manage.py check` with the intended environment variables.
- [ ] Confirm the API health endpoint responds before testing frontend flows.
- [ ] Run `npm run build` from `frontend`.
- [ ] Run `python -m pytest -q` from `backend` when the test environment is ready.
- [ ] Use seeded or synthetic civic records in screenshots and examples.

If PostgreSQL/PostGIS or optional intelligence services are unavailable locally, note that limitation in the test report.
