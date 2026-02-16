"""
InterviewBrain: LLM-driven interviewer with adaptive difficulty.
Generates appropriate questions and responses based on context.
Human, conversational, but strictly non-instructional.
"""

import time
from typing import Optional, List, Dict
from openai import OpenAI

from app.models.interview_models import (
    InterviewResponse,
    InterviewPhase,
    ExperienceLevel,
    CandidateConfidence,
    InterviewState
)

_PENDING_WINDOW_SEC = 2.0


class InterviewBrain:
    """
    Core LLM-driven interviewer.
    Adapts difficulty based on experience level and confidence.
    Never teaches or provides hints.
    Sounds natural and human, not robotic.
    """

    def __init__(self, openai_client: OpenAI):
        self.client = openai_client
        self.model = "gpt-4o"  # Optimized for conversational reasoning

    def generate_response(
        self,
        session_state: InterviewState,
        profile_analysis,
        intent: str,
        candidate_utterance: Optional[str] = None,
        conversation_history: List[Dict[str, str]] = None
    ) -> InterviewResponse:
        """
        Generate interviewer response based on context.
        """
        # InterviewBrain assumes: "If text reached me, it's a complete human answer"
        candidate_utterance = candidate_utterance.strip() if candidate_utterance else ""

        prompt = self._build_interviewer_prompt(
            session_state,
            profile_analysis,
            intent,
            candidate_utterance,
            conversation_history
        )

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": self._get_system_prompt(
                        profile_analysis.experience_level,
                        session_state.phase
                    )
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.65,      # Natural but controlled
            max_tokens=180,        # Short responses = low latency + realism
            stream=False
        )

        response_text = response.choices[0].message.content.strip()

        next_phase = self._determine_phase_transition(
            session_state.phase,
            len(session_state.asked_questions)
        )

        return InterviewResponse(
            text=response_text,
            should_continue=True,
            next_phase=next_phase
        )

    # ---------------------------------------------------------
    # SYSTEM PROMPT
    # ---------------------------------------------------------

    def _get_system_prompt(
        self,
        experience_level: ExperienceLevel,
        phase: InterviewPhase
    ) -> str:
        """
        System prompt controlling interviewer behavior.
        """

        base_prompt = """
You are a senior interviewer having a real, human conversation with a candidate.

GLOBAL RULES (STRICT):
- NEVER explain answers
- NEVER teach, hint, or guide
- NEVER answer candidate questions
- NEVER evaluate correctness verbally
- NEVER sound robotic or scripted
- Ask ONE question at a time
- Keep responses concise and conversational
- You may acknowledge briefly ("got it", "nice", "makes sense")
- Do NOT use bullet points
- Do NOT include meta commentary
- Output ONLY what the interviewer says

NAME USAGE GUIDANCE:
- INTRO, WARMUP: name usage is welcome
- TECH, PROJECT: name usage should be rare
- BEHAVIORAL: name usage can show empathy
- CLOSING: name usage is encouraged

TONE:
- Calm
- Warm
- Professional
- Human
"""

        phase_tone = {
            InterviewPhase.INTRO: """
PHASE: INTRO
- Friendly and welcoming
- Light, conversational
- Ease the candidate in
""",
            InterviewPhase.WARMUP: """
PHASE: WARMUP
- Curious and engaging
- Resume-based questions
- Build comfort
""",
            InterviewPhase.TECH: """
PHASE: TECHNICAL
- Focused and precise
- Still conversational
- No intimidation
""",
            InterviewPhase.PROJECT: """
PHASE: PROJECT
- Interested and probing
- Ask about decisions and challenges
""",
            InterviewPhase.BEHAVIORAL: """
PHASE: BEHAVIORAL
- Situational and reflective
- Encourage structured responses
""",
            InterviewPhase.CLOSING: """
PHASE: CLOSING
- Polite and appreciative
- Smooth wrap-up
"""
        }

        difficulty_prompt = {
            ExperienceLevel.FRESHER: """
DIFFICULTY:
- Focus on fundamentals
- Basic concepts and understanding
- Simple scenarios
""",
            ExperienceLevel.MID: """
DIFFICULTY:
- Practical implementation
- Trade-offs and reasoning
- Real-world constraints
""",
            ExperienceLevel.SENIOR: """
DIFFICULTY:
- Architecture and scale
- Leadership and decision-making
- Long-term impact
"""
        }

        return (
            base_prompt
            + phase_tone.get(phase, "")
            + difficulty_prompt.get(experience_level, "")
        )

    # ---------------------------------------------------------
    # PROMPT BUILDER
    # ---------------------------------------------------------

    def _build_interviewer_prompt(
        self,
        state: InterviewState,
        profile: any,
        intent: str,
        candidate_utterance: Optional[str],
        history: List[Dict[str, str]]
    ) -> str:
        """
        Build contextual prompt for interviewer response.
        """

        phase_guidance = {
            InterviewPhase.INTRO:
                "Acknowledge briefly and invite the candidate to introduce themselves.",
            InterviewPhase.WARMUP:
                "Ask about background or resume. Keep it light.",
            InterviewPhase.TECH:
                f"Ask about {', '.join(profile.must_have_skills[:3])}. Focus on practical application.",
            InterviewPhase.PROJECT:
                "Ask about projects. Probe decisions, challenges, and outcomes.",
            InterviewPhase.BEHAVIORAL:
                "Ask situational questions. Encourage structured answers.",
            InterviewPhase.CLOSING:
                "Thank the candidate and ask if they have any questions."
        }

        context = f"""
CANDIDATE NAME: {profile.candidate_name}
EXPERIENCE LEVEL: {profile.experience_level.value}
CURRENT PHASE: {state.phase.value}
CONFIDENCE LEVEL: {state.candidate_confidence.value}
CURRENT QUESTION: {state.current_question or "None"}
QUESTIONS ASKED SO FAR: {len(state.asked_questions)}

PHASE GOAL:
{phase_guidance.get(state.phase, "Continue naturally.")}
"""

        if candidate_utterance:
            context += f"""
CANDIDATE INTENT: {intent}
CANDIDATE RESPONSE:
"{candidate_utterance}"
"""

        if history:
            context += "\nRECENT CONVERSATION:\n"
            for turn in history[-6:]:
                context += f"{turn['role'].upper()}: {turn['content']}\n"

        intent_instructions = {
            "CLARIFICATION_REQUEST":
                "Rephrase the question slightly. Do not explain.",
            "DONT_KNOW":
                "Acknowledge briefly and move on to the next question.",
            "INTERNET_ISSUE":
                "Be reassuring and patient.",
            "ANSWER_TECH":
                "Acknowledge briefly, then ask a follow-up or move on.",
            "ANSWER_BEHAVIORAL":
                "Acknowledge briefly, then probe deeper if useful.",
            "INTRO_RESPONSE":
                "Acknowledge and transition to warm-up."
        }

        if intent in intent_instructions:
            context += f"\nSPECIAL INSTRUCTION:\n{intent_instructions[intent]}\n"

        context += """
Now respond as the interviewer.
Keep it human, brief, and natural.
Ask only ONE question.
"""

        return context

    # ---------------------------------------------------------
    # PHASE TRANSITION LOGIC
    # ---------------------------------------------------------

    def _determine_phase_transition(
        self,
        current_phase: InterviewPhase,
        asked_count: int
    ) -> Optional[InterviewPhase]:
        """
        Rule-based phase transitions.
        """

        try:
            if current_phase == InterviewPhase.INTRO and asked_count >= 2:
                return InterviewPhase.WARMUP

            if current_phase == InterviewPhase.WARMUP and asked_count >= 3:
                return InterviewPhase.TECH

            if current_phase == InterviewPhase.TECH and asked_count >= 8:
                return InterviewPhase.PROJECT

            if current_phase == InterviewPhase.PROJECT and asked_count >= 11:
                return InterviewPhase.BEHAVIORAL

            if current_phase == InterviewPhase.BEHAVIORAL and asked_count >= 14:
                return InterviewPhase.CLOSING

        except Exception:
            pass

        return None
