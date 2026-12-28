# IncidentIQ Demo Shop

Standalone, deliberately breakable FastAPI demo service for testing **IncidentIQ's** end-to-end GitHub Actions automation and autonomous investigation pipeline.

> The initial codebase on `main` is **healthy and passes CI**. Do not commit deliberate bugs unless you are actively running a test scenario.

---

## Local Setup & Tests

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install ".[dev]"
ruff check src tests
pytest -v
```

Run the API locally:

```powershell
uvicorn demo_shop.app:app --reload --port 8090
```

Endpoints:
- `GET /health`
- `GET /items`
- `POST /items`
- `GET /calculate?price=50&quantity=2&discount_pct=10`

---

## Connecting This Repo to IncidentIQ (Separate GitHub Repository)

1. Push the contents of `demo_app/` to a **separate** GitHub repository (for example: `your-user/incidentiq-demo-shop`).
2. Expose your local IncidentIQ backend (`http://127.0.0.1:8000`) over HTTPS using a tunnel such as Cloudflare Tunnel or ngrok.
3. In IncidentIQ's `.env`:
   - Set `WEBHOOK_SECRET=<your-long-random-secret>`
   - Set `REQUIRE_WEBHOOK_SIGNATURE=true` (recommended)
   - Set `GITHUB_READ_TOKEN=<fine-grained PAT with Contents: Read + Actions: Read>` (required for GitHub Actions job log downloads)
   - Set `AUTO_INVESTIGATE_ON_WEBHOOK=true` (or create an active rule in **Automation Rules** for your demo repo)
4. **Recommended — Native GitHub Webhook:**
   In your demo repo on GitHub → **Settings → Webhooks → Add webhook**:
   - **Payload URL:** `https://<your-tunnel>/api/v1/webhooks/github`
   - **Content type:** `application/json`
   - **Secret:** exact same value as `WEBHOOK_SECRET`
   - **Events:** select **Workflow runs**
5. **Alternative — Workflow Secret Notification:**
   Instead of a native webhook, set these **repository secrets** on the demo repo:
   - `INCIDENTIQ_WEBHOOK_URL`: `https://<your-tunnel>/api/v1/incidents`
   - `INCIDENTIQ_WEBHOOK_SECRET`: exact same value as `WEBHOOK_SECRET`

---

## Controlled Failure Scenarios

Make **one** change below on a commit, push to `main`, watch CI fail, inspect IncidentIQ (**Integrations → Demo Repository Monitor**, **Incoming Events**, and **Investigations**), then revert it to verify recovery.

### 1. Assertion Failure (Incorrect Calculation Result)
- **File:** `src/demo_shop/service.py`
- **Line:** `return round(subtotal - discount, 2)` inside `calculate_total()`
- **Change to:** `return round(subtotal + discount, 2)`
- **Expected CI error:** `AssertionError: assert 110.0 == 90.0` in `test_calculate_endpoint_normal_and_discount` and `test_calculate_total_unit_cases`.

### 2. Import Failure (Missing / Renamed Function)
- **File:** `src/demo_shop/service.py`
- **Line:** `def calculate_total(`
- **Change to:** `def calculate_order_total(`
- **Expected CI error:** `ImportError: cannot import name 'calculate_total' from 'demo_shop.service'`.

### 3. Dependency Failure (Invalid Dependency Version)
- **File:** `pyproject.toml`
- **Line:** `"fastapi>=0.115.0",`
- **Change to:** `"fastapi==999.999.999",`
- **Expected CI error:** `ERROR: No matching distribution found for fastapi==999.999.999` during the `Install dependencies` step.

### 4. Syntax Failure (Invalid Python Syntax)
- **File:** `src/demo_shop/service.py`
- **Line:** `def calculate_total(price: float, quantity: int, discount_pct: float = 0.0) -> float:`
- **Change to:** `def calculate_total(price: float, quantity: int, discount_pct: float = 0.0) -> float` (remove trailing colon `:`)
- **Expected CI error:** `SyntaxError: expected ':'` during Ruff / pytest collection.

### 5. Regression (Changed API Behavior / Status Code)
- **File:** `src/demo_shop/app.py`
- **Line:** `@app.post("/items", status_code=status.HTTP_201_CREATED)`
- **Change to:** `@app.post("/items", status_code=status.HTTP_200_OK)`
- **Expected CI error:** `AssertionError: assert 200 == 201` in `test_list_and_create_items`.

---

## End-to-End Verification Checklist (Tests A–E)

- **Test A (Healthy build):** Push unmodified code → CI passes → IncidentIQ records `workflow_run.completed` (`conclusion=success`) as `ignored` and creates **0** investigations.
- **Test B (Deliberate bug):** Apply Scenario 1 → push → CI fails → IncidentIQ validates HMAC, stores event, auto-runs LangGraph, retrieves commit diff + failed job logs, drafts report, and pauses at `awaiting_approval`.
- **Test C (Duplicate webhook):** Click **Redeliver** on the same webhook delivery in GitHub → IncidentIQ logs a `duplicate` event and keeps **1** logical investigation.
- **Test D (Repeated failure):** Apply Scenario 5 → push a new commit → CI fails with a new `run_id` and `commit_sha` → IncidentIQ creates a **separate** investigation.
- **Test E (Recovery):** Revert the bugs → push → CI passes → IncidentIQ shows latest CI `success` while retaining both previous failed investigations.
# incidentiq-demo-shop
