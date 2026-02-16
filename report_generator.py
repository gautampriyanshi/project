"""
ReportGenerator: Generates structured final interview report.
Uses GPT-4o to analyze conversation and produce professional report.
"""
import json
from typing import List, Dict, Any
from openai import OpenAI
from app.models.interview_models import InterviewReport, HireRecommendation, InterviewState


class ReportGenerator:
    """
    Generates structured interview reports from conversation history.
    Uses GPT-4o for comprehensive analysis.
    """
    
    def __init__(self, openai_client: OpenAI):
        self.client = openai_client
        self.model = "gpt-4o"
    
    def generate_report(
        self,
        conversation_history: List[Dict[str, str]],
        profile_analysis,
        interview_state: InterviewState,
        proctoring_data: Dict[str, Any] = None
    ) -> InterviewReport:
        """
        Generate final structured interview report.
        
        Args:
            conversation_history: Full conversation turns
            profile_analysis: Pre-interview analysis
            interview_state: Final interview state
            
        Returns:
            InterviewReport with scores and recommendations
        """
        prompt = self._build_report_prompt(
            conversation_history,
            profile_analysis,
            interview_state,
            proctoring_data
        )
        
        print(f"📊 === PROMPT BEING SENT TO OPENAI ===")
        print(f"📊 Prompt length: {len(prompt)} characters")
        print(f"📊 First 500 chars: {prompt[:500]}")
        print(f"📊 === END PROMPT DEBUG ===")
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": "You are a professional recruiter generating an interview report. "
                               "Be objective, evidence-based, and professional. "
                               "Output ONLY valid JSON. No natural language explanations."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            response_format={"type": "json_object"},
            temperature=0.3  # Lower temperature for more deterministic output
        )
        
        result_text = response.choices[0].message.content
        print(f"📊 OpenAI raw response: {result_text}")
        
        try:
            result_dict = json.loads(result_text)
            print(f"📊 Parsed result dict keys: {list(result_dict.keys())}")
            print(f"📊 Parsed result dict: {result_dict}")
        except json.JSONDecodeError as e:
            print(f"📊 JSON decode error: {e}")
            print(f"📊 Raw text was: {result_text}")
            # Create minimal result if JSON parsing fails
            result_dict = {"hire_recommendation": "MAYBE"}
        
        # Add proctoring data if available
        if proctoring_data:
            print(f"📊 Processing proctoring data: {list(proctoring_data.keys())}")
            
            # Extract BCI score if available
            if proctoring_data.get("final_report"):
                final_report = proctoring_data["final_report"]
                
                # Calculate BCI if not directly provided
                if "BCI" not in final_report:
                    # Extract components for BCI calculation
                    gaze_ratio = final_report.get("gaze_ratio", 0.7)
                    emotions = final_report.get("emotions", {})
                    blink_rate = final_report.get("blink_rate", 15.0)
                    
                    # Calculate individual scores using same logic as confidence_original.py
                    W_ATTENTIVENESS, W_EMOTION, W_VOICE, W_BEHAVIOR = 0.40, 0.30, 0.20, 0.10
                    attentiveness = max(0.0, 100.0 * gaze_ratio)
                    
                    # Emotion score (neutral + happy = good)
                    emo_neutral = emotions.get('neutral', 0.0) + emotions.get('happy', 0.0)
                    emotion_score = 100.0 * min(1.0, emo_neutral + 0.2)
                    
                    # Behavior score from blink rate (same logic as confidence_original.py)
                    ideal_low, ideal_high = 10.0, 25.0
                    if ideal_low <= blink_rate <= ideal_high:
                        behavior_score = 100.0
                    else:
                        dist = min(abs(blink_rate - ideal_low), abs(blink_rate - ideal_high))
                        behavior_score = max(20.0, 100.0 - dist * 3.0)
                    
                    # Voice score (placeholder - would need voice analysis)
                    voice_score = 70.0
                    
                    # Calculate BCI using same weights as confidence_original.py
                    BCI = (W_ATTENTIVENESS * attentiveness) + \
                           (W_EMOTION * emotion_score) + \
                           (W_VOICE * voice_score) + \
                           (W_BEHAVIOR * behavior_score)
                    
                    final_report["BCI"] = round(BCI, 2)
                    final_report["attentiveness"] = round(attentiveness, 2)
                    final_report["emotion_score"] = round(emotion_score, 2)
                    final_report["behavior_score"] = round(behavior_score, 2)
                    final_report["voice_score"] = round(voice_score, 2)
                    
                    print(f"📊 Calculated BCI: {BCI} (attentiveness: {attentiveness}, emotion: {emotion_score}, voice: {voice_score}, behavior: {behavior_score})")
                
                # Use BCI for confidence score
                result_dict["confidence"] = final_report.get("BCI", 7.0) / 10.0  # Convert 0-100 to 0-10 scale
                print(f"📊 Using BCI confidence score: {result_dict['confidence']}")
                
                # Extract gaze/attention data
                gaze_ratio = final_report.get("gaze_ratio", 0.7)
                result_dict["attention_focus"] = gaze_ratio * 10.0  # Convert 0-1 to 0-10 scale
                print(f"📊 Using proctoring attention_focus: {result_dict['attention_focus']} (from gaze_ratio: {gaze_ratio})")
                
                # Add BCI Graph data to profile
                bci_data = {
                    "BCI": final_report.get("BCI", 7.0),
                    "attentiveness": final_report.get("attentiveness", 7.0),
                    "emotion_score": final_report.get("emotion_score", 7.0),
                    "behavior_score": final_report.get("behavior_score", 7.0),
                    "voice_score": final_report.get("voice_score", 7.0)
                }
                
                # Add Attention & Focus data
                attention_data = {
                    "gaze_ratio": gaze_ratio,
                    "blink_rate": final_report.get("blink_rate", 15.0),
                    "on_screen_percentage": gaze_ratio * 100,
                    "events": final_report.get("events", [])
                }
                
                # Enhance profile with behavioral insights
                profile_text = result_dict.get("profile", "Candidate demonstrated adequate skills and experience for the role.")
                behavioral_insights = f"\n\nBehavioral Analysis:\n- BCI Score: {bci_data['BCI']}/100\n- Attention Focus: {attention_data['on_screen_percentage']:.1f}% on-screen\n- Blink Rate: {attention_data['blink_rate']:.1f} per minute\n- Emotion Score: {bci_data['emotion_score']}/100"
                
                result_dict["profile"] = profile_text + behavioral_insights
                result_dict["bci_graph_data"] = bci_data
                result_dict["attention_focus_data"] = attention_data
                
                print(f"📊 Enhanced profile with behavioral insights")
                print(f"📊 BCI Graph Data: {bci_data}")
                print(f"📊 Attention & Focus Data: {attention_data}")
                
                # If there's a specific timeline in gaze_analysis, map it
                if "events" in final_report:
                    result_dict["proctoring_timeline"] = final_report["events"]
        
        # Add default values for missing required fields
        defaults = {
            "communication": 7.0,
            "technical_depth": 7.0,
            "problem_solving": 7.0,
            "confidence": 7.0,
            "profile": "Candidate demonstrated adequate skills and experience for the role.",
            "attention_focus": 7.0,
            "strengths": [],
            "weaknesses": [],
            "red_flags": [],
            "summary": "Interview completed successfully."
        }
        
        print(f"📊 Defaults to add: {list(defaults.keys())}")
        
        # Merge defaults with actual results
        for key, default_value in defaults.items():
            if key not in result_dict:
                print(f"📊 Adding default for missing field: {key}")
                result_dict[key] = default_value
            else:
                print(f"📊 Field exists: {key} = {result_dict[key]}")
        
        print(f"📊 Final result dict keys: {list(result_dict.keys())}")
        print(f"📊 Final result dict: {result_dict}")
        
        # Validate and convert hire_recommendation string to enum
        rec_str = result_dict.get("hire_recommendation", "MAYBE").upper()
        try:
            result_dict["hire_recommendation"] = HireRecommendation[rec_str]
        except KeyError:
            result_dict["hire_recommendation"] = HireRecommendation.MAYBE
        
        print(f"📊 Report generated with fields: {list(result_dict.keys())}")
        return InterviewReport(**result_dict)
    
    def _build_report_prompt(
        self,
        history: List[Dict[str, str]],
        profile: any,
        state: InterviewState,
        proctoring_data: Dict[str, Any] = None
    ) -> str:
        """Build the report generation prompt"""
        
        conversation_text = "\n".join([
            f"{turn['role'].upper()}: {turn['content']}"
            for turn in history
        ])
        
        return """Analyze the following interview conversation and generate a structured report.

CANDIDATE PROFILE:
- Name: {profile.candidate_name}
- Experience Level: {profile.experience_level.value}
- Role: {profile.role_summary}
- Required Skills: {', '.join(profile.must_have_skills)}

INTERVIEW STATISTICS:
- Phase Reached: {state.phase.value}
- Questions Asked: {len(state.asked_questions)}
- Interruptions: {state.interruptions_count}
- Internet Issues: {state.internet_issues}
- Final Confidence: {state.candidate_confidence.value}

CONVERSATION:
{conversation_text}

Generate a JSON report with this structure:
{{
  "communication": 0.0-10.0,
  "technical_depth": 0.0-10.0,
  "problem_solving": 0.0-10.0,
  "confidence": 0.0-10.0,
  "profile": "detailed assessment of candidate's profile and fit",
  "attention_focus": 0.0-10.0,
  "strengths": ["strength1", "strength2", ...],
  "weaknesses": ["weakness1", "weakness2", ...],
  "red_flags": ["flag1", "flag2", ...],
  "hire_recommendation": "YES | MAYBE | NO",
  "summary": "2-3 paragraph professional summary"
}}

SCORING GUIDELINES:
- Communication: Clarity, articulation, listening skills
- Technical Depth: Depth of technical knowledge demonstrated
- Problem Solving: Approach to problems, analytical thinking
- Confidence: Self-assurance, composure under pressure
- Profile: Overall candidate profile assessment and role fit
- Attention Focus: Concentration, engagement, listening ability

RULES:
- Be objective and evidence-based
- Strengths/weaknesses must be supported by conversation
- Red flags: serious concerns (dishonesty, attitude, major gaps)
- Hire recommendation:
  * YES: Strong fit, meets requirements
  * MAYBE: Potential but concerns, or needs more evaluation
  * NO: Not a fit, significant gaps or red flags
- Summary: Professional, factual, no emojis, no opinions without evidence

Output ONLY JSON object, no additional text."""
