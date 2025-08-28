import React, { useState, useEffect } from 'react';
import { X, User } from 'lucide-react';
import { useChat } from '../contexts/ChatContext';

const PatientAgeModal = ({ currentAge, onSubmit, onClose }) => {
  const [age, setAge] = useState(currentAge || '');
  const [error, setError] = useState('');
  const { setPatientAge } = useChat();

  useEffect(() => {
    setAge(currentAge || '');
  }, [currentAge]);

  const handleSubmit = (e) => {
    e.preventDefault();
    setError('');

    if (age === '') {
      // Allow empty age (optional)
      setPatientAge(null);
      onSubmit(null);
      return;
    }

    const ageNum = parseInt(age);
    
    if (isNaN(ageNum) || ageNum < 0 || ageNum > 150) {
      setError('Please enter a valid age between 0 and 150');
      return;
    }

    setPatientAge(ageNum);
    onSubmit(ageNum);
  };

  const handleSkip = () => {
    setPatientAge(null);
    onSubmit(null);
  };

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
      <div className="bg-white rounded-lg shadow-xl max-w-md w-full">
        {/* Header */}
        <div className="flex items-center justify-between p-6 border-b border-gray-200">
          <div className="flex items-center space-x-3">
            <div className="flex items-center justify-center w-10 h-10 bg-primary-100 rounded-lg">
              <User className="w-5 h-5 text-primary-600" />
            </div>
            <div>
              <h3 className="text-lg font-semibold text-gray-900">
                Patient Age
              </h3>
              <p className="text-sm text-gray-500">
                Optional - helps provide age-appropriate guidance
              </p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="text-gray-400 hover:text-gray-600 transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Content */}
        <form onSubmit={handleSubmit} className="p-6">
          <div className="mb-4">
            <label htmlFor="age" className="block text-sm font-medium text-gray-700 mb-2">
              Age (years)
            </label>
            <input
              type="number"
              id="age"
              value={age}
              onChange={(e) => setAge(e.target.value)}
              placeholder="Enter age (optional)"
              min="0"
              max="150"
              className="input-field"
            />
            {error && (
              <p className="mt-2 text-sm text-red-600">{error}</p>
            )}
          </div>

          <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 mb-6">
            <h4 className="text-sm font-medium text-blue-900 mb-2">
              Why provide age?
            </h4>
            <ul className="text-sm text-blue-800 space-y-1">
              <li>• Helps provide age-appropriate medical guidance</li>
              <li>• Enables more relevant health recommendations</li>
              <li>• Assists in understanding age-related health concerns</li>
              <li>• This information is stored locally and not shared</li>
            </ul>
          </div>

          {/* Actions */}
          <div className="flex space-x-3">
            <button
              type="button"
              onClick={handleSkip}
              className="flex-1 btn-secondary"
            >
              Skip for now
            </button>
            <button
              type="submit"
              className="flex-1 btn-primary"
            >
              {currentAge ? 'Update' : 'Set'} Age
            </button>
          </div>
        </form>

        {/* Privacy Notice */}
        <div className="px-6 pb-6">
          <div className="bg-gray-50 rounded-lg p-3">
            <p className="text-xs text-gray-600">
              <strong>Privacy:</strong> Your age is stored locally in your browser and is not transmitted to external servers except when making chat requests to provide personalized responses.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default PatientAgeModal;