# API smoke tests

After starting the backend, begin with the health endpoint:

```text
GET /api/v1/health
```

Then verify one read-only discovery flow and one authenticated flow using seeded or synthetic records. Confirm that:

- unauthenticated requests receive the expected access response;
- authenticated responses are limited to the current user's organisation or role;
- invalid filters and malformed payloads return clear validation errors;
- report and knowledge responses retain status, confidence, and provenance fields where applicable;
- errors do not expose secrets, stack traces, or database credentials.

Use the project's existing test suite for repeatable checks. These smoke tests are a quick deployment sanity check, not a replacement for the backend tests or frontend build.
