# Contributing to Civora

## Before opening a change

1. Keep citizen-facing copy clear about synthetic data and verification status.
2. Preserve role-aware access and never commit secrets or local environment files.
3. Prefer focused changes with a validation command documented in the commit or pull request.

## Local checks

```powershell
cd frontend
npm run build

cd ..\backend
python -m pytest -q
```

For API changes, also run the smoke checks in [API_SMOKE_TESTS.md](./API_SMOKE_TESTS.md).
