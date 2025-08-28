import React, { createContext, useContext, useReducer, useEffect } from 'react';
import { v4 as uuidv4 } from 'uuid';
import { sessionAPI } from '../services/api';

// Initial state
const initialState = {
  sessionId: null,
  messages: [],
  isLoading: false,
  error: null,
  patientAge: null,
  isConnected: false,
  systemStats: null
};

// Action types
const ActionTypes = {
  SET_SESSION_ID: 'SET_SESSION_ID',
  ADD_MESSAGE: 'ADD_MESSAGE',
  SET_MESSAGES: 'SET_MESSAGES',
  SET_LOADING: 'SET_LOADING',
  SET_ERROR: 'SET_ERROR',
  SET_PATIENT_AGE: 'SET_PATIENT_AGE',
  SET_CONNECTED: 'SET_CONNECTED',
  SET_SYSTEM_STATS: 'SET_SYSTEM_STATS',
  CLEAR_CHAT: 'CLEAR_CHAT'
};

// Reducer
function chatReducer(state, action) {
  switch (action.type) {
    case ActionTypes.SET_SESSION_ID:
      return { ...state, sessionId: action.payload };
    
    case ActionTypes.ADD_MESSAGE:
      return { 
        ...state, 
        messages: [action.payload, ...state.messages] 
      };
    
    case ActionTypes.SET_MESSAGES:
      return { ...state, messages: action.payload };
    
    case ActionTypes.SET_LOADING:
      return { ...state, isLoading: action.payload };
    
    case ActionTypes.SET_ERROR:
      return { ...state, error: action.payload };
    
    case ActionTypes.SET_PATIENT_AGE:
      return { ...state, patientAge: action.payload };
    
    case ActionTypes.SET_CONNECTED:
      return { ...state, isConnected: action.payload };
    
    case ActionTypes.SET_SYSTEM_STATS:
      return { ...state, systemStats: action.payload };
    
    case ActionTypes.CLEAR_CHAT:
      return { 
        ...initialState, 
        isConnected: state.isConnected,
        systemStats: state.systemStats 
      };
    
    default:
      return state;
  }
}

// Create context
const ChatContext = createContext();

// Custom hook to use chat context
export const useChat = () => {
  const context = useContext(ChatContext);
  if (!context) {
    throw new Error('useChat must be used within a ChatProvider');
  }
  return context;
};

// Provider component
export const ChatProvider = ({ children }) => {
  const [state, dispatch] = useReducer(chatReducer, initialState);

  // Load session from localStorage on mount
  useEffect(() => {
    const savedSessionId = localStorage.getItem('chatSessionId');
    const savedPatientAge = localStorage.getItem('patientAge');
    
    if (savedSessionId) {
      dispatch({ type: ActionTypes.SET_SESSION_ID, payload: savedSessionId });
    }
    
    if (savedPatientAge) {
      dispatch({ type: ActionTypes.SET_PATIENT_AGE, payload: parseInt(savedPatientAge) });
    }
  }, []);

  // Save session to localStorage when it changes
  useEffect(() => {
    if (state.sessionId) {
      localStorage.setItem('chatSessionId', state.sessionId);
    }
  }, [state.sessionId]);

  // Save patient age to localStorage when it changes
  useEffect(() => {
    if (state.patientAge !== null) {
      localStorage.setItem('patientAge', state.patientAge.toString());
    }
  }, [state.patientAge]);

  // Actions
  const actions = {
    createSession: async () => {
      try {
        dispatch({ type: ActionTypes.SET_LOADING, payload: true });
        dispatch({ type: ActionTypes.SET_ERROR, payload: null });
        
        const response = await sessionAPI.createSession();
        dispatch({ type: ActionTypes.SET_SESSION_ID, payload: response.session_id });
        
        return response.session_id;
      } catch (error) {
        dispatch({ type: ActionTypes.SET_ERROR, payload: error.message });
        throw error;
      } finally {
        dispatch({ type: ActionTypes.SET_LOADING, payload: false });
      }
    },

    loadChatHistory: async (sessionId) => {
      try {
        dispatch({ type: ActionTypes.SET_LOADING, payload: true });
        
        const response = await sessionAPI.getSessionMessages(sessionId);
        const formattedMessages = response.messages.map(msg => ({
          id: msg.id || uuidv4(),
          type: 'bot',
          content: msg.bot_response,
          userMessage: msg.user_message,
          sources: msg.sources || [],
          timestamp: msg.timestamp,
          isFallback: msg.is_fallback || false
        }));
        
        dispatch({ type: ActionTypes.SET_MESSAGES, payload: formattedMessages });
      } catch (error) {
        dispatch({ type: ActionTypes.SET_ERROR, payload: error.message });
      } finally {
        dispatch({ type: ActionTypes.SET_LOADING, payload: false });
      }
    },

    addMessage: (message) => {
      dispatch({ type: ActionTypes.ADD_MESSAGE, payload: message });
    },

    setPatientAge: (age) => {
      dispatch({ type: ActionTypes.SET_PATIENT_AGE, payload: age });
    },

    setLoading: (loading) => {
      dispatch({ type: ActionTypes.SET_LOADING, payload: loading });
    },

    setError: (error) => {
      dispatch({ type: ActionTypes.SET_ERROR, payload: error });
    },

    setConnected: (connected) => {
      dispatch({ type: ActionTypes.SET_CONNECTED, payload: connected });
    },

    setSystemStats: (stats) => {
      dispatch({ type: ActionTypes.SET_SYSTEM_STATS, payload: stats });
    },

    clearChat: () => {
      localStorage.removeItem('chatSessionId');
      localStorage.removeItem('patientAge');
      dispatch({ type: ActionTypes.CLEAR_CHAT });
    },

    clearError: () => {
      dispatch({ type: ActionTypes.SET_ERROR, payload: null });
    }
  };

  const value = {
    ...state,
    ...actions
  };

  return (
    <ChatContext.Provider value={value}>
      {children}
    </ChatContext.Provider>
  );
};