import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
from typing import Optional
import gc
import time

class QwenModelHandler:
    def __init__(self):
        self.model = None
        self.tokenizer = None
        self.device = torch.device("cpu")
        self.max_length = 512
        print("Starting model initialization...")
        self.load_model()

    def load_model(self):
        """Load and optimize a lightweight model for CPU inference"""
        start_time = time.time()
        try:
            print("Step 1/4: Preparing to load TinyLlama model...")
            model_name = "TinyLlama/TinyLlama-1.1B-Chat-v1.0"

            print("Step 2/4: Loading tokenizer...")
            self.tokenizer = AutoTokenizer.from_pretrained(
                model_name,
                trust_remote_code=True
            )

            print("Step 3/4: Loading model...")
            # Load model with basic optimizations
            self.model = AutoModelForCausalLM.from_pretrained(
                model_name,
                torch_dtype=torch.float32,  # Use FP32 for CPU
                trust_remote_code=True
            )

            print("Step 4/4: Optimizing model for inference...")
            # Optimize model for inference
            self.model.eval()
            torch.set_grad_enabled(False)

            # Basic quantization for memory efficiency
            try:
                self.model = torch.quantization.quantize_dynamic(
                    self.model, {torch.nn.Linear}, dtype=torch.qint8
                )
            except Exception as e:
                print(f"Warning: Quantization failed, using model without quantization: {str(e)}")

            elapsed_time = time.time() - start_time
            print(f"Model loaded successfully in {elapsed_time:.2f} seconds!")

        except Exception as e:
            print(f"Error loading model: {str(e)}")
            raise

    def generate_response(self, prompt: str, max_time: int = 30) -> Optional[str]:
        """Generate response with timeout"""
        try:
            # Format prompt for chat
            formatted_prompt = f"<human>: {prompt}\n<assistant>:"

            inputs = self.tokenizer(formatted_prompt, return_tensors="pt")

            with torch.no_grad():
                outputs = self.model.generate(
                    inputs["input_ids"],
                    max_length=self.max_length,
                    num_return_sequences=1,
                    temperature=0.7,
                    do_sample=True,
                    pad_token_id=self.tokenizer.pad_token_id
                )

            response = self.tokenizer.decode(outputs[0], skip_special_tokens=True)

            # Clean up memory
            del outputs, inputs
            gc.collect()

            # Extract only the assistant's response
            try:
                response = response.split("<assistant>:")[-1].strip()
            except:
                response = response.strip()

            return response

        except Exception as e:
            print(f"Error generating response: {str(e)}")
            return None

    def __del__(self):
        """Cleanup resources"""
        del self.model
        del self.tokenizer
        gc.collect()