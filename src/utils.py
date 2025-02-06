import time
from typing import Optional, Callable
from functools import wraps

def timeout_handler(func: Callable, timeout: int = 30) -> Callable:
    """Decorator to handle function timeouts"""
    @wraps(func)
    def wrapper(*args, **kwargs):
        start_time = time.time()
        result = None
        
        try:
            result = func(*args, **kwargs)
            if time.time() - start_time > timeout:
                return None
        except Exception as e:
            print(f"Error in {func.__name__}: {str(e)}")
            return None
            
        return result
    return wrapper

def clean_text(text: str) -> str:
    """Clean and normalize text input"""
    if not text:
        return ""
    
    # Remove extra whitespace
    text = " ".join(text.split())
    # Basic sanitization
    text = text.replace("<", "&lt;").replace(">", "&gt;")
    return text.strip()

def format_response(response: str) -> str:
    """Format the response for display"""
    if not response:
        return "I apologize, but I couldn't generate a response. Please try again."
    
    # Add proper spacing and formatting
    response = response.replace("\n\n", "\n")
    response = response.strip()
    
    return response
