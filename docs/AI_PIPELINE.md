# AI Pipeline Architecture

## Overview

The Fraud Call Detection System uses a multi-stage pipeline to analyze incoming calls, assess fraud risk, and maintain reputation scores for phone numbers. This document describes the complete data flow from call ingestion through flagged number reporting.

---

## Pipeline Flow Diagram

```
Unknown Number
     ↓
Speech-to-Text (Whisper)
     ↓
Fraud Detection (AI Model)
     ↓
Risk Score (0-100)
     ↓
User Feedback (Suspicious/Not Suspicious)
     ↓
Weighted Threshold Evaluation
     ↓
Flagged Number (if threshold exceeded)
     ↓
Police/Admin Dashboard
```

---

## Stage-by-Stage Description

### 1. Unknown Number

**Input:** Incoming phone call from unknown/unverified number

**Process:**
- Mobile app detects incoming call
- Phone number checked against verified numbers database
- If verified: analysis skipped, call marked as trusted
- If unknown: proceed to Speech-to-Text stage

**Output:** Confirmed unknown number ready for analysis

---

### 2. Speech-to-Text (Whisper)

**Input:** Audio stream from phone call

**Process:**
- Call audio captured by mobile application
- Audio sent to backend for transcription
- OpenAI Whisper API converts audio to text
- Transcript normalized and cleaned
- Metadata captured: duration, language, confidence

**Components:**
- `backend/app/services/ai/speech_to_text.py` (future)
- External: OpenAI Whisper service

**Output:** Text transcript with confidence score

---

### 3. Fraud Detection (AI Model)

**Input:** Call transcript

**Process:**
- Transcript preprocessed (tokenization, normalization, feature extraction)
- Fraud classification model analyzes transcript
- Model outputs: fraud probability and confidence
- Keywords detected: scam indicators, urgency language, personal information requests
- Risk score computed from model output

**Components:**
- `backend/app/services/ai/preprocessing.py` (future)
- `backend/app/services/ai/predictor.py` (future)
- Trained fraud classification model

**Model Training (future phase):**
- Use labeled dataset of fraudulent/legitimate calls
- Train on transcript features (TF-IDF, embeddings, etc.)
- Optimize for precision and recall balance
- Validate with held-out test set

**Output:** 
- AI fraud score (0-100)
- Confidence level
- Detected keywords
- Scam category

---

### 4. Risk Score (0-100)

**Input:** AI fraud analysis result

**Process:**
- AI fraud score normalized to 0-100 scale
- Initial reputation signal created
- Score stored in database
- Score triggers next pipeline stage

**Scoring Rules (Phase 1):**
- AI risk > 95: +3 reputation points
- AI risk 85-95: +2 reputation points
- AI risk 70-85: +1 reputation point
- Scam keywords detected: +2 reputation points each
- OTP/Bank/UPI requests: +2 reputation points each

**Components:**
- `backend/app/services/reputation_service.py` (existing)
- `backend/app/models/call_report.py` (existing)

**Output:** Initial reputation signal recorded

---

### 5. User Feedback (Suspicious/Not Suspicious)

**Input:** User interaction after call ends

**Process:**
- Mobile app prompts user for feedback
- User can mark call as suspicious or not suspicious
- Feedback submitted to backend API
- Feedback signal added to phone number's reputation

**Feedback Impact:**
- Suspicious: +2 reputation points
- Not suspicious: 0 points (or dampening factor in future)
- Feedback weighted over recency
- Multiple feedback entries accumulated over time

**Components:**
- `backend/app/api/feedback.py` (existing)
- `backend/app/services/feedback_service.py` (existing)

**Output:** Feedback signal recorded and reputation recalculated

---

### 6. Weighted Threshold Evaluation

**Input:** Accumulated reputation signals and calculated score

**Process:**
- All signals for phone number aggregated
- Weighted sum computed:
  - AI fraud score: 45%
  - User feedback: 25%
  - Scam keywords: 15%
  - Repeat reports: 15%
- Final reputation score normalized to 0-100
- Score compared against thresholds:
  - 0-40: NORMAL (no action)
  - 40-60: WATCH (monitor)
  - 60-80: REVIEW (under review)
  - 80+: FLAGGED (if supporting signals present)

**Flagging Requirements:**
- Score ≥ 80
- Minimum 2 supporting signals
- At least one non-AI signal (feedback or keyword)
- Number must be in REVIEW status for minimum time window

**Components:**
- `backend/app/services/threshold_service.py` (existing)
- `backend/app/services/reputation_service.py` (existing)
- Configurable thresholds via `.env`

**Output:** 
- Updated phone number status (NORMAL/WATCH/REVIEW/FLAGGED)
- Decision logged for audit trail

---

### 7. Flagged Number

**Input:** Threshold evaluation result with FLAGGED status

**Process:**
- Flagged number record created in database
- Final reputation score and reasoning stored
- Number added to active flagged list
- Admin notification triggered (future)
- Number marked for police dashboard inclusion

**Components:**
- `backend/app/models/flagged_number.py` (existing)
- `backend/app/services/threshold_service.py` (existing)

