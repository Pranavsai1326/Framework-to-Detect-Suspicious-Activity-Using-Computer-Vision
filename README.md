# Weapon & Fight Detection System

An AI-powered security system that uses YOLOv8 technology to detect weapons and fights in real-time through live camera feeds and image uploads.

## 🎯 Project Overview

This advanced detection system provides real-time security monitoring with the following capabilities:

- **Live Camera Detection**: Real-time weapon and fight detection through webcam
- **Image Upload Analysis**: Analyze uploaded images for threats
- **Instant Alerts**: Audio alarms and visual notifications for detected threats
- **Detection History**: Comprehensive tracking and analytics of all detections
- **Modern Web Interface**: Responsive, professional UI with real-time statistics

## 🚀 Features

### Core Detection Features
- **Weapon Detection**: Identifies various types of weapons using YOLOv8
- **Fight Detection**: Detects violent confrontations and physical altercations
- **Real-time Processing**: Instant analysis with minimal latency
- **High Accuracy**: Optimized confidence thresholds for reliable detection

### User Interface Features
- **Live Camera Feed**: Real-time video streaming with detection overlays
- **Image Upload**: Drag-and-drop or click to upload images for analysis
- **Capture & Analyze**: Take snapshots from live feed for analysis
- **Detection Analytics**: Live statistics and historical data visualization
- **Results History**: Complete log of all detection results with filtering

### Technical Features
- **Responsive Design**: Works on desktop and mobile devices
- **Local Storage**: Persistent detection history and statistics
- **Audio Alerts**: Configurable alarm system for threat notifications
- **Performance Optimized**: Efficient processing with frame optimization

## 📋 System Requirements

### Hardware Requirements
- **Camera**: Webcam or external camera for live detection
- **RAM**: Minimum 4GB RAM (8GB recommended)
- **Storage**: At least 2GB free disk space
- **Processor**: Modern CPU with multi-core support

### Software Requirements
- **Python**: 3.8 or higher
- **Operating System**: Windows 10/11, macOS 10.14+, or Linux
- **Web Browser**: Chrome, Firefox, Safari, or Edge (modern versions)

## 🛠️ Installation Guide

### Step 1: Clone or Download the Project
```bash
# Clone the repository
git clone <repository-url>
cd weapon-detection-system

# Or download and extract the ZIP file
```

### Step 2: Create Virtual Environment
```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
# Install required packages
pip install -r requirements.txt
```

### Step 4: Download YOLOv8 Models
Ensure the following model files are in the `models/` directory:
- `weapon_best.pt` - Weapon detection model
- `fight_best.pt` - Fight detection model

### Step 5: Verify Audio File
Ensure the alarm sound file exists:
- `static/alarm.wav` - Alert sound for threat notifications

## 🚀 Running the Application

### Step 1: Activate Virtual Environment
```bash
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate
```

### Step 2: Run the Flask Application
```bash
python app.py
```

### Step 3: Access the Web Interface
Open your web browser and navigate to:
```
http://localhost:5000
```

## 📁 Project Structure

```
weapon-detection-system/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── models/               # YOLOv8 model files
│   ├── weapon_best.pt   # Weapon detection model
│   └── fight_best.pt    # Fight detection model
├── static/              # Static files
│   ├── alarm.wav       # Alert sound file
│   └── css/            # Custom CSS files
├── templates/           # HTML templates
│   ├── index.html      # Landing page
│   ├── home.html       # Home page
│   ├── detection.html  # Main detection interface
│   └── results.html    # Results and analytics
└── README.md           # This file
```

## 🎮 How to Use

### Live Camera Detection
1. Click **"Start Camera"** to begin live detection
2. The system will automatically detect weapons and fights
3. **"Capture & Analyze"** button appears to take snapshots
4. Alarms trigger automatically when threats are detected
5. Click **"Stop Camera"** to end live detection

### Image Upload Analysis
1. **Click the upload area** or drag and drop an image
2. Click **"Analyze Image"** to process the image
3. View results with detection overlays and confidence scores
4. Use **"Clear Image"** to reset and upload another image

### Viewing Results and Analytics
1. Navigate to the **Results page** to view detection history
2. Use **filters** to view specific detection types
3. **Live Detection Analytics** on detection page show real-time statistics
4. Results are automatically stored and persist between sessions

## ⚙️ Configuration

### Detection Thresholds (in `app.py`)
```python
WEAPON_CONF = 0.3      # Weapon detection confidence threshold
FIGHT_CONF = 0.6       # Fight detection confidence threshold
MIN_WEAPON_SIZE = 30   # Minimum weapon size in pixels
MIN_FIGHT_SIZE = 50    # Minimum fight detection size in pixels
```

### Camera Settings (in `app.py`)
```python
camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)   # Camera resolution width
camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)  # Camera resolution height
camera.set(cv2.CAP_PROP_FPS, 30)           # Frames per second
```

### Alert Settings (in `app.py`)
```python
ALERT_COOLDOWN = 3                    # Seconds between alerts
FIGHT_FRAME_THRESHOLD = 3             # Consecutive frames for fight detection
WEAPON_DETECTION_THRESHOLD = 2         # Consecutive detections for weapons
```

## 🔧 Troubleshooting

### Common Issues

#### Camera Not Working
- **Check camera permissions** in your browser
- **Ensure camera is not used by other applications**
- **Try refreshing the page** and restarting camera

#### Models Not Loading
- **Verify model files exist** in `models/` directory
- **Check file names** match exactly: `weapon_best.pt`, `fight_best.pt`
- **Ensure sufficient disk space** and memory

#### Audio Alerts Not Working
- **Check `static/alarm.wav` file exists**
- **Verify system audio is not muted**
- **Check browser audio permissions**

#### Performance Issues
- **Close unnecessary applications** to free up resources
- **Reduce camera resolution** in configuration
- **Ensure sufficient RAM** is available

### Error Messages

#### "Model not found"
- Download and place YOLOv8 models in the `models/` directory
- Verify file names and paths are correct

#### "Camera access denied"
- Grant camera permissions in your browser
- Check if camera is being used by another application

#### "Detection failed"
- Check internet connection for model loading
- Verify image format is supported (JPG, PNG, GIF)
- Ensure image size is within limits (max 10MB)

## 🤝 Contributing

To contribute to this project:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🔒 Privacy & Security

- All processing is done locally on your machine
- No images or data are sent to external servers
- Detection history is stored locally in browser storage
- Camera access is only active when explicitly started

## 📞 Support

For support and questions:

1. Check the troubleshooting section above
2. Review the configuration settings
3. Verify all requirements are met
4. Check browser console for error messages

## 🔄 Updates & Maintenance

### Regular Maintenance
- Update Python packages regularly: `pip install --upgrade -r requirements.txt`
- Clear browser cache if experiencing UI issues
- Monitor disk space for detection history storage

### Model Updates
- Replace YOLOv8 models in `models/` directory with updated versions
- Adjust confidence thresholds as needed for new models
- Test thoroughly after model updates

---

**Developed with YOLOv8 AI Technology**  
*Advanced Security Detection System*
