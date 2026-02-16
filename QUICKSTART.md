# Quick Start Guide

## Prerequisites

1. Python 3.9 or higher
2. OpenAI API key with access to:
   - GPT-4o (for interview brain and analysis)
   - GPT-4o-mini (for intent classification)
   - Whisper API (for speech-to-text)
   - TTS API (for text-to-speech)

## Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Set your OpenAI API key
export OPENAI_API_KEY="your-api-key-here"

# Or create a .env file
echo "OPENAI_API_KEY=your-api-key-here" > .env
```

## Running the Server

```bash
# Option 1: Using Python
python main.py

# Option 2: Using uvicorn directly
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`

## API Documentation

Once the server is running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Basic Usage Flow

### 1. Analyze Profile

```bash
curl -X POST "http://localhost:8000/api/v1/interview/analyze" \
  -F "job_description=Your job description here" \
  -F "resume=Your resume text here"
```

Response includes `session_id` and `profile_analysis`.

### 2. Start Interview

```bash
curl -X POST "http://localhost:8000/api/v1/interview/{session_id}/start"
```

Returns initial greeting/question.

### 3. Respond to Candidate

**Text Response:**
```bash
curl -X POST "http://localhost:8000/api/v1/interview/{session_id}/respond" \
  -F "text=Candidate's response here"
```

**Audio Response:**
```bash
curl -X POST "http://localhost:8000/api/v1/interview/{session_id}/respond" \
  -F "audio=@audio_file.wav"
```

### 4. Get TTS Audio (Optional)

```bash
curl -X POST "http://localhost:8000/api/v1/interview/{session_id}/tts" \
  -F "text=Text to convert to speech" \
  -o response.mp3
```

### 5. End Interview and Get Report

```bash
curl -X POST "http://localhost:8000/api/v1/interview/{session_id}/end"
```

Returns structured interview report.

## Example Script

See `example_usage.py` for a complete Python example.

```bash
python example_usage.py
```

## Testing with Postman/Insomnia

1. Import the API endpoints from Swagger UI
2. Set `OPENAI_API_KEY` environment variable
3. Start with `/interview/analyze` endpoint
4. Use the returned `session_id` for subsequent requests

## Important Notes

- **State Management**: Currently uses in-memory storage. Sessions are lost on server restart.
- **Audio Formats**: STT supports WAV, MP3, M4A, and other common formats
- **Rate Limiting**: Consider implementing rate limiting for production
- **Error Handling**: All endpoints return appropriate HTTP status codes

## Production Considerations

1. **State Persistence**: Replace in-memory storage with Redis/PostgreSQL
2. **Authentication**: Add API key or OAuth authentication
3. **Logging**: Implement structured logging
4. **Monitoring**: Add metrics and health checks
5. **Scaling**: Use async workers for heavy processing
