import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
from typing import Optional
import gc
import time
import google.generativeai as genai
import os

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

            # Format prompt
            formatted_prompt = f"You are a helpful assistant providing information about educational and mental health services in Chihuahua, Mexico. User asks: {prompt}"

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

class TinyLlamaModelHandler:
    def __init__(self):
        self.model = None
        self.tokenizer = None
        self.device = torch.device("cpu")
        self.max_length = 512
        print("Starting TinyLlama initialization...")
        self.load_model()

    def load_model(self):
        """Load and optimize TinyLlama for CPU inference"""
        start_time = time.time()
        try:
            print("Step 1/4: Preparing to load TinyLlama model...")
            model_name = "TinyLlama/TinyLlama-1.1B-Chat-v1.0"

            # Clear memory before loading
            gc.collect()
            torch.cuda.empty_cache() if torch.cuda.is_available() else None

            print("Step 2/4: Loading tokenizer...")
            self.tokenizer = AutoTokenizer.from_pretrained(
                model_name,
                trust_remote_code=True,
                model_max_length=512
            )

            print("Step 3/4: Loading model...")
            self.model = AutoModelForCausalLM.from_pretrained(
                model_name,
                torch_dtype=torch.float32,
                trust_remote_code=True,
                device_map='auto',
                low_cpu_mem_usage=True
            )

            print("Step 4/4: Optimizing model for inference...")
            self.model.eval()
            torch.set_grad_enabled(False)

            elapsed_time = time.time() - start_time
            print(f"TinyLlama loaded successfully in {elapsed_time:.2f} seconds!")

        except Exception as e:
            print(f"Error loading TinyLlama model: {str(e)}")
            raise

    def generate_response(self, prompt: str, max_time: int = 30) -> Optional[str]:
        """Generate response with timeout"""
        try:
            formatted_prompt = f"<human>: {prompt}\n<assistant>:"
            inputs = self.tokenizer(formatted_prompt, return_tensors="pt", max_length=self.max_length, truncation=True)

            with torch.no_grad():
                start_time = time.time()
                outputs = self.model.generate(
                    inputs["input_ids"],
                    max_length=self.max_length,
                    num_return_sequences=1,
                    temperature=0.7,
                    do_sample=True,
                    pad_token_id=self.tokenizer.pad_token_id,
                    attention_mask=inputs["attention_mask"]
                )

                if time.time() - start_time > max_time:
                    print("Response generation timed out")
                    return None

            response = self.tokenizer.decode(outputs[0], skip_special_tokens=True)

            del outputs, inputs
            gc.collect()

            try:
                response = response.split("<assistant>:")[-1].strip()
            except:
                response = response.strip()

            return response

        except Exception as e:
            print(f"Error generating TinyLlama response: {str(e)}")
            return None

    def __del__(self):
        """Cleanup resources"""
        del self.model
        del self.tokenizer
        gc.collect()

def create_model_handler():
    """Factory function to create appropriate model handler"""
    try:
        # Try to get Gemini API key from environment
        api_key = os.getenv('GOOGLE_API_KEY')
        if api_key:
            print("Initializing Gemini model with API key...")
            return GeminiModelHandler(api_key)
    except Exception as e:
        print(f"Falling back to TinyLlama due to error: {str(e)}")

    print("Using TinyLlama as fallback model...")
    return TinyLlamaModelHandler()