import React, { useState, useEffect, useRef } from 'react';
import { Send, User, Bot, AlertCircle, FileText, Clock } from 'lucide-react';
import { toast } from 'react-hot-toast';
import { useChat } from '../contexts/ChatContext';
import { chatAPI, systemAPI } from '../services/api';
import PatientAgeModal from '../components/PatientAgeModal';
import MessageList from '../components/MessageList';
import TypingIndicator from '../components/TypingIndicator';

const ChatPage = () => {
  const {
    sessionId,
    messages,
    isLoading,
    error,
    patientAge,
    createSession,
    addMessage,
    setLoading,
    setError,
    clearError,
    setConnected,
    setSystemStats,
    loadChatHistory
  } = useChat();

  const [inputMessage, setInputMessage] = useState('');
  const [showAgeModal, setShowAgeModal] = useState(false);
  const [isTyping, setIsTyping] = useState(false);
  const messagesEndRef = useRef(null);

  // Initialize session and load data
  useEffect(() => {
    const initializeChat = async () => {
      try {
        // Check system health
        const healthCheck = await systemAPI.healthCheck();
        setConnected(true);
        
        // Get system stats
        const stats = await systemAPI.getStats();
        setSystemStats(stats);
        
        // Create or load session
        if (!sessionId) {
          await createSession();
        } else {
          // Load existing chat history
          await loadChatHistory(sessionId);
        }
        
        // Show age modal if not set
        if (patientAge === null) {
          setShowAgeModal(true);
        }
        
      } catch (error) {
        console.error('Failed to initialize chat:', error);
        setConnected(false);
        toast.error('Failed to connect to the chatbot service');
      }
    };

    initializeChat();
  }, []);

  // Auto-scroll to bottom when new messages arrive
  useEffect(() => {
    scrollToBottom();
  }, [messages, isTyping]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const handleSendMessage = async () => {
    if (!inputMessage.trim() || isLoading || !sessionId) return;

    const userMessage = inputMessage.trim();
    setInputMessage('');
    clearError();

    // Add user message to chat
    const userMessageObj = {
      id: Date.now().toString(),
      type: 'user',
      content: userMessage,
      timestamp: new Date().toISOString()
    };
    addMessage(userMessageObj);

    try {
      setIsTyping(true);
      
      // Send message to API
      const response = await chatAPI.sendMessage(userMessage, sessionId, patientAge);
      
      // Add bot response to chat
      const botMessageObj = {
        id: (Date.now() + 1).toString(),
        type: 'bot',
        content: response.message,
        sources: response.sources || [],
        isFallback: response.is_fallback || false,
        timestamp: new Date().toISOString()
      };
      addMessage(botMessageObj);

      // Show notification for fallback responses
      if (response.is_fallback && response.sources.length === 0) {
        toast('No relevant documents found. Providing general guidance.', {
          icon: '💡',
          duration: 3000
        });
      }

    } catch (error) {
      console.error('Error sending message:', error);
      setError(error.message);
      toast.error('Failed to send message. Please try again.');
      
      // Add error message to chat
      const errorMessageObj = {
        id: (Date.now() + 1).toString(),
        type: 'bot',
        content: 'I apologize, but I encountered an error processing your message. Please try again or contact support if the problem persists.',
        sources: [],
        isError: true,
        timestamp: new Date().toISOString()
      };
      addMessage(errorMessageObj);
    } finally {
      setIsTyping(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  const handleAgeSubmit = (age) => {
    setShowAgeModal(false);
    if (age) {
      toast.success(`Patient age set to ${age} years`);
    }
  };

  return (
    <div className="flex flex-col h-screen bg-gray-50">
      {/* Chat Header */}
      <div className="bg-white border-b border-gray-200 px-6 py-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-3">
            <div className="flex items-center justify-center w-10 h-10 bg-primary-500 rounded-full">
              <Bot className="w-6 h-6 text-white" />
            </div>
            <div>
              <h2 className="text-lg font-semibold text-gray-900">
                Healthcare Assistant
              </h2>
              <p className="text-sm text-gray-500">
                {patientAge ? `Patient age: ${patientAge} years` : 'No age specified'}
              </p>
            </div>
          </div>
          
          <button
            onClick={() => setShowAgeModal(true)}
            className="btn-secondary text-sm"
          >
            {patientAge ? 'Update Age' : 'Set Age'}
          </button>
        </div>
      </div>

      {/* Error Banner */}
      {error && (
        <div className="bg-red-50 border-b border-red-200 px-6 py-3">
          <div className="flex items-center space-x-2">
            <AlertCircle className="w-5 h-5 text-red-500" />
            <span className="text-red-700 text-sm">{error}</span>
            <button
              onClick={clearError}
              className="ml-auto text-red-500 hover:text-red-700"
            >
              ×
            </button>
          </div>
        </div>
      )}

      {/* Messages Area */}
      <div className="flex-1 overflow-hidden">
        <div className="h-full overflow-y-auto custom-scrollbar px-6 py-4">
          {messages.length === 0 && !isLoading ? (
            <div className="flex flex-col items-center justify-center h-full text-center">
              <div className="bg-white rounded-lg p-8 shadow-sm border border-gray-200 max-w-md">
                <Bot className="w-12 h-12 text-primary-500 mx-auto mb-4" />
                <h3 className="text-lg font-semibold text-gray-900 mb-2">
                  Welcome to Healthcare AI Assistant
                </h3>
                <p className="text-gray-600 mb-4">
                  I'm here to help answer your health-related questions using medical documents and AI guidance.
                </p>
                <div className="text-sm text-gray-500 space-y-1">
                  <p>• Ask about symptoms, conditions, or treatments</p>
                  <p>• Get information from uploaded medical documents</p>
                  <p>• Receive AI-powered health guidance</p>
                </div>
              </div>
            </div>
          ) : (
            <MessageList messages={messages} />
          )}
          
          {isTyping && <TypingIndicator />}
          <div ref={messagesEndRef} />
        </div>
      </div>

      {/* Input Area */}
      <div className="bg-white border-t border-gray-200 px-6 py-4">
        <div className="flex items-end space-x-3">
          <div className="flex-1">
            <textarea
              value={inputMessage}
              onChange={(e) => setInputMessage(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder="Ask a health-related question..."
              className="input-field resize-none"
              rows="2"
              disabled={isLoading || !sessionId}
            />
          </div>
          <button
            onClick={handleSendMessage}
            disabled={!inputMessage.trim() || isLoading || !sessionId}
            className="btn-primary flex items-center space-x-2 px-6 py-3"
          >
            {isLoading ? (
              <div className="spinner" />
            ) : (
              <Send className="w-4 h-4" />
            )}
            <span>Send</span>
          </button>
        </div>
        
        <div className="mt-2 text-xs text-gray-500 text-center">
          This chatbot provides general information only. Always consult healthcare professionals for medical advice.
        </div>
      </div>

      {/* Patient Age Modal */}
      {showAgeModal && (
        <PatientAgeModal
          currentAge={patientAge}
          onSubmit={handleAgeSubmit}
          onClose={() => setShowAgeModal(false)}
        />
      )}
    </div>
  );
};

export default ChatPage;