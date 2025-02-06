import streamlit as st
from src.model_handler import QwenModelHandler
from src.cache_manager import CacheManager
from src.fallback_handler import FallbackHandler
from src.utils import clean_text, format_response, timeout_handler
import time

# Initialize components
@st.cache_resource(show_spinner="Loading AI model... This may take a few minutes...")
def init_components():
    components = {
        'cache': CacheManager(),
        'fallback': FallbackHandler(),
        'model': None,
        'is_ready': False
    }

    try:
        # Initialize the model
        components['model'] = QwenModelHandler()
        components['is_ready'] = True
        return components
    except Exception as e:
        st.error(f"Error initializing model: {str(e)}")
        st.info("Using simplified responses until model is ready.")
        return components

def main():
    st.set_page_config(
        page_title="Chihuahua Educational Services Chatbot",
        page_icon="🎓",
        layout="wide"
    )

    # Main title and description
    st.title("🎓 Chihuahua Educational Services Assistant")
    st.markdown("""
    Welcome! I can help you find information about:
    - Educational institutions and services
    - Mental health resources
    - Student support services
    """)

    # Initialize components with loading state
    components = init_components()

    # Show loading message only if model is not ready
    if not components['is_ready']:
        st.warning("⚠️ El modelo de IA está cargando. Puedes hacer preguntas mientras tanto, pero las respuestas serán limitadas. / The AI model is loading. You can still ask questions, but responses will be limited.")
        st.info("Loading language model... This may take several minutes on first run.")

    # Initialize session state for chat history
    if 'messages' not in st.session_state:
        st.session_state.messages = []

    # Display chat history
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Chat input
    input_placeholder = ("Ask me about educational services in Chihuahua..." if components['is_ready'] 
                        else "Pregúntame mientras el modelo carga... / Ask questions while the model loads...")

    if prompt := st.chat_input(input_placeholder):
        # Add user message to chat history
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        # Clean the input
        cleaned_prompt = clean_text(prompt)

        # Check cache first
        cached_response = components['cache'].get_cached_response(cleaned_prompt)

        with st.chat_message("assistant"):
            thinking_placeholder = st.empty()

            if cached_response:
                response = cached_response
            else:
                thinking_placeholder.markdown("🤔 Procesando tu pregunta... / Processing your question...")

                try:
                    if not components['is_ready'] or components['model'] is None:
                        response = components['fallback'].get_fallback_response(cleaned_prompt)
                    else:
                        response = timeout_handler(
                            components['model'].generate_response
                        )(cleaned_prompt)

                        if not response:
                            response = components['fallback'].get_fallback_response(cleaned_prompt)

                    # Cache successful responses
                    if response:
                        components['cache'].cache_response(cleaned_prompt, response)

                except Exception as e:
                    st.error(f"An error occurred: {str(e)}")
                    response = components['fallback'].get_fallback_response(cleaned_prompt)

            # Format and display response
            formatted_response = format_response(response)
            thinking_placeholder.markdown(formatted_response)

            # Add assistant response to chat history
            st.session_state.messages.append(
                {"role": "assistant", "content": formatted_response}
            )

    # Add footer
    st.markdown("---")
    st.markdown(
        """
        <div style='text-align: center'>
            <p>Educational Services Chatbot for Chihuahua | Built with Streamlit and TinyLlama</p>
        </div>
        """,
        unsafe_allow_html=True
    )

if __name__ == "__main__":
    main()