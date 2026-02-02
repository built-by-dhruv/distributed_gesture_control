#!/usr/bin/env python3
"""
Gesture Recognition Client (Windows)
Captures camera frames, sends to server, receives gesture results
Optimized for low latency
"""

import socket
import cv2
import numpy as np
import json
import time
import struct
import sys
from datetime import datetime

class GestureClient:
    """Client for capturing camera and communicating with gesture server"""
    
    def __init__(self, server_ip, server_port=9999, camera_id=0):
        self.server_ip = server_ip
        self.server_port = server_port
        self.camera_id = camera_id
        self.socket = None
        self.camera = None
        self.running = False
        
        # Performance settings
        self.frame_width = 640
        self.frame_height = 480
        self.jpeg_quality = 70  # 0-100, lower = faster but less accurate
        self.skip_frames = 0  # Skip every N frames (0 = no skip)
        
        # Stats
        self.stats = {
            'frames_sent': 0,
            'start_time': time.time(),
            'latencies': [],
            'fps': 0
        }
        
    def connect(self):
        """Connect to gesture server"""
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            
            # Increase buffer sizes
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 1048576)
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_SNDBUF, 1048576)
            
            # Disable Nagle's algorithm for lower latency
            self.socket.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
            
            print(f"[CONNECTING] Connecting to server at {self.server_ip}:{self.server_port}...")
            self.socket.connect((self.server_ip, self.server_port))
            print(f"[CONNECTED] Successfully connected to server!")
            return True
            
        except Exception as e:
            print(f"[ERROR] Failed to connect: {e}")
            return False
    
    def init_camera(self):
        """Initialize camera"""
        try:
            self.camera = cv2.VideoCapture(self.camera_id)
            
            if not self.camera.isOpened():
                print(f"[ERROR] Could not open camera {self.camera_id}")
                return False
            
            # Set camera properties for better performance
            self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, self.frame_width)
            self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, self.frame_height)
            self.camera.set(cv2.CAP_PROP_FPS, 30)
            
            # Disable autofocus for faster capture (if supported)
            self.camera.set(cv2.CAP_PROP_AUTOFOCUS, 0)
            
            print(f"[CAMERA] Camera initialized: {self.frame_width}x{self.frame_height}")
            return True
            
        except Exception as e:
            print(f"[ERROR] Failed to initialize camera: {e}")
            return False
    
    def send_frame(self, frame):
        """Send frame to server"""
        try:
            # Encode frame as JPEG
            encode_param = [int(cv2.IMWRITE_JPEG_QUALITY), self.jpeg_quality]
            _, buffer = cv2.imencode('.jpg', frame, encode_param)
            data = buffer.tobytes()
            
            # Send frame size
            size = struct.pack('!I', len(data))
            self.socket.sendall(size)
            
            # Send frame data
            self.socket.sendall(data)
            
            return True
            
        except Exception as e:
            print(f"[ERROR] Failed to send frame: {e}")
            return False
    
    def receive_results(self):
        """Receive gesture results from server"""
        try:
            # Receive result size
            size_data = b''
            while len(size_data) < 4:
                packet = self.socket.recv(4 - len(size_data))
                if not packet:
                    return None
                size_data += packet
            
            result_size = struct.unpack('!I', size_data)[0]
            
            # Receive result data
            result_data = b''
            while len(result_data) < result_size:
                packet = self.socket.recv(min(result_size - len(result_data), 4096))
                if not packet:
                    return None
                result_data += packet
            
            # Decode JSON
            gestures = json.loads(result_data.decode('utf-8'))
            return gestures
            
        except Exception as e:
            print(f"[ERROR] Failed to receive results: {e}")
            return None
    
    def draw_gestures(self, frame, gestures):
        """Draw gesture information on frame"""
        height, width = frame.shape[:2]
        
        for gesture_data in gestures:
            hand = gesture_data['hand']
            gesture = gesture_data['gesture']
            pos = gesture_data['position']
            
            # Draw hand position
            x = int(pos['x'] * width)
            y = int(pos['y'] * height)
            
            # Color based on hand
            color = (0, 255, 0) if hand == "Right" else (255, 0, 0)
            
            # Draw circle at hand center
            cv2.circle(frame, (x, y), 10, color, -1)
            
            # Draw landmarks
            if 'landmarks' in gesture_data:
                for landmark in gesture_data['landmarks']:
                    lx = int(landmark[0] * width)
                    ly = int(landmark[1] * height)
                    cv2.circle(frame, (lx, ly), 3, color, -1)
            
            # Draw text
            text = f"{hand}: {gesture}"
            cv2.putText(frame, text, (x - 50, y - 20),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
        
        return frame
    
    def draw_stats(self, frame, latency_ms):
        """Draw performance stats on frame"""
        height = frame.shape[0]
        
        # FPS
        fps_text = f"FPS: {self.stats['fps']:.1f}"
        cv2.putText(frame, fps_text, (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
        
        # Latency
        latency_text = f"Latency: {latency_ms:.1f}ms"
        cv2.putText(frame, latency_text, (10, 60),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
        
        # Frames sent
        frames_text = f"Frames: {self.stats['frames_sent']}"
        cv2.putText(frame, frames_text, (10, 90),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
        
        # Instructions
        cv2.putText(frame, "Press 'q' to quit", (10, height - 20),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        return frame
    
    def run(self):
        """Main client loop"""
        if not self.connect():
            return
        
        if not self.init_camera():
            return
        
        self.running = True
        frame_count = 0
        
        print("\n[RUNNING] Client is running. Press 'q' to quit.")
        print("="*60)
        
        try:
            while self.running:
                # Capture frame
                ret, frame = self.camera.read()
                if not ret:
                    print("[ERROR] Failed to capture frame")
                    break
                
                # Skip frames if configured
                frame_count += 1
                if self.skip_frames > 0 and frame_count % (self.skip_frames + 1) != 0:
                    continue
                
                # Start timing
                start_time = time.time()
                
                # Send frame
                if not self.send_frame(frame):
                    break
                
                # Receive results
                gestures = self.receive_results()
                if gestures is None:
                    break
                
                # Calculate latency
                latency_ms = (time.time() - start_time) * 1000
                self.stats['latencies'].append(latency_ms)
                
                # Update stats
                self.stats['frames_sent'] += 1
                elapsed = time.time() - self.stats['start_time']
                self.stats['fps'] = self.stats['frames_sent'] / elapsed
                
                # Draw gestures and stats
                display_frame = frame.copy()
                display_frame = self.draw_gestures(display_frame, gestures)
                display_frame = self.draw_stats(display_frame, latency_ms)
                
                # Display
                cv2.imshow('Gesture Recognition Client', display_frame)
                
                # Print gesture info
                if gestures:
                    for g in gestures:
                        print(f"[GESTURE] {g['hand']} hand: {g['gesture']}")
                
                # Check for quit
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    print("\n[QUIT] User requested quit")
                    break
                
        except KeyboardInterrupt:
            print("\n[INTERRUPT] Keyboard interrupt received")
            
        finally:
            self.cleanup()
    
    def cleanup(self):
        """Clean up resources"""
        print("\n[CLEANUP] Cleaning up resources...")
        
        self.running = False
        
        if self.camera:
            self.camera.release()
        
        if self.socket:
            self.socket.close()
        
        cv2.destroyAllWindows()
        
        # Print final stats
        if self.stats['latencies']:
            avg_latency = sum(self.stats['latencies']) / len(self.stats['latencies'])
            min_latency = min(self.stats['latencies'])
            max_latency = max(self.stats['latencies'])
            
            print("\n" + "="*60)
            print("FINAL STATISTICS")
            print("="*60)
            print(f"Total Frames: {self.stats['frames_sent']}")
            print(f"Average FPS: {self.stats['fps']:.2f}")
            print(f"Average Latency: {avg_latency:.2f}ms")
            print(f"Min Latency: {min_latency:.2f}ms")
            print(f"Max Latency: {max_latency:.2f}ms")
            print("="*60)


if __name__ == "__main__":
    print("="*60)
    print("GESTURE RECOGNITION CLIENT (Windows)")
    print("="*60)
    
    # Get server IP from user
    if len(sys.argv) > 1:
        server_ip = sys.argv[1]
    else:
        server_ip = input("Enter Pop!_OS server IP address: ").strip()
    
    # Optional: camera ID
    camera_id = 0
    if len(sys.argv) > 2:
        camera_id = int(sys.argv[2])
    
    print(f"Server IP: {server_ip}")
    print(f"Camera ID: {camera_id}")
    print("="*60)
    
    client = GestureClient(server_ip=server_ip, camera_id=camera_id)
    client.run()