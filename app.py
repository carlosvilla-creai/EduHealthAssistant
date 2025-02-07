import streamlit as st
from src.model_handler import create_model_handler
from src.cache_manager import CacheManager
from src.fallback_handler import FallbackHandler
from src.utils import clean_text, format_response, timeout_handler
import gc
import time

# Performance optimization: Cache the component initialization
@st.cache_resource(show_spinner="Cargando el asistente... Por favor espere...")
def init_components():
    components = {
        'cache': CacheManager(),
        'fallback': FallbackHandler(),
        'model': None,
        'is_ready': False
    }

    try:
        # Initialize the model
        components['model'] = create_model_handler()
        components['is_ready'] = True
        return components
    except Exception as e:
        st.error(f"""
        Error al inicializar el asistente: {str(e)}

        Si este error persiste, por favor contacte al administrador.
        """)
        return components

# Performance optimization: Cache common UI elements
@st.cache_data
def get_welcome_message():
    return """
    ¡Bienvenido! Puedo ayudarte a encontrar información sobre:
    - Instituciones y servicios educativos en Chihuahua
    - Recursos y servicios de salud mental
    - Información de contacto y ubicaciones

    Pregunta en español o inglés sobre estos servicios en Chihuahua.
    """

def main():
    # Performance optimization: Set page config once
    if 'page_config_set' not in st.session_state:
        st.set_page_config(
            page_title="Asistente de Chihuahua",
            page_icon="🎓",
            layout="wide"
        )
        st.session_state.page_config_set = True

    # Initialize components with caching
    components = init_components()

    # Performance optimization: Use cached welcome message
    st.title("🎓 Asistente de Servicios de Chihuahua")
    st.markdown(get_welcome_message())

    # Show error message if model is not ready
    if not components['is_ready']:
        st.error(
            "⚠️ El asistente no está disponible en este momento. Por favor, intente más tarde."
        )
        return

    # Initialize session state for chat history if needed
    if 'messages' not in st.session_state:
        st.session_state.messages = []

    # Performance optimization: Render chat history efficiently
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Chat input and response handling
    if prompt := st.chat_input("Pregunta sobre servicios educativos o de salud mental en Chihuahua..."):
        # Clean input
        cleaned_prompt = clean_text(prompt)

        # Update UI for user message
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        # Check cache
        cached_response = components['cache'].get_cached_response(cleaned_prompt)

        with st.chat_message("assistant"):
            thinking_placeholder = st.empty()

            try:
                if cached_response:
                    response = cached_response
                else:
                    thinking_placeholder.markdown("🤔 Analizando tu pregunta...")

                    # Generate response with timeout
                    response = components['model'].generate_response(cleaned_prompt)

                    if response:
                        # Cache successful response
                        components['cache'].cache_response(cleaned_prompt, response)
                    else:
                        response = "Lo siento, hubo un problema al generar la respuesta. Por favor, intenta reformular tu pregunta."

            except Exception as e:
                st.error(f"Error: {str(e)}")
                response = "Lo siento, ocurrió un error. Por favor, intenta de nuevo más tarde."

            # Format and display response
            formatted_response = format_response(response)
            thinking_placeholder.markdown(formatted_response)

            # Update chat history
            st.session_state.messages.append({
                "role": "assistant",
                "content": formatted_response
            })

        # Performance optimization: Clear memory after response
        gc.collect()

    # Add footer with minimal HTML
    st.markdown("---")
    st.markdown(
        """<div style='text-align: center; position: fixed; bottom: 0; left: 0; 
        right: 0; background-color: white; padding: 10px; z-index: 999; 
        border-top: 1px solid #e5e5e5;'>
        <p style='margin: 0;'>Chatbot de Servicios para Chihuahua | 
        Desarrollado con Streamlit y Google Gemini</p></div>""",
        unsafe_allow_html=True
    )

if __name__ == "__main__":
    main()