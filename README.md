# Image Search App — FastAPI Backend + Observability Stack

This project is a production-style midterm implementation for an image search application. It includes:

- **Frontend**: lightweight search UI served by Nginx
- **Backend**: FastAPI image-search API with PostgreSQL persistence
- **Database**: PostgreSQL
- **Observability Stack**: Prometheus, Grafana, Node Exporter
- **Alerting**: warning + critical Prometheus alert rules

## Business logic
Users search for images. The backend proxies a provider (`demo` by default, `pixabay` optional), returns image results, and stores search history in PostgreSQL.

## API endpoints
- `GET /api/health`
- `GET /api/search?q=nature&page=1&per_page=12`
- `GET /api/history`
- `GET /metrics`

## Run
```bash
docker compose up --build
```

Services:
- Frontend: http://localhost:3000
- Backend docs: http://localhost:8000/docs
- Prometheus: http://localhost:9090
- Grafana: http://localhost:3001

## Environment
To use real image search, replace `IMAGE_PROVIDER=demo` with `IMAGE_PROVIDER=pixabay` and set `PIXABAY_API_KEY`.

## Suggested SLIs / SLOs
### SLI 1 — Availability of search API
- **Definition**: Percentage of successful `/api/search` requests over all `/api/search` requests.
- **Target SLO**: 99.5% monthly availability.
- **Monthly error budget**:
  - 30-day month = 43,200 minutes
  - 0.5% downtime budget = 216 minutes/month

### SLI 2 — Latency of search API
- **Definition**: Percentage of `/api/search` requests completed in under 800 ms.
- **Target SLO**: 95% of requests under 800 ms.
- **Monthly error budget**:
  - 5% of requests may exceed 800 ms without violating the SLO.

## Golden Signals in Grafana
- Traffic: request rate
- Errors: 5xx error rate
- Latency: p95 duration
- Saturation: in-flight requests + host metrics via node-exporter

## Manual alert validation
### Warning
Trigger a bad provider configuration:
1. Set `IMAGE_PROVIDER=pixabay` without a valid key.
2. Send repeated requests to `/api/search`.
3. The `HighErrorRateWarning` alert should fire.

### Critical
Stop the backend container:
```bash
docker compose stop backend
```
Prometheus will mark `up{job="backend"} == 0`, which triggers `SearchApiCriticalDown`.
