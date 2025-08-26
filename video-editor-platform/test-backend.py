#!/usr/bin/env python3
"""
Test script for the Video Editor Platform backend
"""

import sys
import os

# Add the backend app to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

def test_imports():
    """Test if all backend modules can be imported"""
    print("🧪 Testing backend imports...")
    
    try:
        from app.core.logger import api_logger, service_logger, video_logger
        print("✅ Logger imports successful")
        
        from app.models.component import Component, FootageItem
        print("✅ Model imports successful")
        
        from app.api.components import router as components_router
        from app.api.process import router as process_router
        print("✅ API imports successful")
        
        # Test basic functionality
        api_logger.info("Test logging works!")
        service_logger.info("Service logging works!")
        video_logger.info("Video logging works!")
        
        print("✅ All imports successful!")
        return True
        
    except ImportError as e:
        print(f"❌ Import failed: {e}")
        return False

def test_file_structure():
    """Test if all required files and directories exist"""
    print("\n📁 Testing file structure...")
    
    required_files = [
        'backend/app/main.py',
        'backend/app/core/logger.py',
        'backend/app/models/component.py',
        'backend/app/services/video_processor.py',
        'backend/app/api/components.py',
        'backend/app/api/process.py',
        'backend/app/storage/components/comp_001.json',
        'backend/app/storage/components/comp_002.json',
    ]
    
    required_dirs = [
        'backend/app/storage/input/videos',
        'backend/app/storage/input/logos',
        'backend/app/storage/output',
        'backend/app/storage/components',
    ]
    
    all_good = True
    
    for file_path in required_files:
        if os.path.exists(file_path):
            print(f"✅ {file_path}")
        else:
            print(f"❌ Missing: {file_path}")
            all_good = False
    
    for dir_path in required_dirs:
        if os.path.exists(dir_path):
            print(f"✅ {dir_path}/")
        else:
            print(f"❌ Missing directory: {dir_path}")
            all_good = False
    
    return all_good

def test_components():
    """Test component loading"""
    print("\n📦 Testing component loading...")
    
    try:
        import json
        
        # Test comp_001
        with open('backend/app/storage/components/comp_001.json', 'r') as f:
            comp_data = json.load(f)
        
        from app.models.component import Component
        component = Component(**comp_data)
        
        print(f"✅ Loaded component: {component.name}")
        print(f"   Static footage: {len(component.footage.get('static', []))}")
        print(f"   Dynamic slots: {len(component.footage.get('dynamic', []))}")
        
        return True
        
    except Exception as e:
        print(f"❌ Component loading failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🚀 Video Editor Platform Backend Test")
    print("=" * 40)
    
    tests = [
        test_file_structure,
        test_imports,
        test_components,
    ]
    
    all_passed = True
    
    for test in tests:
        if not test():
            all_passed = False
        print()
    
    if all_passed:
        print("🎉 All tests passed! Backend is ready.")
        print("\nNext steps:")
        print("1. Install MoviePy: pip install moviepy")
        print("2. Start backend: ./start-backend.sh")
        print("3. Start frontend: ./start-frontend.sh")
    else:
        print("❌ Some tests failed. Please fix the issues above.")
        sys.exit(1)

if __name__ == "__main__":
    main()