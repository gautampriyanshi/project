"""
InterviewStateManager: Manages interview state machine and persistence.
Handles state transitions and maintains conversation history.
"""
from typing import Optional, Dict, Any
from app.models.interview_models import (
    InterviewState,
    InterviewPhase,
    CandidateConfidence,
    InterviewSession
)


class InterviewStateManager:
    """
    Manages interview state machine.
    Handles state transitions, persistence, and history tracking.
    """
    
    def __init__(self):
        # In-memory storage (replace with Redis/DB in production)
        self._sessions: Dict[str, InterviewSession] = {}
    
    def create_session(
        self,
        session_id: str,
        profile_analysis
    ) -> InterviewSession:
        """
        Create a new interview session with initial state.
        
        Args:
            session_id: Unique session identifier
            profile_analysis: ProfileAnalysis object
            
        Returns:
            InterviewSession with initial state
        """
        initial_state = InterviewState(
            phase=InterviewPhase.INTRO,
            candidate_confidence=CandidateConfidence.MEDIUM
        )
        
        session = InterviewSession(
            session_id=session_id,
            profile_analysis=profile_analysis,
            state=initial_state
        )
        
        self._sessions[session_id] = session
        return session
    
    def get_session(self, session_id: str) -> Optional[InterviewSession]:
        """Get session by ID"""
        return self._sessions.get(session_id)
    
    def update_state(
        self,
        session_id: str,
        phase: Optional[InterviewPhase] = None,
        current_question: Optional[str] = None,
        candidate_confidence: Optional[CandidateConfidence] = None,
        increment_interruptions: bool = False,
        increment_internet_issues: bool = False
    ) -> InterviewSession:
        """
        Update interview state.
        
        Args:
            session_id: Session identifier
            phase: New phase if transitioning
            current_question: Current question text
            candidate_confidence: Updated confidence level
            increment_interruptions: Increment interruption counter
            increment_internet_issues: Increment internet issues counter
            
        Returns:
            Updated InterviewSession
        """
        session = self._sessions.get(session_id)
        if not session:
            raise ValueError(f"Session {session_id} not found")
        
        state = session.state
        
        if phase:
            state.phase = phase
        
        if current_question:
            state.current_question = current_question
            if current_question not in state.asked_questions:
                state.asked_questions.append(current_question)
        
        if candidate_confidence:
            state.candidate_confidence = candidate_confidence
        
        if increment_interruptions:
            state.interruptions_count += 1
        
        if increment_internet_issues:
            state.internet_issues += 1
        
        return session
    
    def add_conversation_turn(
        self,
        session_id: str,
        role: str,
        content: str
    ) -> InterviewSession:
        """
        Add a conversation turn to history.
        
        Args:
            session_id: Session identifier
            role: 'interviewer' or 'candidate'
            content: Message content
            
        Returns:
            Updated InterviewSession
        """
        session = self._sessions.get(session_id)
        if not session:
            raise ValueError(f"Session {session_id} not found")
        
        session.state.conversation_history.append({
            "role": role,
            "content": content
        })
        
        return session
    
    def transition_phase(
        self,
        session_id: str,
        next_phase: InterviewPhase
    ) -> InterviewSession:
        """
        Transition to next interview phase.
        
        Args:
            session_id: Session identifier
            next_phase: Target phase
            
        Returns:
            Updated InterviewSession
        """
        session = self._sessions.get(session_id)
        if not session:
            raise ValueError(f"Session {session_id} not found")
        
        session.state.phase = next_phase
        session.state.current_question = None  # Clear current question on phase change
        
        return session
    
    def get_conversation_history(self, session_id: str) -> list:
        """Get conversation history for a session"""
        session = self._sessions.get(session_id)
        if not session:
            return []
        return session.state.conversation_history.copy()
