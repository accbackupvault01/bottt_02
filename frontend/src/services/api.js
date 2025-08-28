import axios from 'axios';

// Create axios instance with base configuration
const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor for logging and auth
api.interceptors.request.use(
  (config) => {
    console.log(`API Request: ${config.method?.toUpperCase()} ${config.url}`);
    return config;
  },
  (error) => {
    console.error('API Request Error:', error);
    return Promise.reject(error);
  }
);

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => {
    return response;
  },
  (error) => {
    console.error('API Response Error:', error);
    
    if (error.response) {
      // Server responded with error status
      const { status, data } = error.response;
      
      switch (status) {
        case 404:
          throw new Error(data.detail || 'Resource not found');
        case 400:
          throw new Error(data.detail || 'Bad request');
        case 500:
          throw new Error(data.detail || 'Internal server error');
        default:
          throw new Error(data.detail || `HTTP ${status} error`);
      }
    } else if (error.request) {
      // Network error
      throw new Error('Network error - please check your connection');
    } else {
      // Other error
      throw new Error(error.message || 'An unexpected error occurred');
    }
  }
);

// Session API
export const sessionAPI = {
  createSession: async (userId = null) => {
    const response = await api.post('/sessions', { user_id: userId });
    return response.data;
  },
  
  getSession: async (sessionId) => {
    const response = await api.get(`/sessions/${sessionId}`);
    return response.data;
  },
  
  getSessionMessages: async (sessionId, limit = 20) => {
    const response = await api.get(`/sessions/${sessionId}/messages`, {
      params: { limit }
    });
    return response.data;
  },
  
  deleteSession: async (sessionId) => {
    const response = await api.delete(`/sessions/${sessionId}`);
    return response.data;
  }
};

// Chat API
export const chatAPI = {
  sendMessage: async (message, sessionId, patientAge = null) => {
    const response = await api.post('/chat', {
      message,
      session_id: sessionId,
      patient_age: patientAge
    });
    return response.data;
  },
  
  getChatHistory: async (sessionId, limit = 20) => {
    const response = await api.get(`/chat/${sessionId}/history`, {
      params: { limit }
    });
    return response.data;
  }
};

// Upload API
export const uploadAPI = {
  uploadPDF: async (file, onProgress = null) => {
    const formData = new FormData();
    formData.append('file', file);
    
    const response = await api.post('/upload-pdf', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
      onUploadProgress: (progressEvent) => {
        if (onProgress) {
          const percentCompleted = Math.round(
            (progressEvent.loaded * 100) / progressEvent.total
          );
          onProgress(percentCompleted);
        }
      }
    });
    return response.data;
  },
  
  listDocuments: async () => {
    const response = await api.get('/documents');
    return response.data;
  },
  
  deleteDocument: async (fileId) => {
    const response = await api.delete(`/documents/${fileId}`);
    return response.data;
  },
  
  searchDocuments: async (query, limit = 5) => {
    const response = await api.post('/search', null, {
      params: { query, limit }
    });
    return response.data;
  }
};

// System API
export const systemAPI = {
  getStats: async () => {
    const response = await api.get('/system/stats');
    return response.data;
  },
  
  validateSystem: async () => {
    const response = await api.post('/system/validate');
    return response.data;
  },
  
  healthCheck: async () => {
    const response = await axios.get(
      (import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000') + '/health'
    );
    return response.data;
  }
};

export default api;