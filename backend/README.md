# Fraud Call Detection Backend

AI-powered fraud call detection system backend service built with FastAPI, SQLAlchemy, and Pydantic.

## Features

- **Phone Number Verification**: Check if an incoming phone number is verified/official
- **Fraud Report Ingestion**: Submit call transcripts and fraud analysis results
- **Reputation Scoring**: Compute reputation scores based on weighted signals
  - AI fraud detection scores
  - User feedback
  - Scam keyword detection
  - Repeat reports
- **Threshold Evaluation**: Automatically flag numbers based on reputation thresholds
- **Feedback Collection**: Accept user feedback to refine reputation scores
- **Admin Dashboard API**: Retrieve flagged numbers and investigation data

## Architecture

- **API Layer** (`app/api/`): FastAPI route handlers
- **Service Layer** (`app/services/`): Business logic for fraud detection and scoring
- **Database Layer** (`app/database/`): SQLAlchemy ORM models and session management
- **Models** (`app/models/`): Data models (VerifiedNumber, PhoneNumber, CallReport, etc.)
- **Schemas** (`app/schemas/`): Pydantic request/response validation

## Setup

### Prerequisites

- Python 3.13
- pip or conda

### Installation

1. **Clone the repository** (if applicable)
   ```bash
   cd backend
   ```

2. **Create a virtual environment** (if not already created)
   ```bash
   python -m venv venv
   source venv/Scripts/activate  # On Windows
   # or
   source venv/bin/activate      # On macOS/Linux
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Create environment configuration**
   ```bash
   cp .env.example .env
   ```

5. **Initialize the database with seed data**
   ```bash
   python seed_data.py
   ```

## Running the Server

### Development Mode (with auto-reload)
```bash
python app/main.py
```

The server will start at `http://localhost:8000`

### Production Mode
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## API Documentation

Once the server is running, interactive API documentation is available at:
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

## API Endpoints

### Health
- `GET /api/v1/health` - Health check

### Number Verification
- `GET /api/v1/numbers/verify/{phone_number}` - Verify if a number is known/official

### Reports
- `POST /api/v1/reports` - Create a new fraud report
- `GET /api/v1/reports/{id}` - Get report details

### Feedback
- `POST /api/v1/feedback` - Submit user feedback on a report

### Reputation
- `GET /api/v1/reputation/{phone_number}` - Get reputation profile for a phone number

### Flagged Numbers
- `GET /api/v1/flagged` - List all flagged phone numbers

## Configuration

Environment variables (set in `.env`):

- `DATABASE_URL`: SQLite database path (default: `sqlite:///./fraudcall.db`)
- `WATCH_THRESHOLD`: Reputation score for "WATCH" status (default: 40)
- `REVIEW_THRESHOLD`: Reputation score for "REVIEW" status (default: 60)
- `FLAGGED_THRESHOLD`: Reputation score for "FLAGGED" status (default: 80)
- `LOG_LEVEL`: Logging level (default: `INFO`)

## Reputation Scoring

The reputation engine awards points based on multiple signals:

| Signal | Points |
|--------|--------|
| AI risk score > 95 | 3 |
| AI risk score 85-95 | 2 |
| AI risk score 70-85 | 1 |
| User marks suspicious | 2 |
| OTP keyword detected | 2 |
| Bank detail request detected | 2 |
| UPI PIN request detected | 2 |

Points are accumulated and normalized to a 0-100 scale. Numbers transition through statuses as reputation increases:
- `NORMAL` (0-40): No action
- `WATCH` (40-60): Monitor closely
- `REVIEW` (60-80): Under review
- `FLAGGED` (80+): Automatically flagged

## Database Schema

### VerifiedNumber
Stores official/verified phone numbers that skip fraud analysis.

### PhoneNumber
Tracks unknown phone numbers and their reputation scores.

### CallReport
Records fraud analysis for a specific call.

### UserFeedback
Captures user feedback (suspicious/not suspicious) after a call.

### ReputationSignal
Tracks individual reputation signals contributing to a phone number's score.

### FlaggedNumber
Records numbers that have been flagged due to exceeding thresholds.

## Future Integrations

### Mobile Application
- Submits incoming call metadata via `POST /api/v1/reports`
- Uploads transcripts via `POST /api/v1/reports/{id}/transcript` (future)
- Submits user feedback via `POST /api/v1/feedback`
- Queries reputation via `GET /api/v1/reputation/{phone_number}`

### Police/Admin Dashboard
- Retrieves flagged numbers via `GET /api/v1/flagged`
- Views reputation profiles via `GET /api/v1/reputation/{phone_number}`
- Queries report details via `GET /api/v1/reports/{id}`

### AI/ML Pipeline
- Future Whisper transcription service can submit transcripts
- Future fraud classification model can provide risk scores
- Pluggable via the ReputationService scoring logic

## Development Notes

- All route handlers are thin wrappers that delegate to service layer
- Business logic is isolated in `app/services/`
- Dependency injection is used for database sessions
- Logging is configured for important operations
- Error handling uses FastAPI HTTPException for consistent responses

## Testing

(Tests to be added in future phases)

```bash
pytest tests/
```

## License

Internship Project - 2026
