# Security model

Civora separates public exploration from authenticated participation and role-aware operations.

- Keep session cookies secure and send CSRF protection on state-changing requests.
- Validate all user-controlled text, coordinates, timestamps, and enumerated values at the API boundary.
- Treat uploaded evidence as untrusted input and apply explicit size/type limits.
- Log security-relevant events without logging passwords, tokens, or private report details.
- Review production environment variables before every deployment.
