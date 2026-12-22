
# Time Travel Debugging Clinic

A loan-application screening agent built using Python, FastAPI and LangGraph. The application supports persistent execution checkpoints, checkpoint history inspection and replay with state modifications.

## Features

- Six-stage loan screening workflow with parallel processing.
- Persistent SQLite checkpoint storage.
- Three regression tests covering state aggregation, routing and prompt variables.
- Checkpoint history API.
- Replay API with optional state modifications.
- Twelve sample loan applications.
- Docker deployment.

## Architecture

```mermaid
flowchart TD
    A[Loan Application] --> B[Intake]
    B --> C[Credit Check]
    B --> D[Affordability Check]
    C --> E[Aggregate Risk]
    D --> E
    E --> F{Risk Routing}
    F -->|Low| G[Approve]
    F -->|Medium| H[Manual Review]
    F -->|High| I[Reject]
    G --> J[Explanation]
    H --> J
    I --> J
    J --> K[SQLite Checkpoint]
```

## Technology Stack

- Python 3.11
- FastAPI
- LangGraph
- SQLite
- Pytest
- Docker

## Local Installation

Clone the repository:

```bash
git clone YOUR_REPOSITORY_URL
cd TimeTravelDebugging
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Start the application:

```bash
uvicorn app.api:app --reload
```

Open:

http://localhost:8000/docs

## Docker Deployment

```bash
docker compose up --build -d
```

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /health | Health check |
| POST | /run | Screen one application |
| GET | /run-all | Screen all 12 applications |
| GET | /threads/{id}/history | Inspect checkpoints |
| POST | /threads/{id}/replay | Replay from checkpoint |

## Example Run Request

```json
{
  "application": {
    "name": "Test Applicant",
    "credit_score": 700,
    "monthly_income": 50000,
    "monthly_debt": 10000,
    "requested_amount": 100000
  }
}
```

## Example Replay Request

```json
{
  "checkpoint_id": "YOUR_CHECKPOINT_ID",
  "state_edit": {
    "credit_score": 750
  }
}
```

## Running Tests

```bash
pytest -v
```

## Database

SQLite stores LangGraph execution checkpoints. The Docker deployment persists the database in the local `data` directory.

## Bug Reports

See the `postmortems` directory for the three documented debugging investigations.

## Security

No API keys are required. Do not commit `.env` files, database files or credentials.
