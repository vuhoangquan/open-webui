#!/usr/bin/env python3
"""
Test script to verify Unicode encoding fixes
"""
import os
import sys

def test_encoding():
    print("Testing Unicode encoding support...")
    
    # Set environment variables
    os.environ['PYTHONIOENCODING'] = 'utf-8'
    os.environ['PYTHONUTF8'] = '1'
    
    # Test various Unicode characters
    test_strings = [
        "Hello World! 🌍",
        "Testing Unicode: αβγδε",
        "Emoji test: 🚀 ⭐ 🎯 ✅",
        "Special chars: ñáéíóú",
        "Box drawing: ┌─┐│ │└─┘"
    ]
    
    for i, test_str in enumerate(test_strings, 1):
        try:
            print(f"Test {i}: {test_str}")
            # Try encoding/decoding
            encoded = test_str.encode('utf-8')
            decoded = encoded.decode('utf-8')
            print(f"  ✅ Encoding test passed")
        except Exception as e:
            print(f"  ❌ Encoding test failed: {e}")
    
    print("\nSystem encoding info:")
    print(f"Default encoding: {sys.getdefaultencoding()}")
    print(f"File system encoding: {sys.getfilesystemencoding()}")
    print(f"PYTHONIOENCODING: {os.environ.get('PYTHONIOENCODING', 'Not set')}")
    print(f"PYTHONUTF8: {os.environ.get('PYTHONUTF8', 'Not set')}")

if __name__ == "__main__":
    test_encoding()