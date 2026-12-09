# FlowCare Load Testing (Locust)

## 1. Installation
```powershell
python -m venv .venv-loadtest
.\.venv-loadtest\Scripts\Activate.ps1
pip install -r loadtests/requirements.txt
```

## 2. Running Locally
1. Start the stack (`docker compose up -d --build`) and create the admin user:
   ```powershell
   docker compose exec -T backend python -m app.scripts.create_admin admin@flowcare.test "ChangeMe123!"
   ```
2. Seed synthetic data (idempotent):
   ```powershell
   python loadtests/seed.py
   ```
3. Run Locust (headless, 30 users, 2 minutes):
   ```powershell
   mkdir loadtests/reports -Force
   locust -f loadtests/locustfile.py --headless -u 30 -r 5 -t 2m --host http://localhost:8000 --html loadtests/reports/report.html --csv loadtests/reports/stats
   ```

## 3. Thresholds & Reports
- **Thresholds** (configurable via `LOCUST_MAX_FAIL_RATIO=0.01` and `LOCUST_MAX_P95_MS=2000`):
  - Failure rate `< 1%`
  - `p95` response time `< 2000 ms`
  - These are initial baseline targets for a shared CI runner; `events.quitting` exits with code `1` if either threshold is breached.
- **Business Conflicts (`409`):** Expected `409 Conflict` responses during concurrent slot booking are handled via `catch_response=True` and counted as business successes rather than HTTP failures.
- **Known Backend Limitations:** No queue/check-in API, no computed availability endpoint, and no pagination on `GET /appointments` exist yet.

## 4. Architecture Comparison: 1 Backend vs 3 Backends (Nginx)
Use `docker-compose.loadtest.yml` with Nginx (`nginx:1.27.3-alpine`) as the single entry point on port `8000`. Reset the database (`down -v`) between runs so both experiments start from identical state.

### Run 1: Single Backend (`single-backend`)
```powershell
docker compose -f docker-compose.loadtest.yml up -d --build --scale backend=1
docker compose -f docker-compose.loadtest.yml exec -T backend python -m app.scripts.create_admin admin@flowcare.test "ChangeMe123!"
python loadtests/seed.py
mkdir loadtests/reports/single-backend -Force
locust -f loadtests/locustfile.py --headless -u 30 -r 5 -t 2m --host http://localhost:8000 --html loadtests/reports/single-backend/report.html --csv loadtests/reports/single-backend/stats
docker compose -f docker-compose.loadtest.yml down -v
```

### Run 2: Three Backends (`three-backends`)
```powershell
docker compose -f docker-compose.loadtest.yml up -d --build --scale backend=3
docker compose -f docker-compose.loadtest.yml exec -T backend python -m app.scripts.create_admin admin@flowcare.test "ChangeMe123!"
python loadtests/seed.py
mkdir loadtests/reports/three-backends -Force
locust -f loadtests/locustfile.py --headless -u 30 -r 5 -t 2m --host http://localhost:8000 --html loadtests/reports/three-backends/report.html --csv loadtests/reports/three-backends/stats
```
Verify traffic distribution across all 3 replicas:
```powershell
docker compose -f docker-compose.loadtest.yml logs backend | Select-String "POST /appointments|GET /services"
docker compose -f docker-compose.loadtest.yml down -v
```

### Interpreting the Comparison
Compare **RPS**, **p50**, **p95**, **failure rate**, and **request distribution** across replicas from `stats_stats.csv`. Scaling from 1 to 3 backend replicas can improve CPU-bound throughput (e.g. Argon2 login hashing), while database-bound `SELECT ... FOR UPDATE` contention on the same slot remains serialized by PostgreSQL.
