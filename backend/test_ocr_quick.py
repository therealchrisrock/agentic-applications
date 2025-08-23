#!/usr/bin/env python3
"""Quick OCR test runner."""

import sys
import asyncio
from unittest.mock import Mock, AsyncMock, patch

# Add src to path
sys.path.insert(0, 'src')

async def test_ocr_service_validation():
    """Quick test of OCR service validation."""
    from src.domains.profile.infrastructure.services.ocr_service import OCRService
    from src.shared.infrastructure.ai_service import AIService
    
    # Create mock AI service
    mock_ai_service = Mock(spec=AIService)
    ocr_service = OCRService(mock_ai_service)
    
    # Test successful validation
    try:
        ocr_service.validate_pdf_file("application/pdf", 1024)
        print("✅ PDF validation test passed")
    except Exception as e:
        print(f"❌ PDF validation test failed: {e}")
        return False
    
    # Test invalid content type
    try:
        ocr_service.validate_pdf_file("application/doc", 1024)
        print("❌ Invalid content type test failed - should have raised ValueError")
        return False
    except ValueError as e:
        if "Only PDF files are supported" in str(e):
            print("✅ Invalid content type test passed")
        else:
            print(f"❌ Invalid content type test failed with wrong message: {e}")
            return False
    
    # Test file too large
    try:
        ocr_service.validate_pdf_file("application/pdf", 15 * 1024 * 1024)
        print("❌ File too large test failed - should have raised ValueError")
        return False
    except ValueError as e:
        if "File size too large" in str(e):
            print("✅ File too large test passed")
        else:
            print(f"❌ File too large test failed with wrong message: {e}")
            return False
    
    return True

async def test_ocr_command_handler():
    """Quick test of OCR command handler."""
    from src.domains.profile.application.handlers.ocr_command_handler import OCRCommandHandler
    from src.domains.profile.application.commands.process_resume_command import ProcessResumeCommand
    from src.domains.profile.infrastructure.services.ocr_service import (
        OCRService, ResumeData, PersonalInfo
    )
    from src.shared.application.base_handler import CommandResult
    
    # Create mock service
    mock_ocr_service = Mock(spec=OCRService)
    mock_ocr_service.validate_pdf_file = Mock()
    
    # Create sample resume data  
    personal_info = PersonalInfo(full_name="John Doe")
    resume_data = ResumeData(
        personal_info=personal_info,
        work_experience=[],
        education=[],
        skills=[],
        certifications=[]
    )
    mock_ocr_service.process_pdf_resume = AsyncMock(return_value=resume_data)
    
    # Create handler
    handler = OCRCommandHandler(mock_ocr_service)
    
    # Create command
    command = ProcessResumeCommand(
        user_id="user123",
        pdf_content=b"pdf content",
        filename="test.pdf",
        content_type="application/pdf",
        file_size=100
    )
    
    # Test handling
    try:
        result = await handler.handle(command)
        if isinstance(result, CommandResult) and result.success:
            print("✅ OCR command handler test passed")
            
            # Test extracted data
            extracted_data = handler.get_extracted_data()
            if extracted_data and "personal_info" in extracted_data:
                print("✅ Extract data retrieval test passed")
                return True
            else:
                print("❌ Extract data retrieval test failed")
                return False
        else:
            print(f"❌ OCR command handler test failed: {result}")
            return False
    except Exception as e:
        print(f"❌ OCR command handler test failed with exception: {e}")
        return False

async def test_process_resume_command():
    """Quick test of ProcessResumeCommand."""
    from src.domains.profile.application.commands.process_resume_command import ProcessResumeCommand
    from src.shared.application.base_command import BaseCommand
    
    try:
        # Create command
        command = ProcessResumeCommand(
            user_id="user123",
            pdf_content=b"test content",
            filename="test.pdf",
            content_type="application/pdf",
            file_size=100
        )
        
        # Test properties
        assert command.user_id == "user123"
        assert command.pdf_content == b"test content"
        assert command.filename == "test.pdf"
        assert command.content_type == "application/pdf"
        assert command.file_size == 100
        assert isinstance(command, BaseCommand)
        
        # Test that it can be serialized/deserialized
        command_dict = command.model_dump()
        assert "user_id" in command_dict
        assert command_dict["user_id"] == "user123"
        
        print("✅ ProcessResumeCommand test passed")
        return True
    except Exception as e:
        print(f"❌ ProcessResumeCommand test failed: {e}")
        return False

async def main():
    """Run all tests."""
    print("Running OCR tests...\n")
    
    tests = [
        ("OCR Service Validation", test_ocr_service_validation()),
        ("OCR Command Handler", test_ocr_command_handler()),
        ("Process Resume Command", test_process_resume_command()),
    ]
    
    results = []
    for test_name, test_coro in tests:
        print(f"Running {test_name}...")
        try:
            result = await test_coro
            results.append(result)
            print()
        except Exception as e:
            print(f"❌ {test_name} failed with exception: {e}\n")
            results.append(False)
    
    # Summary
    passed = sum(results)
    total = len(results)
    print(f"Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed!")
        return 0
    else:
        print("❌ Some tests failed")
        return 1

if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)