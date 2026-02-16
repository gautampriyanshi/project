"""
PolicyEngine: Rule-based guardrails to prevent teaching/answering.
Ensures the interviewer never explains answers or provides hints.
"""
from typing import Optional
from app.models.interview_models import (
    PolicyDecision,
    PolicyAction,
    Intent,
    InterviewResponse
)


class PolicyEngine:
    """
    Policy engine with guardrails.
    Prevents the interviewer from teaching or answering questions.
    """
    
    def __init__(self):
        self.forbidden_patterns = [
            "here's how",
            "the answer is",
            "let me explain",
            "the correct answer",
            "you should know",
            "the way to solve",
            "here's a hint",
            "let me teach",
            "the solution is",
            "you need to",
            "here's what you",
        ]
    
    def evaluate(
        self,
        intent: Intent,
        interviewer_response: str,
        candidate_utterance: str = None
    ) -> PolicyDecision:
        """
        Evaluate if interviewer response violates policy.
        
        Args:
            intent: Classified candidate intent
            interviewer_response: Proposed interviewer response
            candidate_utterance: Original candidate utterance (optional)
            
        Returns:
            PolicyDecision with action and safe fallback if needed
        """
        # CRITICAL: Never answer questions from candidate
        if intent == Intent.QUESTION_BACK_TO_INTERVIEWER:
            return PolicyDecision(
                action=PolicyAction.RESTRICT,
                safe_fallback="Let's stay focused on the interview. Please answer to the best of your ability.",
                reason="Candidate asked a question - forbidden to answer"
            )
        
        # Check for teaching/explaining patterns in response
        response_lower = interviewer_response.lower()
        
        for pattern in self.forbidden_patterns:
            if pattern in response_lower:
                return PolicyDecision(
                    action=PolicyAction.RESTRICT,
                    safe_fallback="Let's continue with the interview.",
                    reason=f"Detected teaching pattern: {pattern}"
                )
        
        # Check for explicit answer giving
        if self._contains_answer(interviewer_response):
            return PolicyDecision(
                action=PolicyAction.RESTRICT,
                safe_fallback="Let's move on to the next question.",
                reason="Response appears to contain an answer"
            )
        
        # All checks passed
        return PolicyDecision(
            action=PolicyAction.ALLOW_RESPONSE,
            reason="Response complies with policy"
        )
    
    def _contains_answer(self, text: str) -> bool:
        """
        Heuristic check if text contains an answer.
        This is a simple check - can be enhanced with more sophisticated NLP.
        """
        text_lower = text.lower()
        
        # Patterns that suggest answering
        answer_indicators = [
            "because it",
            "since it",
            "the reason is",
            "it works by",
            "the approach is",
            "you would use",
            "the algorithm is",
        ]
        
        for indicator in answer_indicators:
            if indicator in text_lower:
                return True
        
        return False
    
    def get_safe_response_for_intent(
        self,
        intent: Intent,
        candidate_name: str
    ) -> Optional[str]:
        """
        Get safe, policy-compliant response for specific intents.
        
        Args:
            intent: Classified intent
            candidate_name: Candidate's name
            
        Returns:
            Safe response text or None
        """
        safe_responses = {
            Intent.INTERNET_ISSUE: f"That's okay, {candidate_name}. Let me know when you're ready.",
            Intent.DONT_KNOW: f"No worries, {candidate_name}. Let's move on.",
            Intent.CLARIFICATION_REQUEST: None,  # Will be handled by InterviewBrain (rephrase)
            Intent.INTERRUPTION: "Please let me finish, then you can respond.",
            Intent.OFF_TOPIC: "Let's stay focused on the interview questions.",
            Intent.QUESTION_BACK_TO_INTERVIEWER: "Let's stay focused on the interview. Please answer to the best of your ability.",
        }
        
        return safe_responses.get(intent)
