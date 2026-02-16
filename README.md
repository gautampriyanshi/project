# AI Interview System

Production-grade, voice-enabled AI interview system using FastAPI and OpenAI APIs.

## Overview

A smart AI interviewer that:
- Analyzes Job Description (JD) and Resume before interview
- Conducts structured, adaptive interviews via TTS + STT
- Handles interruptions and candidate queries intelligently
- Never teaches or answers interview questions
- Adapts difficulty based on job role and experience level
- Generates structured final interview reports

## Architecture

### Modular Design

The system is built with clear separation of responsibilities:

- **ProfileAnalysisService**: Analyzes JD and Resume, outputs structured JSON
- **InterviewStateManager**: Manages interview state machine and persistence
- **IntentClassifier**: Classifies candidate utterances (GPT-4o-mini)
- **PolicyEngine**: Rule-based guardrails to prevent teaching/answering
- **InterviewBrain**: LLM-driven interviewer with adaptive difficulty (GPT-4o)
- **STTService**: Speech-to-Text using OpenAI Whisper
- **TTSService**: Text-to-Speech using OpenAI TTS
- **ReportGenerator**: Generates structured final reports (GPT-4o)

### Data Models

All models use Pydantic for validation:
- `ProfileAnalysis`: Pre-interview analysis output
- `InterviewState`: Interview state machine
- `IntentClassification`: Intent classification result
- `PolicyDecision`: Policy engine decision
- `InterviewResponse`: Interviewer's response
- `InterviewReport`: Final structured report
- `InterviewSession`: Complete session data

## Setup

### Prerequisites

- Python 3.9+
- OpenAI API key

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd alcruit
```

2. Install dependencies:
```bash

pip install -r requirements.txt
pip install "httpx>=0.25,<0.28"
```

3. Set environment variables:
```bash
export OPENAI_API_KEY="your-api-key-here"
```

Or create a `.env` file:
```
OPENAI_API_KEY=your-api-key-here
```

4. Run the application:
```bash
python main.py
```

Or with uvicorn:
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

## API Endpoints

### Pre-Interview Analysis

**POST** `/api/v1/interview/analyze`
- Analyzes JD and Resume
- Creates interview session
- Returns session ID and profile analysis

**Request:**
```
Form data:
- job_description: string
- resume: string
```

**Response:**
```json
{
  "session_id": "uuid",
  "profile_analysis": {
    "candidate_name": "string",
    "role_summary": "string",
    "experience_level": "FRESHER | MID | SENIOR",
    "must_have_skills": [],
    "nice_to_have_skills": [],
    "resume_strengths": [],
    "resume_gaps": [],
    "suggested_question_topics": []
  }
}
```

### Interview Management

**POST** `/api/v1/interview/{session_id}/start`
- Starts the interview
- Returns initial greeting/question

**POST** `/api/v1/interview/{session_id}/respond`
- Processes candidate response (text or audio)
- Returns interviewer's next response

**Request:**
```
Form data:
- text: string (optional)
- audio: file (optional)
```

**Response:**
```json
{
  "session_id": "uuid",
  "intent": {
    "intent": "INTENT_TYPE",
    "confidence": 0.0-1.0
  },
  "response": {
    "text": "string",
    "should_continue": true,
    "next_phase": "PHASE | null"
  },
  "state": {
    "phase": "INTRO | WARMUP | TECH | PROJECT | BEHAVIORAL | CLOSING",
    "current_question": "string",
    "asked_questions": [],
    "candidate_confidence": "low | medium | high",
    "interruptions_count": 0,
    "internet_issues": 0
  }
}
```

**POST** `/api/v1/interview/{session_id}/tts`
- Generates TTS audio for interviewer response
- Returns audio stream (MP3)

**GET** `/api/v1/interview/{session_id}/state`
- Gets current interview state

**POST** `/api/v1/interview/{session_id}/end`
- Ends interview and generates final report

**GET** `/api/v1/interview/{session_id}/report`
- Gets interview report if available

## Interview Flow

1. **Pre-Interview Analysis**: Analyze JD and Resume
2. **INTRO Phase**: Introduction and candidate introduction
3. **WARMUP Phase**: Resume-based warm-up questions
4. **TECH Phase**: Role-specific technical questions
5. **PROJECT Phase**: Deep dive into resume projects
6. **BEHAVIORAL Phase**: Situational/behavioral questions
7. **CLOSING Phase**: Polite conclusion
8. **Report Generation**: Structured final report

## Intent Classification

Every candidate utterance is classified into one of:
- `INTRO_RESPONSE`: Responding to introduction
- `ANSWER_TECH`: Answering technical question
- `ANSWER_BEHAVIORAL`: Answering behavioral question
- `CLARIFICATION_REQUEST`: Asking for clarification
- `DONT_KNOW`: Expressing uncertainty
- `INTERNET_ISSUE`: Connection/audio issues
- `INTERRUPTION`: Interrupting interviewer
- `OFF_TOPIC`: Going off-topic
- `QUESTION_BACK_TO_INTERVIEWER`: Asking question back (FORBIDDEN to answer)
- `SILENCE`: No response

## Policy Engine

The PolicyEngine enforces strict guardrails:
- **NEVER** explain interview answers
- **NEVER** give hints or learning content
- **NEVER** answer technical questions from candidate
- **ALLOWED**: Reassurance, repetition, rephrasing, skipping, pausing

## Adaptive Difficulty

The system adapts based on:
- **Experience Level**: FRESHER → basics, MID → implementation, SENIOR → architecture
- **Candidate Confidence**: Adjusts depth and follow-up questions
- **Interview Phase**: Different focus areas per phase

## Final Report

Structured report includes:
- Communication score (0-10)
- Technical depth score (0-10)
- Problem solving score (0-10)
- Confidence score (0-10)
- Strengths list
- Weaknesses list
- Red flags list
- Hire recommendation (YES | MAYBE | NO)
- Professional summary

## Production Considerations

### State Persistence

Currently uses in-memory storage. For production:
- Replace with Redis or PostgreSQL
- Implement session expiration
- Add backup/recovery

### Audio Handling

- Implement real-time audio streaming
- Add interruption detection during TTS
- Handle audio format conversion
- Add noise cancellation

### Security

- Add authentication/authorization
- Encrypt sensitive data
- Rate limiting
- Input validation

### Monitoring

- Add logging (structured logs)
- Metrics collection
- Error tracking
- Performance monitoring

### Scaling

- Use async/await throughout
- Consider message queues for heavy processing
- Implement caching for repeated operations
- Load balancing for multiple instances

## Development

### Project Structure

```
alcruit/
├── app/
│   ├── __init__.py
│   ├── models/
│   │   ├── __init__.py
│   │   └── interview_models.py
│   ├── services/
│   │   ├── __init__.py
│   │   ├── profile_analysis_service.py
│   │   ├── interview_state_manager.py
│   │   ├── intent_classifier.py
│   │   ├── policy_engine.py
│   │   ├── interview_brain.py
│   │   ├── stt_service.py
│   │   ├── tts_service.py
│   │   └── report_generator.py
│   ├── api/
│   │   ├── __init__.py
│   │   └── routes.py
│   └── core/
│       ├── __init__.py
│       └── config.py
├── main.py
├── requirements.txt
└── README.md
```

## License

[Your License Here]

## Contributing

[Contributing Guidelines]