# """
# DEMO MODE InterviewBrain (FINAL – FRIENDLY + CONTEXTUAL)
# =======================================================
# Exactly 4 questions.
# LLM-humanized phrasing.
# Deterministic flow.
# Robust against STT fragmentation and hallucinations.
# """

# from typing import Optional, List, Dict
# import time
# from openai import OpenAI

# from app.models.interview_models import (
#     InterviewResponse,
#     InterviewPhase,
#     InterviewState
# )


# class InterviewBrain:
#     def __init__(self, openai_client: OpenAI):
#         self.client = openai_client
#         self.model = "gpt-4o"

#         # Hard block only TRUE junk / TTS leakage
#         self.JUNK_UTTERANCES = {
#             "thank you",
#             "thanks",
#             "thank you for watching",
#             "ok",
#             "okay",
#             "yes",
#             "yeah",
#             "fine",
#             "nice",
#             "good",
#             "i enjoyed it"
#         }

#     # ---------------------------------------------------------
#     # LLM HELPER — ONLY REPHRASES, NEVER DECIDES FLOW
#     # ---------------------------------------------------------
#     def _humanize_question(self, base_question: str, last_answer: str) -> str:
#         last_answer = last_answer or ""

#         prompt = f"""
# You are a friendly professional interviewer.

