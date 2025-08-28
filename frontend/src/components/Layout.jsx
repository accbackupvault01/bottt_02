import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import { Heart, Settings, MessageCircle } from 'lucide-react';
import { useChat } from '../contexts/ChatContext';

const Layout = ({ children }) => {
  const location = useLocation();
  const { isConnected, systemStats } = useChat();

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-sm border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            {/* Logo and Title */}
            <div className="flex items-center space-x-3">
              <div className="flex items-center justify-center w-10 h-10 bg-healthcare-500 rounded-lg">
                <Heart className="w-6 h-6 text-white" />
              </div>
              <div>
                <h1 className="text-xl font-bold text-gray-900">
                  Healthcare AI Chatbot
                </h1>
                <p className="text-sm text-gray-500">
                  AI-powered medical information assistant
                </p>
              </div>
            </div>

            {/* Navigation */}
            <nav className="flex items-center space-x-4">
              <Link
                to="/"
                className={`flex items-center space-x-2 px-3 py-2 rounded-lg text-sm font-medium transition-colors ${
                  location.pathname === '/'
                    ? 'bg-primary-100 text-primary-700'
                    : 'text-gray-600 hover:text-gray-900 hover:bg-gray-100'
                }`}
              >
                <MessageCircle className="w-4 h-4" />
                <span>Chat</span>
              </Link>
              
              <Link
                to="/admin"
                className={`flex items-center space-x-2 px-3 py-2 rounded-lg text-sm font-medium transition-colors ${
                  location.pathname === '/admin'
                    ? 'bg-primary-100 text-primary-700'
                    : 'text-gray-600 hover:text-gray-900 hover:bg-gray-100'
                }`}
              >
                <Settings className="w-4 h-4" />
                <span>Admin</span>
              </Link>

              {/* Connection Status */}
              <div className="flex items-center space-x-2">
                <div
                  className={`w-2 h-2 rounded-full ${
                    isConnected ? 'bg-green-500' : 'bg-red-500'
                  }`}
                />
                <span className="text-xs text-gray-500">
                  {isConnected ? 'Connected' : 'Disconnected'}
                </span>
              </div>
            </nav>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="flex-1">
        {children}
      </main>

      {/* Footer */}
      <footer className="bg-white border-t border-gray-200 py-4">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex flex-col sm:flex-row justify-between items-center space-y-2 sm:space-y-0">
            <div className="text-sm text-gray-500">
              © 2024 Healthcare AI Chatbot. All rights reserved.
            </div>
            
            {systemStats && (
              <div className="flex items-center space-x-4 text-xs text-gray-400">
                <span>Documents: {systemStats.total_documents}</span>
                <span>Chunks: {systemStats.total_chunks}</span>
                <span className={`px-2 py-1 rounded-full ${
                  systemStats.status === 'healthy' 
                    ? 'bg-green-100 text-green-800' 
                    : 'bg-red-100 text-red-800'
                }`}>
                  {systemStats.status}
                </span>
              </div>
            )}
          </div>
        </div>
      </footer>

      {/* Disclaimer Banner */}
      <div className="bg-yellow-50 border-t border-yellow-200 py-2">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <p className="text-xs text-yellow-800 text-center">
            <strong>Medical Disclaimer:</strong> This chatbot provides general information only and should not replace professional medical advice. 
            Always consult with a healthcare provider for medical concerns.
          </p>
        </div>
      </div>
    </div>
  );
};

export default Layout;