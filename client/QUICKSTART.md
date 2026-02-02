# Quick Start Guide

## 🚀 Fast Setup (5 minutes)

### On Pop!_OS (Server PC)

```bash
# 1. Install dependencies
uv pip install -r requirements-server.txt

# 2. Get your IP address
hostname -I
# Note the first IP (e.g., 192.168.1.100)

# 3. Allow firewall (if enabled)
sudo ufw allow 9999/tcp

# 4. Run server
python3 gesture_server.py
```

### On Windows (Client PC)

```bash
# 1. Install dependencies
uv pip install -r requirements-client.txt

# 2. Run client (replace with your Pop!_OS IP)
python gesture_client.py 192.168.1.100
```

## ✅ It's Working When You See:

**Pop!_OS Terminal:**
```
[STARTED] Gesture Server running on 0.0.0.0:9999
[CONNECTED] Client connected from 192.168.1.50
[STATS] Processed: 100 frames | FPS: 28.45 | Gestures: 2
```

**Windows:**
- Camera window opens
- Gestures detected in real-time
- FPS and latency shown on screen

## 🎯 Test Gestures

Try these in front of the camera:

1. ✊ **Fist** - Close all fingers
2. 🖐️ **Open Palm** - Spread all fingers
3. ✌️ **Peace** - Index + middle fingers up
4. 👍 **Thumbs Up** - Thumb up
5. 👉 **Point** - Index finger up
6. 🤏 **Pinch** - Touch thumb + index

## 🔧 If Something Goes Wrong

### Client can't connect?
```bash
# On Pop!_OS, check IP:
ip addr show

# Test connectivity from Windows:
ping YOUR_POP_OS_IP
```

### Camera not working?
```bash
# Try different camera ID:
python gesture_client.py 192.168.1.100 1
```

### Too laggy?
Edit `gesture_client.py`, change line 23-24:
```python
self.frame_width = 480   # Reduce from 640
self.frame_height = 360  # Reduce from 480
```

## 📊 Performance Tips

**For lowest latency:**
- Use wired Ethernet if possible
- Close other network-heavy apps
- Reduce resolution in client code

**Expected performance:**
- WiFi 5GHz: 20-50ms latency, 25-35 FPS
- Ethernet: 5-15ms latency, 30+ FPS

## 🛑 Stop the System

- **Client (Windows)**: Press 'q' in the camera window
- **Server (Pop!_OS)**: Press Ctrl+C in terminal

---

**Need more help?** Check README.md for detailed documentation.