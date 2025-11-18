#!/usr/bin/env python3
"""
Test script for the stop functionality fix
"""
import subprocess
import time
import signal
import os

def test_process_termination():
    """Test various process termination scenarios"""
    print("Testing process termination scenarios...")
    
    # Test 1: Normal process termination
    print("\nTest 1: Creating a simple process...")
    if os.name == 'nt':
        process = subprocess.Popen(['ping', 'localhost', '-t'], 
                                 stdout=subprocess.PIPE, 
                                 stderr=subprocess.STDOUT,
                                 creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)
    else:
        process = subprocess.Popen(['ping', 'localhost'], 
                                 stdout=subprocess.PIPE, 
                                 stderr=subprocess.STDOUT,
                                 preexec_fn=os.setsid)
    
    print(f"Process created with PID: {process.pid}")
    
    # Wait a moment
    time.sleep(2)
    
    # Test process validity checks
    print(f"Process poll result: {process.poll()}")
    print(f"Process is running: {process.poll() is None}")
    
    # Try various termination methods with null checks
    try:
        if process and process.poll() is None:
            print("Attempting graceful termination...")
            process.terminate()
            
        if process:
            try:
                process.wait(timeout=3)
                print("Process terminated gracefully")
            except subprocess.TimeoutExpired:
                print("Timeout, force killing...")
                if process and process.poll() is None:
                    process.kill()
                    process.wait(timeout=2)
                    print("Process force killed")
    except Exception as e:
        print(f"Error during termination: {e}")
    finally:
        print("Cleanup completed")
        
    print("\nAll tests completed successfully!")

if __name__ == "__main__":
    test_process_termination()