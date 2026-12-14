# AI generation and review
Prompt: Build a FastAPI LLMOps service with Redis HNSW cosine cache, OpenTelemetry spans, Streamlit, Docker and tests.

Design review (not historical defects):
- Incorrect alternative: distance >= .95. Implemented: 1 - distance >= .95. Boundary tests included.
- Incorrect alternative: global cache for all queries. Implemented: session/policy scope and conservative dynamic-query bypass. Authentication still needed for production.
- Incorrect alternative: copying .env into Docker image. Implemented: explicit source copy, .dockerignore and non-root runtime.

Record genuine observed defects and before/after diffs during local verification. Do not represent these design alternatives as observed historical bugs.
