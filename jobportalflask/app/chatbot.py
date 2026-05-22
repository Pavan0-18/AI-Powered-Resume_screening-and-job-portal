import json
import os

try:
    from huggingface_hub import InferenceClient
except Exception:
    InferenceClient = None

# Get token from environment variable for security
hf_token = os.getenv('HUGGINGFACE_TOKEN', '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')

client = None
if InferenceClient:
    client = InferenceClient(
        model="google/flan-t5-large",
        token=hf_token
    )

def generate_counseling_response(resume_text):
    if client is None:
        return {"error": "AI counseling service is unavailable in this environment."}
    prompt = f"""
You are an AI career advisor. Analyze the following resume and return your response in the following strict JSON format:

{{
  "job_title": "string",
  "extracted_skills": ["skill1", "skill2", "..."],
  "skill_gaps": ["gap1", "gap2", "..."],
  "match_score": "percentage as integer between 0 and 100",
  "career_advice": "short paragraph of suggestions",
  "certification_recommendations": ["cert1", "cert2", "..."]
}}

Resume:
{resume_text}
"""

    try:
        response = client.text_generation(prompt=prompt, max_new_tokens=512)
        response = response.strip().split("```")[-1].strip()  # Clean wrapping if model returns code block
        parsed = json.loads(response)
        return parsed
    except json.JSONDecodeError:
        return {"error": "Failed to parse AI response. Raw response: " + response}
    except Exception as e:
        return {"error": str(e)}
