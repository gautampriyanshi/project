"""
Head Layer: Turn ownership and completion authority
Sits between frontend STT and backend InterviewBrain
"""

import time
from typing import Optional, List, Dict
from dataclasses import dataclass

@dataclass
class TurnState:
    """Represents current user turn state"""
    is_open: bool = False
    buffer: str = ""
    start_time: float = 0.0
    last_activity: float = 0.0
    stt_pending: bool = False
    ai_speaking: bool = False

class HeadLayer:
    """
    Head Layer - Turn ownership and completion authority
    """
    
    def __init__(self, silence_threshold_ms: int = 800):
        self.silence_threshold = silence_threshold_ms / 1000.0  # Convert to seconds
        self.turn = TurnState()
        
        # Known noise phrases to drop
        self.noise_phrases = {
            "focus", "camera", "interview", "testing", "hello", "hi", 
            "ok", "okay", "thanks", "thank you", "yes", "yeah"
        }
        
        # Turn completion callback
        self.on_turn_complete = None
        
    def set_turn_callback(self, callback):
        """Set callback for when turn is complete"""
        self.on_turn_complete = callback
        
    def start_listening(self):
        """Start listening for user speech"""
        if not self.turn.is_open and not self.turn.ai_speaking:
            self.turn.is_open = True
            self.turn.buffer = ""
            self.turn.start_time = time.time()
            self.turn.last_activity = time.time()
            print(f"[HEAD] Turn opened at {self.turn.start_time}")
    
    def on_stt_result(self, transcript: str, is_final: bool = False) -> Optional[str]:
        """
        Handle incoming STT result
        Returns complete transcript if turn is ready, None otherwise
        """
        now = time.time()
        
        # CRITICAL FIX: Reset stt_pending immediately
        self.turn.stt_pending = False
        
        # Rule 4: Late STT is trash
        if not self.turn.is_open:
            print(f"[HEAD] Dropping late STT: '{transcript}'")
            return None
            
        # Rule 5: Background noise filtering
        if self._is_noise(transcript):
            print(f"[HEAD] Dropping noise: '{transcript}'")
            return None
            
        # Rule 3: Merge first, decide later
        self.turn.buffer += (" " if self.turn.buffer else "") + transcript
        self.turn.last_activity = now
        self.turn.stt_pending = True
        
        print(f"[HEAD] Merged: '{self.turn.buffer}' (final={is_final})")
        
        # Don't release on STT final, wait for silence
        return None
        
    def on_silence_detected(self) -> Optional[str]:
        """
        Handle silence detection
        Returns complete transcript if turn is ready, None otherwise
        """
        now = time.time()
        
        # Rule 2: Silence ends a turn
        if (self.turn.is_open and 
            self.turn.buffer and 
            not self.turn.stt_pending and
            now - self.turn.last_activity >= self.silence_threshold):
            
            return self._release_turn()
            
        return None
        
    def on_ai_started_speaking(self):
        """AI started speaking - HARD CLOSE user turn"""
        if self.turn.is_open:
            print(f"[HEAD] AI speaking, HARD CLOSING user turn")
            self.turn.is_open = False      # ← HARD CLOSE
            self.turn.ai_speaking = True
            
    def on_ai_finished_speaking(self):
        """AI finished speaking - reset for next turn"""
        self.turn = TurnState()
        print(f"[HEAD] AI finished, ready for next turn")
        
    def on_user_speech_detected(self):
        """User started speaking while AI is talking"""
        if self.turn.ai_speaking:
            print(f"[HEAD] User interrupted AI")
            # Keep turn open, don't reset buffer
            
    def _is_noise(self, transcript: str) -> bool:
        """Check if transcript is background noise"""
        words = transcript.lower().strip().split()
        if len(words) < 5:
            return True
            
        # Check for known noise phrases
        if any(phrase in transcript.lower() for phrase in self.noise_phrases):
            return True
            
        return False
        
    def _release_turn(self) -> str:
        """Release complete turn to InterviewBrain"""
        complete_transcript = self.turn.buffer.strip()
        
        print(f"[HEAD] Releasing turn: '{complete_transcript}'")
        
        # Close turn
        self.turn.is_open = False
        
        # Callback to InterviewBrain
        if self.on_turn_complete:
            self.on_turn_complete(complete_transcript)
            
        return complete_transcript
        
    def get_state(self) -> Dict:
        """Get current turn state for debugging"""
        return {
            "turn_open": self.turn.is_open,
            "buffer": self.turn.buffer,
            "ai_speaking": self.turn.ai_speaking,
            "stt_pending": self.turn.stt_pending,
            "last_activity": self.turn.last_activity
        }
