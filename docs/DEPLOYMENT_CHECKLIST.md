# Deployment checklist

- Confirm `VITE_API_URL` points to the intended API environment.
- Confirm Django allowed hosts, CORS, CSRF, and secure-cookie settings.
- Run the frontend build and backend tests.
- Apply reviewed migrations before serving traffic.
- Verify `/api/v1/health` and the database health endpoint.
- Check that demo or synthetic data is labelled in public views.
- Record the deployed commit and rollback target.
