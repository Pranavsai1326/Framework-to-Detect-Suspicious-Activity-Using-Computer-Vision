from flask import Flask, render_template, Response, request, jsonify
from ultralytics import YOLO
import cv2
import numpy as np
import time
import threading
import os
import base64
import sys

app = Flask(__name__)

# ================= MODELS =================
try:
    print("Loading weapon detection model...")
    weapon_model = YOLO("models/weapon_best.pt")
    print("Weapon model loaded successfully")
    
    print("Loading fight detection model...")
    fight_model = YOLO("models/fight_best.pt")
    print("Fight model loaded successfully")
    
except Exception as e:
    print(f"Error loading models: {str(e)}")
    import traceback
    traceback.print_exc()
    # Exit if models can't be loaded
    sys.exit(1)

# ================= THRESHOLDS =================
WEAPON_CONF = 0.3   # Balanced threshold for better detection
FIGHT_CONF = 0.6    # Reduced for better fight detection
MIN_WEAPON_SIZE = 30  # Reduced minimum size for better detection
MIN_FIGHT_SIZE = 50   # Reduced minimum size for better detection

# Test models after constants are defined
try:
    print("Testing models with dummy frame...")
    test_frame = np.zeros((480, 640, 3), dtype=np.uint8)
    weapon_test = weapon_model(test_frame, conf=WEAPON_CONF, verbose=False)
    fight_test = fight_model(test_frame, conf=FIGHT_CONF, verbose=False)
    print("Model tests completed successfully")
    
except Exception as e:
    print(f"Error testing models: {str(e)}")
    import traceback
    traceback.print_exc()
    # Continue anyway as the models might still work with real images

# ================= CAMERA =================
camera = cv2.VideoCapture(0)
camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)   # Match card width
camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)  # Match card aspect ratio
camera.set(cv2.CAP_PROP_FPS, 30)  # Higher FPS for smoother feed

# ================= ALERT CONTROL =================
ALERT_COOLDOWN = 3  # Reduced cooldown for immediate alerts
last_alert_time = 0
fight_frame_counter = 0
FIGHT_FRAME_THRESHOLD = 3  # Reduced threshold for faster detection
WEAPON_DETECTION_THRESHOLD = 2  # Reduced for faster weapon alerts
weapon_detection_counter = 0

# ================= ALARM CONTROL =================
alarm_active = False
alarm_stop_requested = False

# ================= UNIFIED DETECTION =================
def detect_objects(frame):
    """
    Simplified detection function for better performance
    Returns: (weapon_detections, fight_detections, all_detections_for_display)
    """
    weapon_detections = []
    fight_detections = []
    all_detections = []
    
    try:
        print(f"Running detection on frame shape: {frame.shape}")
        
        # Run both models on original frame (no resizing for better accuracy)
        print("Running weapon detection...")
        weapon_results = weapon_model(frame, conf=WEAPON_CONF, verbose=False)
        print(f"Weapon detection completed, found {len(weapon_results)} results")
        
        print("Running fight detection...")
        fight_results = fight_model(frame, conf=FIGHT_CONF, verbose=False)
        print(f"Fight detection completed, found {len(fight_results)} results")
        
        # Process weapon detections
        for r in weapon_results:
            for box in r.boxes:
                try:
                    class_id = int(box.cls[0])
                    weapon_name = weapon_model.names[class_id]
                    confidence = float(box.conf[0])
                    x1, y1, x2, y2 = map(int, box.xyxy[0])
                    
                    # Apply size filtering
                    width = x2 - x1
                    height = y2 - y1
                    if width < MIN_WEAPON_SIZE or height < MIN_WEAPON_SIZE:
                        continue
                    
                    detection = {
                        'type': 'weapon',
                        'name': weapon_name,
                        'confidence': confidence,
                        'box': (x1, y1, x2, y2),
                        'color': (0, 0, 255)  # Red for weapons
                    }
                    weapon_detections.append(detection)
                    all_detections.append(detection)
                    print(f"Weapon detected: {weapon_name} with confidence {confidence:.2f}")
                except Exception as e:
                    print(f"Error processing weapon detection: {e}")
                    continue
        
        # Process fight detections
        for r in fight_results:
            for box in r.boxes:
                try:
                    if int(box.cls[0]) == 0:  # Fight class
                        confidence = float(box.conf[0])
                        x1, y1, x2, y2 = map(int, box.xyxy[0])
                        
                        # Apply size filtering
                        width = x2 - x1
                        height = y2 - y1
                        if width < MIN_FIGHT_SIZE or height < MIN_FIGHT_SIZE:
                            continue
                        
                        detection = {
                            'type': 'fight',
                            'name': 'Fight',
                            'confidence': confidence,
                            'box': (x1, y1, x2, y2),
                            'color': (255, 0, 0)  # Blue for fights
                        }
                        fight_detections.append(detection)
                        all_detections.append(detection)
                        print(f"Fight detected with confidence {confidence:.2f}")
                except Exception as e:
                    print(f"Error processing fight detection: {e}")
                    continue
        
        print(f"Final detection counts: weapons={len(weapon_detections)}, fights={len(fight_detections)}")
        return weapon_detections, fight_detections, all_detections
        
    except Exception as e:
        print(f"Error in detect_objects: {str(e)}")
        import traceback
        traceback.print_exc()
        return [], [], []

