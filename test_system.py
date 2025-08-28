#!/usr/bin/env python3
"""
Simple system test to verify the healthcare chatbot is working correctly.
This script tests the basic functionality without requiring external dependencies.
"""

import asyncio
import sys
import os
from pathlib import Path

# Add the backend directory to the Python path
backend_dir = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_dir))

async def test_basic_imports():
    """Test that all core modules can be imported"""
    print("Testing basic imports...")
    
    try:
        import os
        # Set test environment variables for imports
        os.environ['GEMINI_API_KEY'] = 'test_key'
        os.environ['SECRET_KEY'] = 'test_secret_key_for_testing_purposes_only'
        
        from app.core.config import Settings
        from app.core.security import SecurityHeaders, sanitize_filename
        from app.utils.validators import InputValidator, SecurityValidator
        from app.models.schemas import ChatRequest, ChatResponse
        print("✓ All core modules imported successfully")
        return True
    except ImportError as e:
        print(f"✗ Import error: {e}")
        return False

async def test_validators():
    """Test input validation functions"""
    print("\nTesting input validators...")
    
    try:
        from app.utils.validators import InputValidator, SecurityValidator
        
        # Test message validation
        valid_message = InputValidator.validate_message_content("Hello, I have a headache")
        assert valid_message["valid"], "Valid message should pass validation"
        
        invalid_message = InputValidator.validate_message_content("")
        assert not invalid_message["valid"], "Empty message should fail validation"
        
        # Test age validation
        valid_age = InputValidator.validate_patient_age(25)
        assert valid_age["valid"], "Valid age should pass validation"
        
        invalid_age = InputValidator.validate_patient_age(-5)
        assert not invalid_age["valid"], "Negative age should fail validation"
        
        # Test security validation
        safe_content = SecurityValidator.validate_content_security("What are the symptoms of flu?")
        assert safe_content["safe"], "Safe content should pass security check"
        
        unsafe_content = SecurityValidator.validate_content_security("<script>alert('xss')</script>")
        assert not unsafe_content["safe"], "XSS content should fail security check"
        
        print("✓ All validators working correctly")
        return True
    except Exception as e:
        print(f"✗ Validator test failed: {e}")
        return False

async def test_security_functions():
    """Test security functions"""
    print("\nTesting security functions...")
    
    try:
        import os
        # Set test environment variables
        os.environ['GEMINI_API_KEY'] = 'test_key'
        os.environ['SECRET_KEY'] = 'test_secret_key_for_testing_purposes_only'
        
        from app.core.security import sanitize_filename, SecurityHeaders
        
        # Test filename sanitization
        safe_name = sanitize_filename("../../../etc/passwd")
        assert not safe_name.startswith("../"), "Path traversal should be prevented"
        
        safe_name2 = sanitize_filename("test<>file.pdf")
        assert "<" not in safe_name2 and ">" not in safe_name2, "Dangerous characters should be removed"
        
        # Test security headers
        headers = SecurityHeaders.get_security_headers()
        assert "X-Content-Type-Options" in headers, "Security headers should include X-Content-Type-Options"
        assert headers["X-Content-Type-Options"] == "nosniff", "X-Content-Type-Options should be nosniff"
        
        print("✓ Security functions working correctly")
        return True
    except Exception as e:
        print(f"✗ Security test failed: {e}")
        return False

async def test_schemas():
    """Test Pydantic schemas"""
    print("\nTesting Pydantic schemas...")
    
    try:
        from app.models.schemas import ChatRequest, ChatResponse
        
        # Test ChatRequest
        chat_req = ChatRequest(
            message="What are the symptoms of diabetes?",
            session_id="test-session-123",
            patient_age=35
        )
        assert chat_req.message == "What are the symptoms of diabetes?"
        assert chat_req.session_id == "test-session-123"
        assert chat_req.patient_age == 35
        
        # Test ChatResponse
        chat_resp = ChatResponse(
            message="Diabetes symptoms include increased thirst, frequent urination...",
            sources=["medical_guide.pdf"],
            is_fallback=False
        )
        assert "thirst" in chat_resp.message
        assert len(chat_resp.sources) == 1
        assert not chat_resp.is_fallback
        
        print("✓ Schemas working correctly")
        return True
    except Exception as e:
        print(f"✗ Schema test failed: {e}")
        return False

async def test_configuration():
    """Test configuration loading"""
    print("\nTesting configuration...")
    
    try:
        import os
        # Set test environment variables
        os.environ['GEMINI_API_KEY'] = 'test_key'
        os.environ['SECRET_KEY'] = 'test_secret_key_for_testing_purposes_only'
        
        from app.core.config import Settings
        
        # Test that settings can be loaded
        settings = Settings()
        
        # Check that required attributes exist
        assert hasattr(settings, 'gemini_api_key'), "Settings should have gemini_api_key"
        assert hasattr(settings, 'secret_key'), "Settings should have secret_key"
        assert hasattr(settings, 'max_file_size'), "Settings should have max_file_size"
        assert hasattr(settings, 'upload_dir'), "Settings should have upload_dir"
        
        print("✓ Configuration loading correctly")
        return True
    except Exception as e:
        print(f"✗ Configuration test failed: {e}")
        return False

async def main():
    """Run all tests"""
    print("Healthcare AI Chatbot - System Test")
    print("=" * 50)
    
    tests = [
        test_basic_imports,
        test_validators,
        test_security_functions,
        test_schemas,
        test_configuration
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        try:
            result = await test()
            if result:
                passed += 1
        except Exception as e:
            print(f"✗ Test failed with exception: {e}")
    
    print("\n" + "=" * 50)
    print(f"Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! The system is ready to use.")
        return 0
    else:
        print("❌ Some tests failed. Please check the errors above.")
        return 1

if __name__ == "__main__":
    exit_code = asyncio.run(main())