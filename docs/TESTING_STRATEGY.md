# Testing strategy

Testing should follow the risk of the change:

1. Run the frontend production build for TypeScript and bundling regressions.
2. Run Django compatibility and model-evaluation tests for backend changes.
3. Use the API smoke tests for endpoint, authentication, and persistence changes.
4. Manually verify public exploration, reporting, and mobile navigation for UI changes.

Prefer deterministic fixtures and avoid relying on live third-party services in automated tests.
