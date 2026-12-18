# Backend architecture

Django apps own the API boundaries for accounts, incidents, reports, analytics, knowledge, and AI assistance. Domain services under `services/` hold reusable classification, retrieval, evaluation, and automation logic.

Keep serializers strict, views thin, and domain decisions testable outside request handling. Public endpoints must remain safe for anonymous exploration; mutations require the appropriate authenticated role.
