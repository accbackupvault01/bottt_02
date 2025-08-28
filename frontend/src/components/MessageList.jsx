import React from 'react';
import { User, Bot, FileText, AlertTriangle, Clock } from 'lucide-react';

const MessageList = ({ messages }) => {
  const formatTimestamp = (timestamp) => {
    const date = new Date(timestamp);
    return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  };

  const MessageBubble = ({ message }) => {
    const isUser = message.type === 'user';
    
    return (
      <div className={`flex ${isUser ? 'justify-end' : 'justify-start'} mb-4`}>
        <div className={`flex items-start space-x-3 max-w-4xl ${isUser ? 'flex-row-reverse space-x-reverse' : ''}`}>
          {/* Avatar */}
          <div className={`flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center ${
            isUser ? 'bg-primary-500' : 'bg-gray-200'
          }`}>
            {isUser ? (
              <User className="w-4 h-4 text-white" />
            ) : (
              <Bot className="w-4 h-4 text-gray-600" />
            )}
          </div>

          {/* Message Content */}
          <div className={`flex flex-col ${isUser ? 'items-end' : 'items-start'}`}>
            <div className={`chat-message ${isUser ? 'user-message' : 'bot-message'} ${
              message.isError ? 'border-red-200 bg-red-50' : ''
            }`}>
              {/* User messages show the original message */}
              {isUser ? (
                <p className="text-white">{message.content}</p>
              ) : (
                <div>
                  {/* Bot response */}
                  <div className="prose prose-sm max-w-none">
                    <p className="text-gray-800 whitespace-pre-wrap leading-relaxed">
                      {message.content}
                    </p>
                  </div>

                  {/* Sources */}
                  {message.sources && message.sources.length > 0 && (
                    <div className="mt-3 pt-3 border-t border-gray-200">
                      <div className="flex items-center space-x-2 mb-2">
                        <FileText className="w-4 h-4 text-gray-500" />
                        <span className="text-sm font-medium text-gray-700">Sources:</span>
                      </div>
                      <ul className="space-y-1">
                        {message.sources.map((source, index) => (
                          <li key={index} className="text-sm text-gray-600 flex items-center space-x-2">
                            <span className="w-1 h-1 bg-gray-400 rounded-full"></span>
                            <span>{source}</span>
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}

                  {/* Fallback indicator */}
                  {message.isFallback && (
                    <div className="mt-3 pt-3 border-t border-yellow-200 bg-yellow-50 -mx-4 -mb-4 px-4 pb-4 rounded-b-lg">
                      <div className="flex items-center space-x-2">
                        <AlertTriangle className="w-4 h-4 text-yellow-600" />
                        <span className="text-sm text-yellow-800">
                          General guidance - no specific documents found
                        </span>
                      </div>
                    </div>
                  )}

                  {/* Error indicator */}
                  {message.isError && (
                    <div className="mt-3 pt-3 border-t border-red-200">
                      <div className="flex items-center space-x-2">
                        <AlertTriangle className="w-4 h-4 text-red-600" />
                        <span className="text-sm text-red-800">
                          Error processing request
                        </span>
                      </div>
                    </div>
                  )}
                </div>
              )}
            </div>

            {/* Timestamp */}
            <div className={`flex items-center space-x-1 mt-1 text-xs text-gray-500 ${
              isUser ? 'flex-row-reverse space-x-reverse' : ''
            }`}>
              <Clock className="w-3 h-3" />
              <span>{formatTimestamp(message.timestamp)}</span>
            </div>
          </div>
        </div>
      </div>
    );
  };

  return (
    <div className="space-y-1">
      {messages.map((message) => (
        <MessageBubble key={message.id} message={message} />
      ))}
    </div>
  );
};

export default MessageList;