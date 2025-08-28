# Healthcare AI Chatbot

An AI-powered healthcare chatbot built with FastAPI backend and React frontend, featuring PDF document knowledge base integration and Gemini AI for intelligent responses.

## 🏥 Features

### Core Functionality
- **AI-Powered Chat**: Intelligent responses using Google's Gemini AI
- **Document Knowledge Base**: Upload and search through medical PDF documents
- **Vector Search**: Semantic search through document content using embeddings
- **Session Management**: Persistent chat sessions with message history
- **Patient Age Context**: Age-aware responses for personalized guidance
- **Fallback Responses**: AI-generated responses when no relevant documents are found

### Security & Privacy
- **Environment Variables**: Secure API key and configuration management
- **Input Validation**: Comprehensive validation and sanitization
- **CORS Protection**: Configurable cross-origin resource sharing
- **Rate Limiting Ready**: Infrastructure for API rate limiting
- **Secure File Handling**: Safe PDF upload and processing

### User Experience
- **Responsive Design**: Mobile-friendly interface with Tailwind CSS
- **Real-time Chat**: Smooth chat experience with typing indicators
- **Source Attribution**: Clear display of information sources
- **Admin Dashboard**: Document management and system monitoring
- **Error Handling**: Graceful error handling with user-friendly messages

## 🏗️ Architecture

```
├── backend/                 # FastAPI Backend
│   ├── app/
│   │   ├── api/v1/         # API endpoints
│   │   ├── core/           # Configuration and security
│   │   ├── models/         # Pydantic schemas
│   │   ├── services/       # Business logic
│   │   └── utils/          # Utilities and validators
│   └── requirements.txt
│
├── frontend/               # React Frontend
│   ├── src/
│   │   ├── components/     # React components
│   │   ├── contexts/       # React contexts
│   │   ├── pages/          # Page components
│   │   ├── services/       # API services
│   │   └── utils/          # Utilities
│   └── package.json
│
└── README.md
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Node.js 16+
- Redis (optional, falls back to in-memory storage)
- Google Gemini API key

### Backend Setup

1. **Navigate to backend directory**
   ```bash
   cd backend
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

4. **Required environment variables**
   ```env
   GEMINI_API_KEY=your_gemini_api_key_here
   SECRET_KEY=your_secret_key_here
   REDIS_URL=redis://localhost:6379  # Optional
   ```

5. **Start the backend server**
   ```bash
   uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
   ```

### Frontend Setup

1. **Navigate to frontend directory**
   ```bash
   cd frontend
   ```

2. **Install dependencies**
   ```bash
   npm install
   ```

3. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env if needed (default points to localhost:8000)
   ```

4. **Start the development server**
   ```bash
   npm run dev
   ```

### Access the Application

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

## 📖 Usage Guide

### For End Users

1. **Start a Chat Session**
   - Visit the main chat interface
   - Optionally set patient age for personalized responses
   - Begin asking health-related questions

2. **Interact with the Chatbot**
   - Type questions about health, symptoms, or medical conditions
   - Receive AI-powered responses with source attribution
   - View chat history and previous conversations

### For Administrators

1. **Access Admin Dashboard**
   - Navigate to `/admin`
   - Monitor system health and statistics

2. **Manage Documents**
   - Upload PDF medical documents
   - View uploaded documents and their processing status
   - Delete documents from the knowledge base
   - Search through document content

3. **System Monitoring**
   - Check API connectivity status
   - View document and chunk statistics
   - Validate system components

## 🔧 Configuration

### Backend Configuration

Key settings in `backend/app/core/config.py`:

```python
# API Configuration
gemini_api_key: str          # Google Gemini API key
secret_key: str              # JWT secret key
redis_url: str               # Redis connection URL

# File Upload
max_file_size: int = 10485760  # 10MB limit
upload_dir: str = "./uploads"  # Upload directory

# Vector Database
chroma_persist_directory: str = "./chroma_db"

# CORS
allowed_origins: List[str] = ["http://localhost:3000"]
```

### Frontend Configuration

Environment variables in `frontend/.env`:

```env
VITE_API_BASE_URL=http://localhost:8000/api/v1
VITE_ENVIRONMENT=development
```

## 🔒 Security Features

### Input Validation
- Message content validation and sanitization
- File type and size validation
- SQL injection and XSS protection
- Patient age validation

### API Security
- CORS configuration
- Security headers
- Request rate limiting infrastructure
- Secure file handling

### Data Privacy
- Local session storage
- Environment variable protection
- Secure API key management
- No sensitive data in logs

## 🧪 API Endpoints

### Chat Endpoints
- `POST /api/v1/chat` - Send chat message
- `GET /api/v1/chat/{session_id}/history` - Get chat history

### Session Management
- `POST /api/v1/sessions` - Create new session
- `GET /api/v1/sessions/{session_id}` - Get session info
- `DELETE /api/v1/sessions/{session_id}` - Delete session

### Document Management
- `POST /api/v1/upload-pdf` - Upload PDF document
- `GET /api/v1/documents` - List documents
- `DELETE /api/v1/documents/{file_id}` - Delete document
- `POST /api/v1/search` - Search documents

### System Monitoring
- `GET /health` - Health check
- `GET /api/v1/system/stats` - System statistics
- `POST /api/v1/system/validate` - Validate system components

## 🛠️ Development

### Backend Development

1. **Install development dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run with auto-reload**
   ```bash
   uvicorn app.main:app --reload
   ```

3. **Access API documentation**
   - Swagger UI: http://localhost:8000/docs
   - ReDoc: http://localhost:8000/redoc

### Frontend Development

1. **Install dependencies**
   ```bash
   npm install
   ```

2. **Start development server**
   ```bash
   npm run dev
   ```

3. **Build for production**
   ```bash
   npm run build
   ```

### Code Structure

#### Backend Services
- **PDFService**: PDF text extraction and processing
- **VectorService**: Document embedding and search
- **GeminiService**: AI response generation
- **SessionService**: Session and message management
- **ChatService**: Main chat orchestration

#### Frontend Components
- **ChatPage**: Main chat interface
- **AdminPage**: Document management dashboard
- **MessageList**: Chat message display
- **PatientAgeModal**: Age input modal
- **Layout**: Application layout wrapper

## 🚨 Important Disclaimers

### Medical Disclaimer
This chatbot provides general health information only and should not replace professional medical advice, diagnosis, or treatment. Always consult with qualified healthcare providers for medical concerns.

### AI Limitations
- Responses are generated by AI and may not always be accurate
- The system relies on uploaded documents for knowledge
- Fallback responses provide general guidance only
- Always verify medical information with healthcare professionals

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:
1. Check the API documentation at `/docs`
2. Review the admin dashboard for system status
3. Check logs for error details
4. Ensure all environment variables are properly configured

## 🔄 Version History

### v1.0.0
- Initial release
- FastAPI backend with Gemini AI integration
- React frontend with responsive design
- PDF document processing and vector search
- Session management and chat history
- Admin dashboard for document management
- Comprehensive security measures