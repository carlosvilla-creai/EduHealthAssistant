import json
from typing import Optional
from pathlib import Path

class FallbackHandler:
    def __init__(self):
        self.responses = self._load_responses()
        self.spanish_markers = {'hola', 'gracias', 'buenos', 'como', 'estas', 'español', 'hablas'}

    def _load_responses(self):
        """Load fallback responses from JSON file"""
        try:
            with open('data/responses.json', 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"Error loading responses: {str(e)}")
            return {}

    def _detect_language(self, query: str) -> str:
        """Detect if the query is in Spanish"""
        query_words = set(query.lower().split())
        if any(marker in query_words for marker in self.spanish_markers):
            return "es"
        return "en"

    def get_fallback_response(self, query: str) -> Optional[str]:
        """Generate fallback response using keywords"""
        try:
            # Detect language
            lang = self._detect_language(query)
            query_lower = query.lower()

            # Check for greeting patterns
            if any(word in query_lower for word in ['hello', 'hi', 'hey', 'hola']):
                return self.responses["greeting"][lang]

            # Check for keywords in the query
            for keyword in ['education', 'mental', 'school', 'university', 'counseling']:
                if keyword in query_lower or (lang == "es" and self._get_spanish_keyword(keyword) in query_lower):
                    return self.responses.get(keyword, {}).get(lang)

            # If no keywords match, return the default response
            return self.responses.get("default", {}).get(lang, 
                "I'm still initializing. Please wait a moment." if lang == "en" else 
                "Todavía me estoy inicializando. Por favor espera un momento.")

        except Exception as e:
            print(f"Error in fallback response: {str(e)}")
            return "System initializing..." if lang == "en" else "Sistema inicializando..."

    def _get_spanish_keyword(self, keyword: str) -> str:
        """Get Spanish equivalent of English keywords"""
        translations = {
            'education': 'educación',
            'mental': 'mental',
            'school': 'escuela',
            'university': 'universidad',
            'counseling': 'consejería'
        }
        return translations.get(keyword, keyword)