"""
ProfileAnalysisService: Analyzes Job Description and Resume before interview.
Outputs structured JSON for seeding the interview.
"""
import json
from typing import Dict, Any
from openai import OpenAI
from app.models.interview_models import ProfileAnalysis, ExperienceLevel


class ProfileAnalysisService:
    """
    Service for analyzing job descriptions and resumes.
    Uses GPT-4o to extract structured information.
    """
    
    def __init__(self, openai_client: OpenAI):
        self.client = openai_client
        self.model = "gpt-4o"
    
    def analyze(self, job_description: str, resume: str) -> ProfileAnalysis:
        """
        Analyze JD and Resume, return structured ProfileAnalysis.
        
        Args:
            job_description: Job description text
            resume: Resume text
            
        Returns:
            ProfileAnalysis object with structured data
        """
        prompt = self._build_analysis_prompt(job_description, resume)
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": "You are a professional recruiter analyzing job descriptions and resumes. "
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
        result_dict = json.loads(result_text)
        
        # Validate and convert experience_level string to enum
        exp_level_str = result_dict.get("experience_level", "MID").upper()
        try:
            result_dict["experience_level"] = ExperienceLevel[exp_level_str]
        except KeyError:
            result_dict["experience_level"] = ExperienceLevel.MID
        
        return ProfileAnalysis(**result_dict)
    
    def _build_analysis_prompt(self, job_description: str, resume: str) -> str:
        """Build the analysis prompt for GPT-4o"""
        return f"""Analyze the following Job Description and Resume.

JOB DESCRIPTION:
{job_description}

RESUME:
{resume}

Extract and return a JSON object with the following structure:
{{
  "candidate_name": "string (extract from resume)",
  "role_summary": "string (brief 2-3 sentence summary of the role)",
  "experience_level": "FRESHER | MID | SENIOR (assess based on years and complexity)",
  "must_have_skills": ["skill1", "skill2", ...],
  "nice_to_have_skills": ["skill1", "skill2", ...],
  "resume_strengths": ["strength1", "strength2", ...],
  "resume_gaps": ["gap1", "gap2", ...],
  "suggested_question_topics": ["topic1", "topic2", ...]
}}

Rules:
- Be objective and factual
- No conversational tone
- Experience level: FRESHER (0-2 years), MID (3-7 years), SENIOR (8+ years)
- Must have skills: explicitly required in JD
- Nice to have: preferred but not mandatory
- Resume gaps: missing skills/experience compared to JD
- Suggested topics: areas to probe during interview

Output ONLY the JSON object, no additional text."""
