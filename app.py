import streamlit as st
from src.model_handler import create_model_handler
from src.cache_manager import CacheManager
from src.fallback_handler import FallbackHandler
from src.utils import clean_text, format_response, timeout_handler
import time

# Initialize components
@st.cache_resource(
    show_spinner="Cargando modelo de IA... Esto puede tomar unos minutos...")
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
        st.error(f"Error al inicializar el modelo: {str(e)}")
        st.info(
            "Usando respuestas simplificadas hasta que el modelo esté listo.")
        return components

def main():
    st.set_page_config(page_title="Asistente de Chihuahua",
                       page_icon="🎓",
                       layout="wide")

    # Main title and description
    st.title("🎓 Asistente de Servicios de Chihuahua")
    st.markdown("""
    ¡Bienvenido! Puedo ayudarte a encontrar información sobre:
    - Instituciones y servicios educativos
    - Recursos de salud mental
    - Servicios de apoyo estudiantil
    """)

    # Initialize components with loading state
    components = init_components()

    # Show loading message only if model is not ready
    if not components['is_ready']:
        st.warning(
            "⚠️ El modelo de IA está cargando. Puedes hacer preguntas mientras tanto, pero las respuestas serán limitadas."
        )
        st.info(
            "Cargando modelo de lenguaje... Esto puede tomar varios minutos en la primera ejecución."
        )

    # Initialize session state for chat history
    if 'messages' not in st.session_state:
        st.session_state.messages = []

    # Display chat history
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Chat input
    input_placeholder = ("Pregunta sobre servicios en Chihuahua..."
                         if components['is_ready'] else
                         "Puedes hacer preguntas mientras el modelo carga...")

    if prompt := st.chat_input(input_placeholder):
        # Add user message to chat history
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        # Clean the input
        cleaned_prompt = clean_text(prompt)

        # Check cache first
        cached_response = components['cache'].get_cached_response(
            cleaned_prompt)

        with st.chat_message("assistant"):
            thinking_placeholder = st.empty()

            if cached_response:
                response = cached_response
            else:
                thinking_placeholder.markdown("🤔 Procesando tu pregunta...")

                try:
                    if not components['is_ready'] or components[
                            'model'] is None:
                        response = components[
                            'fallback'].get_fallback_response(cleaned_prompt)
                    else:
                        response = timeout_handler(
                            components['model'].generate_response)(
                                cleaned_prompt)

                        if not response:
                            response = components[
                                'fallback'].get_fallback_response(
                                    cleaned_prompt)

                    # Cache successful responses
                    if response:
                        components['cache'].cache_response(
                            cleaned_prompt, response)

                except Exception as e:
                    st.error(f"Ocurrió un error: {str(e)}")
                    response = components['fallback'].get_fallback_response(
                        cleaned_prompt)

            # Format and display response
            formatted_response = format_response(response)
            thinking_placeholder.markdown(formatted_response)

            # Add assistant response to chat history
            st.session_state.messages.append({
                "role": "assistant",
                "content": formatted_response
            })

    # Add footer
    st.markdown("---")
    st.markdown("""
        <div style='text-align: center; position: fixed; bottom: 0; left: 0; right: 0; background-color: white; padding: 10px; z-index: 999; border-top: 1px solid #e5e5e5;'>
            <p style='margin: 0;'>Chatbot de Servicios para Chihuahua | Desarrollado con Streamlit, Google Gemini y TinyLlama</p>
        </div>
        """,
                unsafe_allow_html=True)

if __name__ == "__main__":
    main()