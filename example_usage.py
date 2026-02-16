"""
Example usage of the AI Interview System API.
Demonstrates the complete interview flow.
"""
import requests
import json

# Base URL - adjust if running on different host/port
BASE_URL = "http://localhost:8002/api/v1"


def example_interview_flow():
    """Example of complete interview flow"""
    
    # Step 1: Analyze Profile
    print("Step 1: Analyzing Job Description and Resume...")
    job_description = """
    We are looking for a Senior Python Developer with 5+ years of experience.
    Required skills: Python, FastAPI, PostgreSQL, Docker, AWS.
    Nice to have: Kubernetes, Redis, Microservices architecture.
    """
    
    resume = """
    John Doe
    Senior Software Engineer
    
    Experience:
    - 6 years of Python development
    - Expert in FastAPI and REST APIs
    - Proficient in PostgreSQL and database design
    - Experience with Docker and containerization
    - AWS certified
    
    Projects:
    - Built microservices architecture for e-commerce platform
    - Led team of 3 developers
    """
    
    response = requests.post(
        f"{BASE_URL}/interview/analyze",
        data={
            "job_description": job_description,
            "resume": resume
        }
    )
    
    if response.status_code != 200:
        print(f"Error: {response.status_code} - {response.text}")
        return
    
    result = response.json()
    session_id = result["session_id"]
    print(f"Session created: {session_id}")
    print(f"Profile Analysis: {json.dumps(result['profile_analysis'], indent=2)}")
    
    # Step 2: Start Interview
    print("\nStep 2: Starting interview...")
    response = requests.post(f"{BASE_URL}/interview/{session_id}/start")
    
    if response.status_code != 200:
        print(f"Error: {response.status_code} - {response.text}")
        return
    
    result = response.json()
    print(f"Interviewer: {result['response']['text']}")
    
    # Step 3: Simulate candidate responses
    candidate_responses = [
        "Hi, I'm John. I'm excited to be here today.",
        "I've been working with Python for about 6 years now.",
        "I used FastAPI in my last project to build a REST API for our e-commerce platform.",
        "I'm not entirely sure about that specific implementation detail.",
        "Could you repeat that question?",
    ]
    
    for i, candidate_text in enumerate(candidate_responses, 1):
        print(f"\nStep 3.{i}: Candidate responds...")
        print(f"Candidate: {candidate_text}")
        
        response = requests.post(
            f"{BASE_URL}/interview/{session_id}/respond",
            data={"text": candidate_text}
        )
        
        if response.status_code != 200:
            print(f"Error: {response.status_code} - {response.text}")
            continue
        
        result = response.json()
        print(f"Intent: {result['intent']['intent']} (confidence: {result['intent']['confidence']:.2f})")
        print(f"Interviewer: {result['response']['text']}")
        print(f"Phase: {result['state']['phase']}")
        
        # Get TTS audio (optional)
        # audio_response = requests.post(
        #     f"{BASE_URL}/interview/{session_id}/tts",
        #     data={"text": result['response']['text']}
        # )
        # if audio_response.status_code == 200:
        #     with open(f"response_{i}.mp3", "wb") as f:
        #         f.write(audio_response.content)
    
    # Step 4: End interview and get report
    print("\nStep 4: Ending interview and generating report...")
    response = requests.post(f"{BASE_URL}/interview/{session_id}/end")
    
    if response.status_code != 200:
        print(f"Error: {response.status_code} - {response.text}")
        return
    
    result = response.json()
    report = result["report"]
    
    print("\n" + "="*50)
    print("FINAL INTERVIEW REPORT")
    print("="*50)
    print(f"Communication: {report['communication']}/10")
    print(f"Technical Depth: {report['technical_depth']}/10")
    print(f"Problem Solving: {report['problem_solving']}/10")
    print(f"Confidence: {report['confidence']}/10")
    print(f"\nStrengths: {', '.join(report['strengths'])}")
    print(f"Weaknesses: {', '.join(report['weaknesses'])}")
    if report['red_flags']:
        print(f"Red Flags: {', '.join(report['red_flags'])}")
    print(f"\nHire Recommendation: {report['hire_recommendation']}")
    print(f"\nSummary:\n{report['summary']}")


if __name__ == "__main__":
    print("AI Interview System - Example Usage")
    print("="*50)
    print("\nMake sure the server is running:")
    print("  python main.py")
    print("\nOr:")
    print("  uvicorn main:app --reload")
    print("\n" + "="*50 + "\n")
    
    try:
        example_interview_flow()
    except requests.exceptions.ConnectionError:
        print("Error: Could not connect to server. Make sure it's running on http://localhost:8000")
    except Exception as e:
        print(f"Error: {e}")
