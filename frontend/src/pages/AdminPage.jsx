import React, { useState, useEffect } from 'react';
import { Upload, FileText, Trash2, Search, AlertCircle, CheckCircle, RefreshCw } from 'lucide-react';
import { toast } from 'react-hot-toast';
import { uploadAPI, systemAPI } from '../services/api';
import { useChat } from '../contexts/ChatContext';

const AdminPage = () => {
  const [documents, setDocuments] = useState([]);
  const [systemStats, setSystemStats] = useState(null);
  const [isUploading, setIsUploading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState(0);
  const [searchQuery, setSearchQuery] = useState('');
  const [searchResults, setSearchResults] = useState([]);
  const [isSearching, setIsSearching] = useState(false);
  const [systemValidation, setSystemValidation] = useState(null);
  const [isValidating, setIsValidating] = useState(false);

  const { setSystemStats: updateGlobalStats } = useChat();

  useEffect(() => {
    loadDocuments();
    loadSystemStats();
    validateSystem();
  }, []);

  const loadDocuments = async () => {
    try {
      const response = await uploadAPI.listDocuments();
      setDocuments(response.documents || []);
    } catch (error) {
      console.error('Error loading documents:', error);
      toast.error('Failed to load documents');
    }
  };

  const loadSystemStats = async () => {
    try {
      const stats = await systemAPI.getStats();
      setSystemStats(stats);
      updateGlobalStats(stats);
    } catch (error) {
      console.error('Error loading system stats:', error);
    }
  };

  const validateSystem = async () => {
    try {
      setIsValidating(true);
      const validation = await systemAPI.validateSystem();
      setSystemValidation(validation);
    } catch (error) {
      console.error('Error validating system:', error);
      toast.error('Failed to validate system');
    } finally {
      setIsValidating(false);
    }
  };

  const handleFileUpload = async (event) => {
    const file = event.target.files[0];
    if (!file) return;

    if (!file.name.toLowerCase().endsWith('.pdf')) {
      toast.error('Please select a PDF file');
      return;
    }

    if (file.size > 10 * 1024 * 1024) { // 10MB limit
      toast.error('File size must be less than 10MB');
      return;
    }

    try {
      setIsUploading(true);
      setUploadProgress(0);

      const response = await uploadAPI.uploadPDF(file, (progress) => {
        setUploadProgress(progress);
      });

      toast.success(`Successfully uploaded ${response.filename}`);
      await loadDocuments();
      await loadSystemStats();
      
      // Reset file input
      event.target.value = '';
      
    } catch (error) {
      console.error('Error uploading file:', error);
      toast.error(error.message || 'Failed to upload file');
    } finally {
      setIsUploading(false);
      setUploadProgress(0);
    }
  };

  const handleDeleteDocument = async (fileId, filename) => {
    if (!confirm(`Are you sure you want to delete "${filename}"?`)) {
      return;
    }

    try {
      await uploadAPI.deleteDocument(fileId);
      toast.success(`Deleted ${filename}`);
      await loadDocuments();
      await loadSystemStats();
    } catch (error) {
      console.error('Error deleting document:', error);
      toast.error('Failed to delete document');
    }
  };

  const handleSearch = async () => {
    if (!searchQuery.trim()) {
      setSearchResults([]);
      return;
    }

    try {
      setIsSearching(true);
      const response = await uploadAPI.searchDocuments(searchQuery, 10);
      setSearchResults(response.results || []);
    } catch (error) {
      console.error('Error searching documents:', error);
      toast.error('Search failed');
    } finally {
      setIsSearching(false);
    }
  };

  const StatusIndicator = ({ status, label }) => (
    <div className="flex items-center space-x-2">
      {status ? (
        <CheckCircle className="w-4 h-4 text-green-500" />
      ) : (
        <AlertCircle className="w-4 h-4 text-red-500" />
      )}
      <span className={`text-sm ${status ? 'text-green-700' : 'text-red-700'}`}>
        {label}
      </span>
    </div>
  );

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900">Admin Dashboard</h1>
        <p className="text-gray-600 mt-2">
          Manage documents, monitor system health, and configure the chatbot
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Left Column - Upload and Documents */}
        <div className="lg:col-span-2 space-y-6">
          {/* File Upload */}
          <div className="card">
            <h2 className="text-xl font-semibold text-gray-900 mb-4">
              Upload Medical Documents
            </h2>
            
            <div className="border-2 border-dashed border-gray-300 rounded-lg p-6 text-center">
              <Upload className="w-12 h-12 text-gray-400 mx-auto mb-4" />
              
              {isUploading ? (
                <div>
                  <p className="text-gray-600 mb-2">Uploading... {uploadProgress}%</p>
                  <div className="w-full bg-gray-200 rounded-full h-2">
                    <div 
                      className="bg-primary-500 h-2 rounded-full transition-all duration-300"
                      style={{ width: `${uploadProgress}%` }}
                    />
                  </div>
                </div>
              ) : (
                <div>
                  <p className="text-gray-600 mb-2">
                    Select a PDF file to upload to the knowledge base
                  </p>
                  <input
                    type="file"
                    accept=".pdf"
                    onChange={handleFileUpload}
                    className="hidden"
                    id="file-upload"
                  />
                  <label
                    htmlFor="file-upload"
                    className="btn-primary cursor-pointer inline-flex items-center space-x-2"
                  >
                    <Upload className="w-4 h-4" />
                    <span>Choose PDF File</span>
                  </label>
                  <p className="text-xs text-gray-500 mt-2">
                    Maximum file size: 10MB
                  </p>
                </div>
              )}
            </div>
          </div>

          {/* Document List */}
          <div className="card">
            <h2 className="text-xl font-semibold text-gray-900 mb-4">
              Uploaded Documents ({documents.length})
            </h2>
            
            {documents.length === 0 ? (
              <div className="text-center py-8">
                <FileText className="w-12 h-12 text-gray-400 mx-auto mb-4" />
                <p className="text-gray-600">No documents uploaded yet</p>
                <p className="text-sm text-gray-500">
                  Upload PDF files to build the knowledge base
                </p>
              </div>
            ) : (
              <div className="space-y-3">
                {documents.map((doc) => (
                  <div
                    key={doc.file_id}
                    className="flex items-center justify-between p-4 bg-gray-50 rounded-lg"
                  >
                    <div className="flex items-center space-x-3">
                      <FileText className="w-5 h-5 text-gray-500" />
                      <div>
                        <p className="font-medium text-gray-900">{doc.filename}</p>
                        <p className="text-sm text-gray-500">
                          {doc.chunk_count} chunks
                        </p>
                      </div>
                    </div>
                    <button
                      onClick={() => handleDeleteDocument(doc.file_id, doc.filename)}
                      className="text-red-500 hover:text-red-700 p-2 rounded-lg hover:bg-red-50"
                    >
                      <Trash2 className="w-4 h-4" />
                    </button>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Document Search */}
          <div className="card">
            <h2 className="text-xl font-semibold text-gray-900 mb-4">
              Search Documents
            </h2>
            
            <div className="flex space-x-3 mb-4">
              <input
                type="text"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                placeholder="Search in uploaded documents..."
                className="input-field flex-1"
                onKeyPress={(e) => e.key === 'Enter' && handleSearch()}
              />
              <button
                onClick={handleSearch}
                disabled={isSearching || !searchQuery.trim()}
                className="btn-primary flex items-center space-x-2"
              >
                {isSearching ? (
                  <div className="spinner" />
                ) : (
                  <Search className="w-4 h-4" />
                )}
                <span>Search</span>
              </button>
            </div>

            {searchResults.length > 0 && (
              <div className="space-y-3">
                <h3 className="font-medium text-gray-900">
                  Search Results ({searchResults.length})
                </h3>
                {searchResults.map((result, index) => (
                  <div key={index} className="p-4 bg-gray-50 rounded-lg">
                    <div className="flex items-center justify-between mb-2">
                      <span className="text-sm font-medium text-gray-700">
                        {result.metadata.filename}
                      </span>
                      <span className="text-xs text-gray-500">
                        Similarity: {(result.similarity * 100).toFixed(1)}%
                      </span>
                    </div>
                    <p className="text-sm text-gray-600 line-clamp-3">
                      {result.document}
                    </p>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>

        {/* Right Column - System Status */}
        <div className="space-y-6">
          {/* System Health */}
          <div className="card">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-xl font-semibold text-gray-900">
                System Health
              </h2>
              <button
                onClick={validateSystem}
                disabled={isValidating}
                className="btn-secondary flex items-center space-x-2"
              >
                <RefreshCw className={`w-4 h-4 ${isValidating ? 'animate-spin' : ''}`} />
                <span>Refresh</span>
              </button>
            </div>

            {systemValidation && (
              <div className="space-y-3">
                <StatusIndicator 
                  status={systemValidation.gemini_api} 
                  label="Gemini AI API" 
                />
                <StatusIndicator 
                  status={systemValidation.vector_database} 
                  label="Vector Database" 
                />
                <StatusIndicator 
                  status={systemValidation.session_storage} 
                  label="Session Storage" 
                />
                
                <div className="pt-3 border-t border-gray-200">
                  <div className={`px-3 py-2 rounded-lg text-sm font-medium ${
                    systemValidation.overall_status === 'healthy'
                      ? 'bg-green-100 text-green-800'
                      : 'bg-red-100 text-red-800'
                  }`}>
                    Overall Status: {systemValidation.overall_status}
                  </div>
                </div>
              </div>
            )}
          </div>

          {/* System Statistics */}
          <div className="card">
            <h2 className="text-xl font-semibold text-gray-900 mb-4">
              Statistics
            </h2>
            
            {systemStats ? (
              <div className="space-y-4">
                <div className="flex justify-between items-center">
                  <span className="text-gray-600">Total Documents</span>
                  <span className="font-semibold text-gray-900">
                    {systemStats.total_documents}
                  </span>
                </div>
                <div className="flex justify-between items-center">
                  <span className="text-gray-600">Text Chunks</span>
                  <span className="font-semibold text-gray-900">
                    {systemStats.total_chunks}
                  </span>
                </div>
                <div className="flex justify-between items-center">
                  <span className="text-gray-600">AI Status</span>
                  <span className={`px-2 py-1 rounded-full text-xs font-medium ${
                    systemStats.gemini_api_status === 'connected'
                      ? 'bg-green-100 text-green-800'
                      : 'bg-red-100 text-red-800'
                  }`}>
                    {systemStats.gemini_api_status}
                  </span>
                </div>
              </div>
            ) : (
              <div className="text-center py-4">
                <div className="spinner mx-auto mb-2" />
                <p className="text-gray-500">Loading statistics...</p>
              </div>
            )}
          </div>

          {/* Configuration Info */}
          <div className="card">
            <h2 className="text-xl font-semibold text-gray-900 mb-4">
              Configuration
            </h2>
            
            <div className="space-y-3 text-sm">
              <div>
                <span className="font-medium text-gray-700">API Endpoint:</span>
                <p className="text-gray-600 break-all">
                  {import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1'}
                </p>
              </div>
              <div>
                <span className="font-medium text-gray-700">Environment:</span>
                <p className="text-gray-600">
                  {import.meta.env.MODE || 'development'}
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default AdminPage;