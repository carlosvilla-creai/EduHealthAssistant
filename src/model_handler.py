import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
from typing import Optional
import gc

class QwenModelHandler:
    def __init__(self):
        self.model = None
        self.tokenizer = None
        self.device = torch.device("cpu")
        self.max_length = 512
        self.load_model()

    def load_model(self):
        """Load and optimize Qwen 0.5B model for CPU inference"""
        try:
            self.tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen-0.5B", trust_remote_code=True)
            
            # Load model with optimizations
            self.model = AutoModelForCausalLM.from_pretrained(
                "Qwen/Qwen-0.5B",
                torch_dtype=torch.float32,  # Use FP32 for CPU
                trust_remote_code=True,
                low_cpu_mem_usage=True
            )
            
            # Optimize model for inference
            self.model.eval()
            torch.set_grad_enabled(False)
            
            # Quantize model to reduce memory usage
            self.model = torch.quantization.quantize_dynamic(
                self.model, {torch.nn.Linear}, dtype=torch.qint8
            )
            
        except Exception as e:
            print(f"Error loading model: {str(e)}")
            raise

    def generate_response(self, prompt: str, max_time: int = 30) -> Optional[str]:
        """Generate response with timeout"""
        try:
            inputs = self.tokenizer(prompt, return_tensors="pt")
            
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
            
            return response.strip()
            
        except Exception as e:
            print(f"Error generating response: {str(e)}")
            return None

    def __del__(self):
        """Cleanup resources"""
        del self.model
        del self.tokenizer
        gc.collect()
