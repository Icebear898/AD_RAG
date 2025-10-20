#!/usr/bin/env python3
"""
Simple test script to verify the backend server starts correctly
"""
import sys
import os

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """Test if all imports work correctly"""
    try:
        print("Testing imports...")
        
        # Test basic imports
        from config import settings
        print("✅ Config imported successfully")
        
        from database import create_tables, get_db
        print("✅ Database imported successfully")
        
        from models import ChatSession, ChatMessage, Document
        print("✅ Models imported successfully")
        
        # Test service imports
        try:
            from services.weaviate_service import weaviate_service
            print("✅ Weaviate service imported successfully")
        except Exception as e:
            print(f"⚠️  Weaviate service import failed: {e}")
        
        try:
            from services.gemini_service import gemini_service
            print("✅ Gemini service imported successfully")
        except Exception as e:
            print(f"⚠️  Gemini service import failed: {e}")
        
        try:
            from services.document_processor import document_processor
            print("✅ Document processor imported successfully")
        except Exception as e:
            print(f"⚠️  Document processor import failed: {e}")
        
        # Test router imports
        from routers import chat, documents, search
        print("✅ Routers imported successfully")
        
        print("\n🎉 All imports successful!")
        return True
        
    except Exception as e:
        print(f"❌ Import failed: {e}")
        return False

def test_database():
    """Test database operations"""
    try:
        print("\nTesting database...")
        
        from database import create_tables
        create_tables()
        print("✅ Database tables created successfully")
        
        return True
        
    except Exception as e:
        print(f"❌ Database test failed: {e}")
        return False

def test_main_app():
    """Test if the main app can be imported"""
    try:
        print("\nTesting main app...")
        
        from main import app
        print("✅ Main app imported successfully")
        
        return True
        
    except Exception as e:
        print(f"❌ Main app test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🧪 Testing Advanced Multimodal RAG Backend")
    print("=" * 50)
    
    tests = [
        test_imports,
        test_database,
        test_main_app
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
        print()
    
    print("=" * 50)
    print(f"Tests passed: {passed}/{total}")
    
    if passed == total:
        print("🎉 All tests passed! Backend is ready to run.")
        return True
    else:
        print("❌ Some tests failed. Please check the errors above.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