def draw_detections(frame, all_detections):
    """Draw all detection boxes and labels on frame"""
    for detection in all_detections:
        x1, y1, x2, y2 = detection['box']
        color = detection['color']
        label = f"{detection['name']} {detection['confidence']:.2f}"
        
        # Draw bounding box
        cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
        
        # Draw label background
        label_size = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)[0]
        cv2.rectangle(frame, (x1, y1 - label_size[1] - 10), 
                     (x1 + label_size[0], y1), color, -1)
        
        # Draw label text
        cv2.putText(frame, label, (x1, y1 - 5),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    
    return frame

# ================= ALARM =================
def play_alarm():
    global alarm_active, alarm_stop_requested
    alarm_active = True
    alarm_stop_requested = False
    
    # Play alarm in a loop until stopped
    while alarm_active and not alarm_stop_requested:
        os.system(
            "powershell -c (New-Object Media.SoundPlayer 'static/alarm.wav').PlaySync();"
        )
    
    alarm_active = False

# ================= CAMERA STREAM =================
def generate_frames():
    global last_alert_time, fight_frame_counter, alarm_active, alarm_stop_requested, weapon_detection_counter

    while True:
        success, frame = camera.read()
        if not success:
            break

        # Use simplified detection
        weapon_detections, fight_detections, all_detections = detect_objects(frame)
        
        # Draw all detections
        frame = draw_detections(frame, all_detections)
        
        # Simple detection logic
        weapon_detected = len(weapon_detections) > 0
        fight_detected = len(fight_detections) > 0
        
        # Get unique weapon names for alert
        detected_weapons = set(det['name'] for det in weapon_detections)
        
        # Simple validation
        if len(fight_detections) >= 1:
            fight_frame_counter += 1
        else:
            fight_frame_counter = 0

        if fight_frame_counter >= FIGHT_FRAME_THRESHOLD:
            fight_detected = True
        
        if weapon_detected:
            weapon_detection_counter += 1
        else:
            weapon_detection_counter = 0
        
        if weapon_detection_counter < WEAPON_DETECTION_THRESHOLD:
            weapon_detected = False

        # Simple alert logic
        current_time = time.time()
        alert_text = "SAFE"

        if (weapon_detected or fight_detected) and \
           (current_time - last_alert_time > ALERT_COOLDOWN) and not alarm_active:
            threading.Thread(target=play_alarm).start()
            last_alert_time = current_time

        if weapon_detected and fight_detected:
            weapons_list = ", ".join(sorted(detected_weapons))
            alert_text = f"ALERT: {weapons_list} + FIGHT DETECTED"
        elif weapon_detected:
            weapons_list = ", ".join(sorted(detected_weapons))
            alert_text = f"ALERT: {weapons_list} DETECTED"
        elif fight_detected:
            alert_text = "ALERT: FIGHT DETECTED"

        cv2.putText(frame, alert_text, (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1,
                    (0, 0, 255) if alert_text != "SAFE" else (0, 255, 0), 3)

        _, buffer = cv2.imencode(".jpg", frame)
        yield (b"--frame\r\nContent-Type: image/jpeg\r\n\r\n" +
               buffer.tobytes() + b"\r\n")

# ================= ROUTES =================
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/home")
def home():
    return render_template("home.html")

@app.route("/detection")
def detection():
    return render_template("detection.html")

@app.route("/results")
def results():
    return render_template("results.html")

@app.route("/camera")
def camera_feed():
    return Response(generate_frames(),
                    mimetype="multipart/x-mixed-replace; boundary=frame")

@app.route("/upload", methods=["POST"])
def upload():
    global last_alert_time

    try:
        file = request.files["image"]
        if not file or file.filename == '':
            return jsonify({"error": "No file selected"}), 400
            
        print(f"Processing file: {file.filename}")
        
        # Read and decode image
        img_bytes = file.read()
        print(f"Image size: {len(img_bytes)} bytes")
        
        img = cv2.imdecode(np.frombuffer(img_bytes, np.uint8), cv2.IMREAD_COLOR)
        
        if img is None:
            print("Error: Could not decode image")
            return jsonify({"error": "Could not decode image file"}), 400
            
        print(f"Image shape: {img.shape}")

        # Use simplified detection
        print("Starting object detection...")
        weapon_detections, fight_detections, all_detections = detect_objects(img)
        print(f"Detection results: weapons={len(weapon_detections)}, fights={len(fight_detections)}")
        
        # Draw all detections
        img = draw_detections(img, all_detections)
        
        # Simple detection logic
        weapon_detected = len(weapon_detections) > 0
        fight_detected = len(fight_detections) > 0
        
        # Get unique weapon names for alert
        detected_weapons = set(det['name'] for det in weapon_detections)
        
        alert_text = "SAFE"
        current_time = time.time()

        if (weapon_detected or fight_detected) and \
           (current_time - last_alert_time > ALERT_COOLDOWN):
            print("Triggering alarm...")
            threading.Thread(target=play_alarm).start()
            last_alert_time = current_time

        if weapon_detected and fight_detected:
            weapons_list = ", ".join(sorted(detected_weapons))
            alert_text = f"ALERT: {weapons_list} + FIGHT DETECTED"
        elif weapon_detected:
            weapons_list = ", ".join(sorted(detected_weapons))
            alert_text = f"ALERT: {weapons_list} DETECTED"
        elif fight_detected:
            alert_text = "ALERT: FIGHT DETECTED"

        cv2.putText(img, alert_text, (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1,
                    (0, 0, 255) if alert_text != "SAFE" else (0, 255, 0), 3)

        _, buffer = cv2.imencode(".jpg", img)
        img_base64 = base64.b64encode(buffer).decode("utf-8")

        print(f"Analysis complete: {alert_text}")
        return jsonify({
            "image": img_base64,
            "alert": alert_text
        })
        
    except Exception as e:
        print(f"Error in upload route: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({"error": f"Analysis failed: {str(e)}"}), 500

@app.route("/stop_alarm", methods=["POST"])
def stop_alarm():
    global alarm_stop_requested
    alarm_stop_requested = True
    return jsonify({"status": "alarm stopped"})

@app.route("/alarm_status")
def alarm_status():
    return jsonify({"alarm_active": alarm_active})

# ================= RUN =================
if __name__ == "__main__":
    app.run(debug=True)
