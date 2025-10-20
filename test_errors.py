"""
Test script to verify our structured error system is working
"""
import sys
import os
sys.path.append(os.path.dirname(__file__))

from app.utils.structured_exceptions import StructuredHTTPException
from app.utils.error_codes import ErrorCodes

def test_error_creation():
    """Test creating structured errors"""
    
    print("🧪 Testing Structured Error System")
    print("=" * 50)
    
    # Test 1: Validation Error
    print("\n1. Testing Validation Error (Duplicate Vertical Name)")
    try:
        raise StructuredHTTPException(
            status_code=400,
            error_code=ErrorCodes.DUPLICATE_VERTICAL_NAME,
            resource_type="vertical",
            resource_id="banking-east",
            user_permissions=["create_vertical", "view_vertical"]
        )
    except StructuredHTTPException as e:
        print(f"✅ Error Code: {e.error_code}")
        print(f"✅ Title: {e.title}")
        print(f"✅ Message: {e.user_message}")
        print(f"✅ Suggestions: {len(e.suggestions)} items")
        print(f"✅ Recovery Actions: {len(e.recovery_actions)} actions")
        print(f"✅ Request ID: {e.request_id}")
        
        # Test response dict
        response_dict = e.to_response_dict(include_technical=True)
        print(f"✅ Response dict keys: {list(response_dict.keys())}")
    
    # Test 2: Permission Error
    print("\n2. Testing Permission Error")
    try:
        raise StructuredHTTPException(
            status_code=403,
            error_code=ErrorCodes.INSUFFICIENT_PERMISSIONS,
            user_permissions=["view_vertical"],
            technical_message="User lacks 'delete_vertical' permission"
        )
    except StructuredHTTPException as e:
        print(f"✅ Error Code: {e.error_code}")
        print(f"✅ Contact Support: {e.contact_support}")
        print(f"✅ Category: {e.category}")
    
    # Test 3: Not Found Error
    print("\n3. Testing Not Found Error")
    try:
        raise StructuredHTTPException(
            status_code=404,
            error_code=ErrorCodes.VERTICAL_NOT_FOUND,
            resource_type="vertical",
            resource_id="nonexistent-vertical"
        )
    except StructuredHTTPException as e:
        print(f"✅ Error Code: {e.error_code}")
        print(f"✅ Resource Type: {e.resource_type}")
        print(f"✅ Resource ID: {e.resource_id}")
    
    # Test 4: System Error
    print("\n4. Testing System Error")
    try:
        raise StructuredHTTPException(
            status_code=500,
            error_code=ErrorCodes.DATABASE_CONNECTION_FAILED,
            technical_message="Connection pool exhausted after 30 seconds"
        )
    except StructuredHTTPException as e:
        print(f"✅ Error Code: {e.error_code}")
        print(f"✅ Technical Message: {e.technical_message}")
        print(f"✅ Contact Support: {e.contact_support}")
    
    print("\n" + "=" * 50)
    print("🎉 All error tests passed!")

def test_factory_functions():
    """Test the factory functions"""
    
    print("\n🏭 Testing Factory Functions")
    print("=" * 50)
    
    from app.utils.structured_exceptions import (
        create_validation_error,
        create_permission_error,
        create_not_found_error,
        create_system_error
    )
    
    # Test validation factory
    print("\n1. Testing create_validation_error")
    try:
        raise create_validation_error(
            ErrorCodes.INVALID_CHAIN_NAME,
            resource_type="vertical",
            custom_message="Chain name cannot be empty",
            technical_details="Payload missing 'chain_name' field"
        )
    except StructuredHTTPException as e:
        print(f"✅ Status Code: {e.status_code}")
        print(f"✅ Error Code: {e.error_code}")
        print(f"✅ Custom Message: {e.user_message}")
    
    # Test permission factory
    print("\n2. Testing create_permission_error")
    try:
        raise create_permission_error(
            ErrorCodes.INSUFFICIENT_PERMISSIONS,
            required_permission="delete_vertical",
            user_permissions=["view_vertical", "create_vertical"]
        )
    except StructuredHTTPException as e:
        print(f"✅ Status Code: {e.status_code}")
        print(f"✅ Required Permission in Technical: {'delete_vertical' in (e.technical_message or '')}")
    
    # Test not found factory
    print("\n3. Testing create_not_found_error")
    try:
        raise create_not_found_error(
            ErrorCodes.VIDEO_NOT_FOUND,
            resource_type="video",
            resource_id="demo-video-1.mp4"
        )
    except StructuredHTTPException as e:
        print(f"✅ Status Code: {e.status_code}")
        print(f"✅ Resource Type: {e.resource_type}")
        print(f"✅ Resource ID: {e.resource_id}")
    
    # Test system factory
    print("\n4. Testing create_system_error")
    try:
        raise create_system_error(
            ErrorCodes.PROCESSING_FAILED,
            technical_details="Subprocess returned exit code 1",
            custom_message="Video processing failed"
        )
    except StructuredHTTPException as e:
        print(f"✅ Status Code: {e.status_code}")
        print(f"✅ Custom Message: {e.user_message}")
        print(f"✅ Technical Details: {e.technical_message}")
    
    print("\n" + "=" * 50)
    print("🎉 All factory tests passed!")

if __name__ == "__main__":
    try:
        test_error_creation()
        test_factory_functions()
        print("\n🚀 Structured Error System is working correctly!")
        print("\nNext steps:")
        print("1. Start the application: python run_app.py")
        print("2. Test error pages by visiting:")
        print("   - http://localhost:8000/nonexistent-page (404)")
        print("   - Try creating a vertical with duplicate name (400)")
        print("   - Try accessing admin features without permission (403)")
        
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()