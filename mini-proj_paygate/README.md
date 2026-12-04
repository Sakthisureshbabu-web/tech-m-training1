# mini-proj_paygate

A small FastAPI payment/refund demonstration project. It provides an in-memory refunds API and a webhook signature verification helper.

## Project structure

```text
mini-proj_paygate/
├── app.py         # FastAPI application and refund endpoint
└── webhooks.py    # Webhook HMAC-SHA256 signature verification helper
```

## Prerequisites

- Python 3.10 or later
- `pip`
- Optional: Python virtual environment support

## Setup and installation

1. Clone the repository:

```bash
git clone https://github.com/sandeepsindia2026/tech-m-training1.git
cd tech-m-training1
```

2. Create and activate a virtual environment:

**Linux/macOS:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

**Windows (Command Prompt):**

```bat
python -m venv .venv
.venv\Scripts\activate.bat
```

**Windows (PowerShell):**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

3. Install FastAPI and an ASGI server:

```bash
python -m pip install --upgrade pip
pip install fastapi "uvicorn[standard]"
```

## Run the project

From the repository root:

```bash
uvicorn mini-proj_paygate.app:app --reload
```

Open these URLs:

- API: http://127.0.0.1:8000
- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

To listen on an external interface:

```bash
uvicorn mini-proj_paygate.app:app --host 0.0.0.0 --port 8000 --reload
```

## API usage

### Create a refund

The initial in-memory payment is:

- `payment_id`: `pay_1`
- captured amount: `48000.00`
- refunded amount: `0`

Send a POST request:

```bash
curl -X POST "http://127.0.0.1:8000/refunds?payment_id=pay_1&amount=100.00"
```

Example response:

```json
{
  "status": "processed",
  "count": 1
}
```

You can also use Swagger UI at http://127.0.0.1:8000/docs, select `POST /refunds`, enter `pay_1` and an amount, and execute the request.

## Run from the project directory

From `mini-proj_paygate/`:

```bash
cd mini-proj_paygate
uvicorn app:app --reload
```

## Webhook verification helper

`webhooks.py` exposes:

```python
verify(body: bytes, signature: str, secret: str) -> bool
```

Example usage:

```python
from mini-proj_paygate.webhooks import verify

body = b'{"event":"payment.captured"}'
signature = "replace-with-computed-hmac-sha256"
secret = "your-webhook-secret"

is_valid = verify(body, signature, secret)
print(is_valid)
```

## Current limitations

This project is intended as a training or demonstration application. It currently:

- stores payments and refunds only in memory and resets on restart
- has no database or persistent storage
- does not enforce idempotency
- does not prevent refunds that exceed the captured amount
- does not validate payment IDs before updating state
- uses a non-constant-time signature comparison in `webhooks.py`
- has no replay protection for webhook events

Do not use this implementation directly for production payment processing.

## Stop the server

Press `Ctrl+C` in the terminal running Uvicorn.