**Output:** 
- FlaggedNumber record created
- Database updated with flagged status

---

### 8. Police/Admin Dashboard

**Input:** List of flagged numbers from database

**Process:**
- Dashboard app (separate frontend) requests flagged numbers
- Backend API returns active flagged numbers with details:
  - Phone number
  - Reputation score
  - Flag reason
  - Date flagged
  - Evidence summary
  - Call history
  - Reputation signal breakdown

**Components:**
- `backend/app/api/flagged.py` (existing)
- `backend/app/api/reputation.py` (existing)
- Future: Police dashboard frontend (separate project)

**Output:** 
- Display in police/admin dashboard
- Investigators can drill into number details
- Evidence and history available for review

---

## Data Persistence

All pipeline stages produce records stored in SQLAlchemy database:

| Table | Purpose |
|-------|---------|
| `PhoneNumber` | Track unknown numbers and their status |
| `CallReport` | Store transcript and AI analysis results |
| `ReputationSignal` | Track individual scoring signals |
| `UserFeedback` | Record user feedback on calls |
| `FlaggedNumber` | List of numbers exceeding thresholds |
| `VerifiedNumber` | Bypass pipeline for known good numbers |

---

## Future Enhancements

### Phase 2:
- Real-time voice stream analysis (without waiting for transcript)
- Ensemble model predictions (multiple models voting)
- Confidence-weighted scoring
- Manual override capability for police/admin

### Phase 3:
- Transfer learning on domain-specific datasets
- Multi-language support
- Regional fraud pattern detection
- Time-of-day based analysis
- Network analysis (call relationships)

### Phase 4:
- Live monitoring dashboard updates
- Automated police notification system
- Fraud pattern clustering
- Predictive flagging (identify emerging fraud trends)

---

## Configuration

### Environment Variables (backend/.env)

```env
DATABASE_URL=sqlite:///./fraudcall.db
WATCH_THRESHOLD=40
REVIEW_THRESHOLD=60
FLAGGED_THRESHOLD=80
LOG_LEVEL=INFO
```

### Future AI Configuration

```env
# Whisper API settings (future)
WHISPER_API_KEY=...
WHISPER_MODEL=base

# Model settings (future)
FRAUD_MODEL_PATH=datasets/models/fraud_classifier_v1.pkl
FRAUD_MODEL_CONFIDENCE_THRESHOLD=0.7

# Feedback weighting (future)
FEEDBACK_RECENCY_DAYS=90
FEEDBACK_DAMPENING_FACTOR=0.8
```

---

## API Integration Points

### Mobile App → Backend

**Ingest Call:**
```
POST /api/v1/calls/ingest
{
  "phone_number": "+1-555-1234",
  "timestamp": "2026-06-12T10:30:00Z",
  "duration_seconds": 45
}
```

**Submit Transcript:**
```
POST /api/v1/calls/{call_id}/transcript
{
  "transcript_text": "Hello, this is your bank..."
}
```

**Submit Feedback:**
```
POST /api/v1/feedback
{
  "report_id": 123,
  "feedback_type": "SUSPICIOUS"
}
```

### Dashboard → Backend

**Get Flagged Numbers:**
```
GET /api/v1/flagged
Response: List of flagged numbers with scores
```

**Get Number Reputation:**
```
GET /api/v1/reputation/{phone_number}
Response: Full reputation profile and signal history
```

---

## Audit Trail

Every stage of the pipeline generates audit events:

- **Call Ingestion:** Log incoming number and verification status
- **Transcript Received:** Log transcript source and confidence
- **Fraud Analysis:** Log AI score, keywords, and category
- **Feedback Recorded:** Log user feedback and timestamp
- **Threshold Evaluation:** Log status change and reason
- **Flagging:** Log flag decision and evidence snapshot

All events tied to phone number for full traceability.

---

## Error Handling & Fallbacks

- **Missing Transcript:** Use AI on available metadata (duration, caller behavior)
- **Low Model Confidence:** Apply conservative scoring with manual review flag
- **Transcription Failure:** Skip transcript-based scoring, use other signals
- **Database Outage:** Cache recent decisions in memory, sync on recovery
- **API Timeout:** Return pending status, retry asynchronously

---

## Performance Considerations

- Transcription: ~5-30 seconds (depends on audio length)
- Fraud scoring: <1 second (pre-trained model)
- Reputation calculation: <100ms (cached signals)
- Threshold evaluation: <50ms (simple comparison)
- Dashboard query: <500ms (indexed database queries)

---

## Summary

The AI pipeline transforms raw call data into actionable intelligence for law enforcement. Each stage is designed to be:

1. **Modular:** Each component can be upgraded independently
2. **Transparent:** Every decision is logged and auditable
3. **Reliable:** Multiple signals prevent false positives
4. **Scalable:** Stateless design allows horizontal scaling
5. **Extensible:** New signal types can be added without refactoring

The weighted threshold approach ensures numbers are only flagged when sufficient evidence accumulates, reducing false positives while maintaining high sensitivity to real fraud.