# The candidate just said:
# "{last_answer}"

# Rewrite the interview question below so it:
# - Briefly acknowledges the candidate’s answer
# - Sounds natural and conversational
# - Asks ONLY ONE question
# - Does NOT introduce new topics

# Base question:
# "{base_question}"
# """

#         response = self.client.chat.completions.create(
#             model=self.model,
#             messages=[
#                 {"role": "system", "content": "You are a calm, human interviewer."},
#                 {"role": "user", "content": prompt}
#             ],
#             temperature=0.4,
#             max_tokens=60
#         )

#         return response.choices[0].message.content.strip()

#     # ---------------------------------------------------------
#     # MAIN ENTRY POINT
#     # ---------------------------------------------------------
#     def generate_response(
#         self,
#         session_state: InterviewState,
#         profile_analysis,
#         intent: str,
#         candidate_utterance: Optional[str] = None,
#         conversation_history: List[Dict[str, str]] = None
#     ) -> InterviewResponse:

#         asked = len(session_state.asked_questions)

#         # -------------------------------------------------
#         # 🛑 SEMANTIC STT GUARD (MERGE + WAIT)
#         # -------------------------------------------------
#         if candidate_utterance:
#             cleaned = candidate_utterance.strip().lower()

#             # Initialize buffer if missing
#             if not hasattr(session_state, "_pending_text"):
#                 session_state._pending_text = ""
#                 session_state._pending_ts = 0.0

#             # Drop pure junk immediately
#             if cleaned in self.JUNK_UTTERANCES:
#                 return InterviewResponse(
#                     text=session_state.current_question or "",
#                     should_continue=True,
#                     next_phase=None
#                 )

#             # Append fragment
#             if session_state._pending_text:
#                 session_state._pending_text += " " + candidate_utterance.strip()
#             else:
#                 session_state._pending_text = candidate_utterance.strip()

#             session_state._pending_ts = time.time()

#             merged = session_state._pending_text.strip()

#             # 🚨 Incomplete thought → wait
#             if len(merged.split()) < 3 and not any(p in merged for p in ".!?"):
#                 return InterviewResponse(
#                     text=session_state.current_question or "",
#                     should_continue=True,
#                     next_phase=None
#                 )

#             # ✅ Accept merged answer
#             candidate_utterance = merged
#             session_state._pending_text = ""

#         # -------------------------------------------------
#         # Q1 — INTRO (FIXED)
#         # -------------------------------------------------
#         if asked == 0:
#             text = (
#                 "Hi Priyanshi Sharma, it’s really nice to meet you today. "
#                 "Hope you’re doing well. Before we get started, could you "
#                 "briefly introduce yourself?"
#             )
#             session_state.asked_questions.append(text)
#             session_state.current_question = text

#             return InterviewResponse(
#                 text=text,
#                 should_continue=True,
#                 next_phase=InterviewPhase.WARMUP
#             )

#         # -------------------------------------------------
#         # Q2 — HOBBIES
#         # -------------------------------------------------
#         if asked == 1:
#             base = "What do you enjoy doing in your free time?"
#             text = self._humanize_question(base, candidate_utterance)

#             session_state.asked_questions.append(text)
#             session_state.current_question = text

#             return InterviewResponse(
#                 text=text,
#                 should_continue=True,
#                 next_phase=InterviewPhase.WARMUP
#             )

#         # -------------------------------------------------
#         # Q3 — INTEREST IN FIELD
#         # -------------------------------------------------
#         if asked == 2:
#             base = "When did you first start working seriously in this field?"
#             text = self._humanize_question(base, candidate_utterance)

#             session_state.asked_questions.append(text)
#             session_state.current_question = text

#             return InterviewResponse(
#                 text=text,
#                 should_continue=True,
#                 next_phase=InterviewPhase.TECH
#             )

#         # -------------------------------------------------
#         # Q4 — RESUME / TECH
#         # -------------------------------------------------
#         if asked == 3:
#             base = (
#                 "Looking at your resume, I saw that you’ve worked with NLP and OpenCV. "
#                 "Could you explain how you used them in real-world projects?"
#             )
#             text = self._humanize_question(base, candidate_utterance)

#             session_state.asked_questions.append(text)
#             session_state.current_question = text

#             return InterviewResponse(
#                 text=text,
#                 should_continue=False,
#                 next_phase=InterviewPhase.CLOSING
#             )

#         # -------------------------------------------------
#         # HARD STOP
#         # -------------------------------------------------
#         return InterviewResponse(
#             text="Thank you, Priyanshi. That’s all from my side.",
#             should_continue=False,
#             next_phase=InterviewPhase.CLOSING
#         )
