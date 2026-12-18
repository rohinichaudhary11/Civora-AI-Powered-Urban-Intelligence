# Frontend architecture

The frontend has two intentional experiences:

- The public `CivoraApp` lets citizens explore reports, learn, and submit issues.
- The authenticated `App` provides the role-aware operational workspace.

Shared API calls should use `apiOptions()` so cookies and CSRF headers remain consistent. Keep public pages usable when the API is unavailable by showing an actionable error or a clearly labelled empty state.
