import streamlit as st
from src.model_handler import QwenModelHandler
from src.cache_manager import CacheManager
from src.fallback_handler import FallbackHandler
from src.utils import clean_text, format_response, timeout_handler
import time

# Initialize components
@st.cache_resource(show_spinner="Loading AI model... This may take a few minutes...")
def init_components():
    with st.spinner('Initializing... Please wait, this may take a few minutes on first load.'):
        try:
            components = {
                'cache': CacheManager(),
                'fallback': FallbackHandler()
            }
            # Load model with progress indicator
            st.info('Loading language model... This may take a few minutes on first run.')
            components['model'] = QwenModelHandler()
            return components
        except Exception as e:
            st.error(f"Error initializing components: {str(e)}")
            st.info("Using fallback responses until model is ready.")
            return {
                'model': None,
                'cache': CacheManager(),
                'fallback': FallbackHandler()
            }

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

    # Initialize session state for chat history
    if 'messages' not in st.session_state:
        st.session_state.messages = []

    # Display chat history
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Chat input
    if prompt := st.chat_input("Ask me about educational services in Chihuahua..."):
        # Add user message to chat history
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        # Clean the input
        cleaned_prompt = clean_text(prompt)

        # Check cache first
        cached_response = components['cache'].get_cached_response(cleaned_prompt)

        if cached_response:
            response = cached_response
        else:
            # Show thinking message
            with st.chat_message("assistant"):
                thinking_placeholder = st.empty()
                thinking_placeholder.markdown("🤔 Thinking...")

                try:
                    if components['model'] is None:
                        response = components['fallback'].get_fallback_response(cleaned_prompt)
                    else:
                        # Generate response with timeout
                        response = timeout_handler(
                            components['model'].generate_response
                        )(cleaned_prompt)

                        # Use fallback if model fails
                        if not response:
                            response = components['fallback'].get_fallback_response(cleaned_prompt)

                    # Cache the successful response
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