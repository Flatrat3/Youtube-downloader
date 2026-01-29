import google.generativeai as genai
import os
import json

class AnalysisService:
    def __init__(self, api_key=None):
        if not api_key:
            api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            print("Warning: GEMINI_API_KEY not set")
            # In production, might want to raise error
        else:
            genai.configure(api_key=api_key)
            self.model = genai.GenerativeModel('gemini-pro')

    def analyze(self, transcript: list):
        """
        Analyzes the transcript to find the best segment for a Short.
        transcript: list of {text, start, end}
        Returns: {start, end, reasoning, score}
        """
        # Convert transcript list to string for LLM
        transcript_text = "\n".join([f"[{t['start']:.2f}-{t['end']:.2f}] {t['text']}" for t in transcript])
        
        prompt = f"""
        You are a viral video editor. Your task is to select the Single Best continuous segment from the following transcript to create a viral YouTube Short (vertical video).
        
        Constraints:
        - Max duration: 180 seconds (3 minutes), ideally 60-90 seconds.
        - Must be a coherent, engaging standalone thought or story.
        - Start and End times must be precise (based on timestamps provided).
        - **IMPORTANT: The 'viral_title' and 'description' MUST be written in Azerbaijani language.**
        
        Transcript:
        {transcript_text}
        
        Return your answer in strictly valid JSON format:
        {{
            "start": <start_time_float>,
            "end": <end_time_float>,
            "viral_title": "<a click-baity, viral title for the short>",
            "description": "<a short engaging description with 3-5 hashtags>",
            "reasoning": "<why this part is viral>",
            "score": <1-10>
        }}
        """
        
        try:
            print("Sending transcript to Gemini for analysis...")
            response = self.model.generate_content(prompt)
            # Basic cleanup if markdown backticks are present
            cleaned_text = response.text.replace("```json", "").replace("```", "").strip()
            result = json.loads(cleaned_text)
            print(f"Gemini selected segment: {result}")
            return result
        except Exception as e:
            print(f"Error analyzing transcript: {e}")
            # Fallback: Just take first 60 seconds if analysis fails
            return {
                "start": 0, 
                "end": 60, 
                "viral_title": "Video Başlığı",
                "description": "#shorts #video #azərbaycan",
                "reasoning": "LLM xətası səbəbindən ehtiyat seçim", 
                "score": 1
            }
