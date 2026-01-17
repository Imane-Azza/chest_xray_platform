#!/usr/bin/env python3
"""
MediScan AI - Test Suite
Run this script to verify all components are working correctly.
"""

import sys
import os
from pathlib import Path

def test_imports():
    """Test that all required modules can be imported."""
    try:
        from utils.preprocessing import preprocess_xray
        from utils.inference import load_model, predict_xray
        from utils.gemini import configure_gemini, doctor_explanation
        from utils.report import generate_pdf
        print("✅ All imports successful")
        return True
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False

def test_model_loading():
    """Test that the AI model can be loaded."""
    try:
        from utils.inference import load_model
        model_path = "model/chest_xray_pneumonia_model.h5"
        if os.path.exists(model_path):
            model = load_model(model_path)
            print("✅ Model loaded successfully")
            return True
        else:
            print(f"⚠️  Model file not found at {model_path}")
            return False
    except Exception as e:
        print(f"❌ Model loading error: {e}")
        return False

def test_gemini_config():
    """Test Gemini AI configuration."""
    try:
        from utils.gemini import configure_gemini
        configure_gemini()
        print("✅ Gemini AI configured successfully")
        return True
    except Exception as e:
        print(f"❌ Gemini configuration error: {e}")
        return False

def test_pdf_generation():
    """Test PDF report generation."""
    try:
        from utils.report import generate_pdf
        pdf_path = generate_pdf(
            result="NORMAL",
            confidence=0.95,
            explanation="Test clinical explanation for normal chest X-ray.",
            patient_name="John Doe",
            patient_id="TEST123"
        )
        if os.path.exists(pdf_path):
            print(f"✅ PDF generated successfully: {pdf_path}")
            return True
        else:
            print("❌ PDF file not created")
            return False
    except Exception as e:
        print(f"❌ PDF generation error: {e}")
        return False

def main():
    """Run all tests."""
    print("🩺 MediScan AI - System Test Suite")
    print("=" * 40)

    tests = [
        ("Module Imports", test_imports),
        ("Model Loading", test_model_loading),
        ("Gemini Configuration", test_gemini_config),
        ("PDF Generation", test_pdf_generation),
    ]

    passed = 0
    total = len(tests)

    for test_name, test_func in tests:
        print(f"\n🔍 Testing {test_name}...")
        if test_func():
            passed += 1

    print("\n" + "=" * 40)
    print(f"📊 Test Results: {passed}/{total} tests passed")

    if passed == total:
        print("🎉 All tests passed! System is ready.")
        return 0
    else:
        print("⚠️  Some tests failed. Please check the errors above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())