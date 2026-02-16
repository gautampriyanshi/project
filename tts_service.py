"""
TTSService: Text-to-Speech service using OpenAI TTS API.
Generates professional interviewer voice with appropriate settings.
"""
from typing import Optional
from openai import OpenAI
import io


class TTSService:
    """
    Text-to-Speech service using OpenAI's TTS API.
    Generates professional, slightly slower speech for clarity.
    """
    
    def __init__(self, openai_client: OpenAI):
        self.client = openai_client
        self.model = "tts-1"  # or "tts-1-hd" for higher quality
        self.voice = "alloy"  # Warm, natural interview tone
        self.speed = 1.15  # Faster than default (1.0) for quicker response
    
    def synthesize(
        self,
        text: str,
        voice: Optional[str] = None,
        speed: Optional[float] = None
    ) -> bytes:
        """
        Synthesize text to speech audio.
        
        Args:
            text: Text to convert to speech
            voice: Voice to use (default: self.voice)
            speed: Speech speed (default: self.speed)
            
        Returns:
            Audio bytes (MP3 format)
        """
        response = self.client.audio.speech.create(
            model=self.model,
            voice=voice or self.voice,
            input=text,
            speed=speed or self.speed
        )
        
        return response.content
    
    def synthesize_to_file(
        self,
        text: str,
        output_path: str,
        voice: Optional[str] = None,
        speed: Optional[float] = None
    ) -> str:
        """
        Synthesize text to speech and save to file.
        
        Args:
            text: Text to convert
            output_path: Path to save audio file
            voice: Voice to use
            speed: Speech speed
            
        Returns:
            Path to saved file
        """
        audio_bytes = self.synthesize(text, voice, speed)
        
        with open(output_path, "wb") as f:
            f.write(audio_bytes)
        
        return output_path
    
    def stop_synthesis(self):
        """
        Stop current TTS synthesis (for interruption handling).
        In production, this would cancel the ongoing request.
        """
        # Placeholder: In production, implement request cancellation
        pass

