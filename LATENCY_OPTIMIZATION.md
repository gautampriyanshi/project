# Latency Optimization Guide

## Current Latency Sources

### 1. **STT (Speech-to-Text) Latency**
- **Source**: OpenAI Whisper API processing time
- **Typical**: 1-3 seconds for short audio clips
- **Optimization**: 
  - Use shorter audio chunks (already implemented with VAD)
  - Consider streaming STT if available
  - Cache common phrases

### 2. **Intent Classification Latency**
- **Source**: GPT-4o-mini API call
- **Typical**: 0.5-1.5 seconds
- **Optimization**:
  - Already using fast model (gpt-4o-mini)
  - Low temperature (0.1) for faster responses
  - Can be parallelized with other operations

### 3. **Interview Brain Response Latency**
- **Source**: GPT-4o API call for generating interviewer response
- **Typical**: 1-3 seconds
- **Optimization**:
  - Reduced max_tokens from 300 to 200
  - Can implement streaming for faster perceived response
  - Cache common responses

### 4. **TTS (Text-to-Speech) Latency**
- **Source**: OpenAI TTS API + audio download
- **Typical**: 1-2 seconds
- **Optimization**:
  - TTS now runs non-blocking (doesn't wait for completion)
  - Can pre-generate common phrases
  - Use faster TTS model (tts-1 vs tts-1-hd)

### 5. **Network Latency**
- **Source**: HTTP requests between frontend and backend
- **Typical**: 50-200ms per request
- **Optimization**:
  - Keep-alive connections
  - Batch requests where possible
  - Use WebSockets for real-time communication (future)

## Total Latency Breakdown

**Best Case**: ~3-5 seconds (all operations optimized)
**Current**: ~5-8 seconds (with optimizations)
**Worst Case**: ~10-15 seconds (network issues, long responses)

## Implemented Optimizations

1. ✅ **Continuous Listening with VAD**: Reduces manual button clicks
2. ✅ **Non-blocking TTS**: Doesn't wait for audio to play before continuing
3. ✅ **Interruption Detection**: Stops TTS when candidate speaks
4. ✅ **Reduced Token Limits**: Faster LLM responses
5. ✅ **Voice Activity Detection**: Only processes actual speech

## Future Optimizations

1. **Streaming Responses**: Stream LLM responses as they generate
2. **WebSocket Communication**: Real-time bidirectional communication
3. **Local STT**: Use browser-based STT for instant transcription (fallback to API)
4. **Response Caching**: Cache common interviewer responses
5. **Parallel Processing**: Run classification and response generation in parallel
6. **Audio Compression**: Compress audio before sending to reduce upload time

## Monitoring Latency

Check browser console for timing logs:
- `Speech detected` → Start of speech
- `Speech ended` → End of speech
- API response times logged automatically
