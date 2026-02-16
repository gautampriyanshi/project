"""
IntentClassifier: Classifies candidate utterances before processing.
Fast, deterministic classification using GPT-4o-mini.
"""
from openai import OpenAI
from app.models.interview_models import IntentClassification, Intent
import json


class IntentClassifier:
    """
    Classifies candidate utterances into predefined intents.
    Uses GPT-4o-mini for fast, cost-effective classification.
    """
    
    def __init__(self, openai_client: OpenAI):
        self.client = openai_client
        self.model = "gpt-4o-mini"
    
    def classify(
        self,
        utterance: str,
        current_question: str = None,
        interview_phase: str = None
    ) -> IntentClassification:
        """
        Classify candidate utterance intent.
        
        Args:
            utterance: Candidate's spoken/text input
            current_question: Current interview question (if any)
            interview_phase: Current interview phase
            
        Returns:
            IntentClassification with intent and confidence
        """
        if not utterance or utterance.strip() == "":
            return IntentClassification(intent=Intent.SILENCE, confidence=1.0)
        
        prompt = self._build_classification_prompt(
            utterance,
            current_question,
            interview_phase
        )
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": "You are an intent classifier for an AI interview system. "
                               "Classify the candidate's utterance into one of the predefined intents. "
                               "Output ONLY valid JSON."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            response_format={"type": "json_object"},
            temperature=0.1  # Very low temperature for deterministic classification
        )
        
        result_text = response.choices[0].message.content
        result_dict = json.loads(result_text)
        
        intent_str = result_dict.get("intent", "SILENCE").upper()
        confidence = float(result_dict.get("confidence", 0.5))
        
        try:
            intent = Intent[intent_str]
        except KeyError:
            intent = Intent.SILENCE
        
        return IntentClassification(intent=intent, confidence=confidence)
    
    def _build_classification_prompt(
        self,
        utterance: str,
        current_question: str = None,
        interview_phase: str = None
    ) -> str:
        """Build classification prompt"""
        context = ""
        if current_question:
            context += f"Current question: {current_question}\n"
        if interview_phase:
            context += f"Interview phase: {interview_phase}\n"
        
        return f"""Classify the candidate's utterance into one of these intents:

INTENTS:
- INTRO_RESPONSE: Responding to introduction or greeting
- ANSWER_TECH: Answering a technical question
- ANSWER_BEHAVIORAL: Answering a behavioral/situational question
- CLARIFICATION_REQUEST: Asking for clarification on the question
- DONT_KNOW: Expressing uncertainty or not knowing the answer
- INTERNET_ISSUE: Mentioning connection/audio issues
- INTERRUPTION: Interrupting the interviewer
- OFF_TOPIC: Going off-topic or irrelevant response
- QUESTION_BACK_TO_INTERVIEWER: Asking a question back to the interviewer
- SILENCE: No response or empty input

{context}
Candidate utterance: "{utterance}"

Return JSON:
{{
  "intent": "INTENT_NAME",
  "confidence": 0.0-1.0
}}

Rules:
- QUESTION_BACK_TO_INTERVIEWER: Any question directed at interviewer
- CLARIFICATION_REQUEST: Asking to repeat/rephrase the question
- DONT_KNOW: "I don't know", "Not sure", "Can't recall", etc.
- INTERNET_ISSUE: "Can't hear", "Connection issue", "Audio problem", etc.
- Be strict: if uncertain, choose the most likely intent."""
