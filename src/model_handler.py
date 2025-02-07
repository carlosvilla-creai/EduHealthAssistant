import google.generativeai as genai
import os
from typing import Optional
import time

class GeminiModelHandler:
    def __init__(self, api_key: Optional[str] = None):
        self.model = None
        print("Starting Gemini model initialization...")
        self.load_model(api_key)

    def load_model(self, api_key: Optional[str] = None):
        """Initialize Gemini model with API key"""
        try:
            # Use provided API key or get from environment
            api_key = api_key or os.getenv('GOOGLE_API_KEY')
            if api_key:
                genai.configure(api_key=api_key)
                self.model = genai.GenerativeModel('gemini-pro')
                print("Successfully initialized Gemini model!")
            else:
                raise ValueError("No API key provided for Gemini")
        except Exception as e:
            print(f"Error loading Gemini model: {str(e)}")
            raise

    def generate_response(self, prompt: str, max_time: int = 30) -> Optional[str]:
        """Generate response using Gemini API"""
        try:
            start_time = time.time()

            # Format prompt with clear context and Spanish preference
            formatted_prompt = """
            Eres un asistente bilingüe especializado en servicios educativos y de salud mental en Chihuahua, México.
            Debes responder en el mismo idioma que use el usuario (español o inglés).
            Enfócate exclusivamente en proporcionar información sobre:
            - Servicios educativos en Chihuahua (universidades, escuelas, programas)
            - Servicios de salud mental en Chihuahua (clínicas, hospitales, recursos)
            - Información de contacto y ubicaciones de estos servicios

            Si el usuario pregunta algo fuera de estos temas, amablemente redirige la conversación hacia los servicios educativos o de salud mental en Chihuahua.

            Pregunta del usuario: {prompt}
            """

            # Generate response
            response = self.model.generate_content(formatted_prompt)

            # Check timeout
            if time.time() - start_time > max_time:
                print("Response generation timed out")
                return None

            return response.text

        except Exception as e:
            print(f"Error generating Gemini response: {str(e)}")
            return None

def create_model_handler():
    """Factory function to create model handler"""
    try:
        api_key = os.getenv('GOOGLE_API_KEY')
        if not api_key:
            raise ValueError("No se encontró la clave API de Google. Por favor, configura la clave API para continuar.")
        print("Initializing Gemini model...")
        return GeminiModelHandler(api_key)
    except Exception as e:
        print(f"Error initializing model: {str(e)}")
        raise