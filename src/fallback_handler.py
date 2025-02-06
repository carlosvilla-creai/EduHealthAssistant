import json
from typing import Optional
from pathlib import Path

class FallbackHandler:
    def __init__(self):
        self.responses = self._load_responses()

    def _load_responses(self):
        """Load fallback responses from JSON file"""
        try:
            with open('data/responses.json', 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"Error loading responses: {str(e)}")
            return {}

    def get_fallback_response(self, query: str) -> Optional[str]:
        """Generate fallback response using keywords"""
        try:
            # Convert query to lowercase for matching
            query_lower = query.lower()

            # Check for keywords in the query
            for keyword in ['education', 'mental', 'school', 'university', 'counseling']:
                if keyword in query_lower:
                    return self.responses.get(keyword)

            # If no keywords match, return the default response
            return self.responses.get("default", 
                "I'm still initializing. Please wait a moment or try asking about education, schools, or mental health services in Chihuahua.")

        except Exception as e:
            print(f"Error in fallback response: {str(e)}")
            return "I'm currently initializing. Please try again in a moment."