import nltk
import json
from typing import Optional
from pathlib import Path

class FallbackHandler:
    def __init__(self):
        self.responses = self._load_responses()
        try:
            nltk.download('punkt')
            nltk.download('averaged_perceptron_tagger')
            nltk.download('maxent_ne_chunker')
            nltk.download('words')
        except Exception as e:
            print(f"Error downloading NLTK data: {str(e)}")

    def _load_responses(self):
        """Load fallback responses from JSON file"""
        try:
            with open('data/responses.json', 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"Error loading responses: {str(e)}")
            return {}

    def get_fallback_response(self, query: str) -> Optional[str]:
        """Generate fallback response using NLTK"""
        try:
            # Tokenize and tag the query
            tokens = nltk.word_tokenize(query.lower())
            tagged = nltk.pos_tag(tokens)
            
            # Look for keywords in the query
            keywords = [word for word, tag in tagged if tag.startswith(('NN', 'VB'))]
            
            # Match keywords with predefined responses
            for keyword in keywords:
                if keyword in self.responses:
                    return self.responses[keyword]
            
            return self.responses.get("default", "I apologize, but I'm having trouble understanding. Could you please rephrase your question?")
            
        except Exception as e:
            print(f"Error in fallback response: {str(e)}")
            return "I apologize, but I'm currently unable to process your request."
