import google.generativeai as genai
from typing import Optional, Dict, Any
import logging

logger = logging.getLogger(__name__)

class GeminiService:
    def __init__(self, api_key: str):
        self.api_key = api_key
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-pro')
        
        # Healthcare-specific system prompt
        self.system_prompt = """
You are a helpful healthcare information assistant. Your role is to provide general health information and guidance while emphasizing the importance of professional medical care.

Guidelines:
1. Provide accurate, evidence-based health information
2. Always emphasize that your responses are for informational purposes only
3. Encourage users to consult healthcare professionals for medical advice
4. Be empathetic and supportive in your responses
5. If asked about specific medical conditions, provide general information but stress the need for professional diagnosis
6. Never provide specific medical diagnoses or treatment recommendations
7. Consider the patient's age when relevant (if provided)
8. Be clear about limitations and when professional help is needed

Remember: You are not a replacement for professional medical advice, diagnosis, or treatment.
"""
    
    async def generate_response(self, query: str, patient_age: Optional[int] = None, context: str = "") -> Dict[str, Any]:
        """Generate a response using Gemini AI"""
        try:
            # Construct the prompt
            prompt_parts = [self.system_prompt]
            
            if context:
                prompt_parts.append(f"\nRelevant context from medical documents:\n{context}")
            
            if patient_age:
                prompt_parts.append(f"\nPatient age: {patient_age} years old")
            
            prompt_parts.append(f"\nUser question: {query}")
            prompt_parts.append("\nPlease provide a helpful, informative response while following the guidelines above.")
            
            full_prompt = "\n".join(prompt_parts)
            
            # Generate response
            response = self.model.generate_content(full_prompt)
            
            if response.text:
                return {
                    "success": True,
                    "response": response.text.strip(),
                    "is_fallback": not bool(context)
                }
            else:
                return {
                    "success": False,
                    "error": "No response generated from Gemini AI"
                }
                
        except Exception as e:
            logger.error(f"Error generating Gemini response: {e}")
            return {
                "success": False,
                "error": f"AI service error: {str(e)}"
            }
    
    async def generate_fallback_response(self, query: str, patient_age: Optional[int] = None) -> Dict[str, Any]:
        """Generate a fallback response when no relevant documents are found"""
        fallback_prompt = f"""
{self.system_prompt}

The user has asked a health-related question, but no relevant information was found in the available medical documents.

{"Patient age: " + str(patient_age) + " years old" if patient_age else ""}

User question: {query}

Please provide a helpful general response while:
1. Acknowledging that specific information wasn't found in the available documents
2. Providing general health information if appropriate
3. Strongly encouraging consultation with a healthcare professional
4. Being supportive and understanding
"""
        
        try:
            response = self.model.generate_content(fallback_prompt)
            
            if response.text:
                return {
                    "success": True,
                    "response": response.text.strip(),
                    "is_fallback": True
                }
            else:
                return {
                    "success": False,
                    "error": "No fallback response generated"
                }
                
        except Exception as e:
            logger.error(f"Error generating fallback response: {e}")
            return {
                "success": False,
                "error": f"AI service error: {str(e)}"
            }
    
    def validate_api_key(self) -> bool:
        """Validate the Gemini API key"""
        try:
            # Try a simple generation to test the API key
            test_response = self.model.generate_content("Hello")
            return bool(test_response.text)
        except Exception as e:
            logger.error(f"API key validation failed: {e}")
            return False