# API error handling

The API uses ordinary HTTP status codes so clients can respond predictably:

- `2xx` means the operation completed.
- `400` means the submitted data needs correction; show field-level feedback when available.
- `401` or `403` means the user must authenticate or lacks permission.
- `404` means the requested resource is not available.
- `429` and `5xx` should produce a retry-friendly message without exposing server details.

Do not display raw tracebacks or database errors to citizens.
