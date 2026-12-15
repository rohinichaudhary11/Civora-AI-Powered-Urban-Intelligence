# Frontend troubleshooting

## The app cannot reach the API

Confirm the backend is running on the expected port, the frontend API base configuration is correct, and the health endpoint responds directly. Check browser network errors before changing application code.

## The map is blank

Confirm that Leaflet styles are loaded, the browser has a valid map container size, and the selected records contain usable coordinates. Do not expose exact sensitive locations in a public demo.

## A login flow behaves unexpectedly

Clear stale development cookies, verify the backend session configuration, and retry with a seeded account. Keep secure-cookie and CSRF settings aligned with the local protocol.

## A build fails after a dependency install

Use the repository's lockfile and the documented Node.js version range. Avoid committing generated dependency directories or changing versions as part of a documentation-only update.
