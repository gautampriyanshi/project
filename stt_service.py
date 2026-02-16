"""
STTService: Speech-to-Text service using OpenAI Whisper API.
Handles continuous listening and interruption detection.
"""
from typing import Optional
from openai import OpenAI
import io


class STTService:
    """
    Speech-to-Text service using OpenAI's Whisper API.
    Handles audio transcription with interruption detection.
    """
    
    def __init__(self, openai_client: OpenAI):
        self.client = openai_client
        self.model = "whisper-1"
    
    def transcribe(
        self,
        audio_data: bytes,
        language: Optional[str] = None
    ) -> str:
        """
        Transcribe audio to text with optimized processing.
        
        Args:
            audio_data: Audio file bytes (WAV, MP3, etc.)
            language: Optional language code (e.g., 'en')
            
        Returns:
            Transcribed text
        """
        try:
            print(f"STT: Processing {len(audio_data)} bytes of audio")
        
            if not audio_data or len(audio_data) < 8000: # 12KB minimum for real speech
                print("STT: Audio data too small - rejecting")
                return ""  # Return empty string instead of error message
            
            # Create proper audio file with correct format
            audio_file = io.BytesIO(audio_data)
            
            # Try WebM format first (most common from browser)
            try:
                audio_file.seek(0)
                audio_file.name = "audio.webm"
                
                transcript = self.client.audio.transcriptions.create(
                    model=self.model,
                    file=audio_file,
                    language=language or "en",
                    response_format="text",
                    temperature=0.0
                )
                
                print(f"STT: WebM format successful")
                result = transcript.strip() if isinstance(transcript, str) else str(transcript).strip()
                
                # ←←← ADD THIS BLOCK ←←←
                if not result or len(result.split()) < 3:
                    print("STT: Too short → treating as silence")
                    return ""

                # More precise hallucination detection
                HALLUCINATIONS = {
                    "thank you for watching", "thanks for watching",
                    "like and subscribe", "please subscribe",
                    "subscribe to my channel"
                }
                lower = result.lower().strip()
                # Only reject if it's EXACTLY a hallucination phrase
                if lower in HALLUCINATIONS:
                    print(f"STT: Hallucination detected → '{result}'")
                    return ""
                # ←←← END BLOCK ←←←

                # Validate result - accept valid transcripts
                if result and len(result.split()) >= 3:
                    return result
                else:
                    print(f"STT: WebM returned garbage: '{result}'")
                    print("STT: Rejecting - too few words")
                    return ""
                    
            except Exception as webm_error:
                print(f"STT: WebM format failed: {webm_error}")
            
            # Try with different file extensions
            extensions_to_try = ["webm", "ogg", "wav", "mp3"]
            
            for ext in extensions_to_try:
                try:
                    audio_file.seek(0)
                    audio_file.name = f"audio.{ext}"
                    
                    transcript = self.client.audio.transcriptions.create(
                        model=self.model,
                        file=audio_file,
                        language=language or "en",
                        response_format="text",
                        temperature=0.0
                    )
                    
                    print(f"STT: Extension {ext} successful")
                    result = transcript.strip() if isinstance(transcript, str) else str(transcript).strip()
                    
                    # ←←← ADD THIS BLOCK ←←←
                    if not result or len(result.split()) < 3:
                        print("STT: Too short → treating as silence")
                        continue

                    # More precise hallucination detection
                    HALLUCINATIONS = {
                        "thank you for watching", "thanks for watching",
                        "like and subscribe", "please subscribe",
                        "subscribe to my channel"
                    }
                    lower = result.lower().strip()
                    # Only reject if it's EXACTLY a hallucination phrase
                    if lower in HALLUCINATIONS:
                        print(f"STT: Hallucination detected → '{result}'")
                        continue
                    # ←←← END BLOCK ←←←
                    
                    # Validate result - accept valid transcripts
                    if result and len(result.split()) >= 3:
                        return result
                    else:
                        print(f"STT: Extension {ext} returned garbage: '{result}'")
                        print("STT: Rejecting - too few words")
                        continue
                    
                except Exception as ext_error:
                    print(f"STT: Extension {ext} failed: {ext_error}")
                    continue
            
            # All attempts failed
            print(f"STT: All format attempts failed")
            print(f"STT: Audio size: {len(audio_data)} bytes")
            print(f"STT: Audio first 10 bytes: {audio_data[:10].hex()}")
            
            # Return a more helpful error message
            return ""  # Return empty string instead of error message
            
        except Exception as e:
            print(f"STT: Critical error during transcription: {e}")
            print(f"STT: Error type: {type(e).__name__}")
            print(f"STT: This should not crash the server")
            return ""  # Return empty string to prevent server crash
    
    def transcribe_file(
        self,
        file_path: str,
        language: Optional[str] = None
    ) -> str:
        """
        Transcribe audio file from path.
        
        Args:
            file_path: Path to audio file
            language: Optional language code
            
        Returns:
            Transcribed text
        """
        with open(file_path, "rb") as audio_file:
            transcript = self.client.audio.transcriptions.create(
                model=self.model,
                file=audio_file,
                language=language or "en",
                response_format="text"
            )
        
        return transcript.strip() if isinstance(transcript, str) else str(transcript).strip()
    
    def detect_interruption(
        self,
        audio_data: bytes,
        threshold: float = 0.1
    ) -> bool:
        """
        Detect if candidate is speaking (interruption detection).
        This is a simplified version - in production, use real-time audio analysis.
        
        Args:
            audio_data: Audio bytes
            threshold: Volume threshold for detection
            
        Returns:
            True if interruption detected
        """
        # Simplified: In production, use real-time audio stream analysis
        # For now, this is a placeholder
        return False
