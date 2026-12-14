# Production LLMOps Engine

```mermaid
flowchart LR
 UI --> API --> Cache[Redis HNSW]
 Cache -->|miss| LLM
 Cache -->|hit| UI
 LLM --> UI
 API --> OTel[OpenTelemetry exporter]
```

Copy `.env.example` to `.env`, set OPENAI_API_KEY, then `docker compose up --build`. Open http://localhost:8501 and http://localhost:8000/docs. Run `curl -f http://localhost:8000/health`. For local unit tests: `uv sync` then `uv run pytest -v`.

Redis uses 1536-dimensional FLOAT32 embeddings, HNSW M=16 and EF_CONSTRUCTION=200, cosine distance <= .05, 24h TTL. Cache keys are scoped to session and policy/model version. Dynamic requests bypass cache. This heuristic is not a security boundary; add authenticated tenant identity before public deployment. Force refresh skips lookup. Remote embedding calls still cost money and add latency on cache hits; displayed cost is generation-only estimated cost using illustrative GPT-4o-mini rates. Paraphrase hits and latency are not guaranteed.

OpenTelemetry exports to console by default. Set OTEL_EXPORTER_OTLP_TRACES_ENDPOINT and OTEL_EXPORTER_OTLP_HEADERS to a compatible hosted collector (e.g. Langfuse OTLP endpoint and Basic authorization). Never commit credentials. Trace IDs are shown in UI; use them to search your collector. No hosted collector or cloud deployment has been verified. Deploy only behind authentication and TLS; Redis should remain private. Docker runs app as non-root. For cloud use a Redis instance with vector search, not plain Redis.

Try `How to reset a password?` twice, then `What are the steps to reset a password?`, then force bypass. Inspect actual similarity and latency. Tests currently cover threshold math and cache eligibility, not live Redis or trace integration.
