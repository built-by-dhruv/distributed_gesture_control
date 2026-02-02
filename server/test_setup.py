#!/usr/bin/env python3
"""
Test script to verify all dependencies are installed correctly
Run this on both Pop!_OS and Windows before starting the system
"""

import sys

def test_import(module_name, package_name=None):
    """Test if a module can be imported"""
    try:
        __import__(module_name)
        print(f"✅ {package_name or module_name}")
        return True
    except ImportError as e:
        print(f"❌ {package_name or module_name} - {str(e)}")
        return False

def test_camera():
    """Test if camera is accessible"""
    try:
        import cv2
        cap = cv2.VideoCapture(0)
        if cap.isOpened():
            ret, frame = cap.read()
            cap.release()
            if ret:
                print(f"✅ Camera (Resolution: {frame.shape[1]}x{frame.shape[0]})")
                return True
            else:
                print("❌ Camera - Can open but cannot read frames")
                return False
        else:
            print("❌ Camera - Cannot open camera")
            return False
    except Exception as e:
        print(f"❌ Camera - {str(e)}")
        return False

def get_mediapipe_info():
    """Get MediaPipe version and info"""
    try:
        import mediapipe as mp
        print(f"   Version: {mp.__version__}")
        return True
    except:
        return False

def main():
    print("="*60)
    print("GESTURE RECOGNITION SYSTEM - DEPENDENCY CHECK")
    print("="*60)
    
    # Python version
    py_version = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
    print(f"\n🐍 Python Version: {py_version}")
    
    if sys.version_info < (3, 8):
        print("   ⚠️  Warning: Python 3.8+ recommended")
    
    # Test core dependencies
    print("\n📦 Core Dependencies:")
    print("-" * 60)
    
    results = []
    
    # OpenCV
    opencv_ok = test_import('cv2', 'opencv-python')
    if opencv_ok:
        try:
            import cv2
            print(f"   Version: {cv2.__version__}")
        except:
            pass
    results.append(opencv_ok)
    
    # NumPy
    numpy_ok = test_import('numpy', 'numpy')
    if numpy_ok:
        try:
            import numpy as np
            print(f"   Version: {np.__version__}")
        except:
            pass
    results.append(numpy_ok)
    
    # MediaPipe (server only)
    print("\n📦 Server Dependencies (MediaPipe):")
    print("-" * 60)
    mediapipe_ok = test_import('mediapipe', 'mediapipe')
    if mediapipe_ok:
        get_mediapipe_info()
    
    # Test camera
    print("\n📷 Hardware:")
    print("-" * 60)
    camera_ok = test_camera()
    
    # Network test
    print("\n🌐 Network:")
    print("-" * 60)
    try:
        import socket
        hostname = socket.gethostname()
        local_ip = socket.gethostbyname(hostname)
        print(f"✅ Hostname: {hostname}")
        print(f"✅ Local IP: {local_ip}")
    except Exception as e:
        print(f"❌ Network - {str(e)}")
    
    # Summary
    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)
    
    if all(results):
        print("✅ All core dependencies installed correctly!")
        
        if mediapipe_ok:
            print("✅ Server dependencies OK - Ready to run server")
        else:
            print("⚠️  MediaPipe not found - This is OK for client")
            print("   Install on server: uv pip install -r requirements-server.txt")
        
        if camera_ok:
            print("✅ Camera working - Ready to run client")
        else:
            print("⚠️  Camera not detected - Required for client")
        
        print("\n🚀 You're ready to start!")
        print("\nNext steps:")
        if mediapipe_ok:
            print("  On Pop!_OS: python3 gesture_server.py")
        print("  On Windows: python gesture_client.py <SERVER_IP>")
        
    else:
        print("❌ Some dependencies are missing!")
        print("\nInstall missing dependencies:")
        print("  Server (Pop!_OS): uv pip install -r requirements-server.txt")
        print("  Client (Windows): uv pip install -r requirements-client.txt")
    
    print("="*60)

if __name__ == "__main__":
    main()