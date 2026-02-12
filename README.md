# EduHealthAssistant 🎓

A bilingual AI assistant for educational and mental health services in Chihuahua, Mexico. Built with Streamlit and powered by Google Gemini.

## Features

- 🌍 **Bilingual Support**: Responds in Spanish or English based on user input
- 🏫 **Educational Services**: Information about schools and educational institutions in Chihuahua
- 🧠 **Mental Health Resources**: Access to mental health services and support
- 💬 **AI-Powered Responses**: Uses Google Gemini for intelligent, context-aware answers
- 💾 **Smart Caching**: Caches frequent queries for faster responses
- 🎨 **Modern UI**: Clean Streamlit interface with custom styling

## Tech Stack

- **Frontend**: Streamlit
- **AI Model**: Google Generative AI (Gemini Pro)
- **Language**: Python 3.11+
- **Package Manager**: UV (optional, can use pip)
- **Additional Tools**: NLTK for text processing

## Setup

1. **Install Dependencies**

   Using UV (recommended):
   ```bash
   uv pip install -r pyproject.toml
   ```

   Using pip:
   ```bash
   pip install streamlit google-generativeai nltk
   ```

2. **Configure Environment**
   - Copy `.env.example` to `.env`
   - Add your Google Gemini API key:
     ```
     GOOGLE_API_KEY=your-gemini-api-key-here
     ```
   - Get your API key from: https://makersuite.google.com/app/apikey

3. **Run the Application**
   ```bash
   streamlit run app.py
   ```

4. **Access the App**
   - Open your browser to `http://localhost:8501`

## Project Structure

```
EduHealthAssistant/
├── app.py                  # Main Streamlit application
├── src/
│   ├── model_handler.py    # Gemini AI integration
│   ├── cache_manager.py    # Response caching
│   ├── fallback_handler.py # Fallback responses
│   └── utils.py            # Utility functions
├── data/
│   └── responses.json      # Fallback response data
├── attached_assets/        # Uploaded files (not tracked)
├── .streamlit/             # Streamlit configuration
├── pyproject.toml          # Project dependencies
└── README.md               # This file
```

## How It Works

1. **User Input**: User asks a question in Spanish or English
2. **Language Detection**: System detects the language automatically
3. **Cache Check**: Looks for cached responses for frequent queries
4. **AI Processing**: If not cached, sends to Gemini for processing
5. **Response**: Returns contextual, concise answer in the same language
6. **Caching**: Stores response for future use

## Features in Detail

### Bilingual Support
The assistant automatically detects whether you're asking in Spanish or English and responds accordingly.

### Smart Caching
Frequently asked questions are cached to provide instant responses and reduce API calls.

### Focused Domain
The assistant specializes in:
- Educational institutions and services in Chihuahua
- Mental health resources and support services
- Contact information and locations

### Performance Optimizations
- Component initialization caching
- Efficient chat history rendering
- Memory management with garbage collection
- Timeout handling for long requests

## Example Queries

**Spanish:**
- "¿Dónde puedo encontrar escuelas primarias en Chihuahua?"
- "¿Qué servicios de salud mental hay disponibles?"

**English:**
- "Where can I find mental health services in Chihuahua?"
- "Tell me about higher education institutions in Chihuahua"

## Environment Variables

- `GOOGLE_API_KEY` - Your Google Gemini API key (required)

## Dependencies

- streamlit >= 1.42.0
- google-generativeai >= 0.3.0
- nltk >= 3.9.1
- torch >= 2.6.0 (optional, for advanced features)
- transformers >= 4.48.2 (optional, for advanced features)

## Development

To run in development mode:
```bash
streamlit run app.py --server.runOnSave true
```

## License

MIT

## Credits

Developed with Streamlit and Google Gemini
