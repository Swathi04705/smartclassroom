import streamlit as st
# --- 1. Page Config MUST be the very first Streamlit command ---
st.set_page_config(page_title="Emotion Detection", layout="wide")

import cv2
import torch
from PIL import Image
import numpy as np
from ultralytics import YOLO
import pandas as pd
from datetime import datetime, timedelta
import uuid
import os
from dotenv import load_dotenv

# Custom modules
from deep_sort_realtime.deepsort_tracker import DeepSort
from slack_messages import send_text_to_user, send_file_to_user, send_face_with_caption, validate_token
from pdf_report import generate_pdf, generate_bored_students_pdf

# Load Environment Variables
load_dotenv()
TARGET_SLACK_USER_ID = os.getenv("SLACK_USER_ID") 

st.title("🎥 Real-time Emotion Detection with Slack Integration")

# --- Sidebar: Slack Diagnostics ---
# --- Sidebar: Slack Diagnostics ---
# --- Sidebar: Professional View ---
with st.sidebar:
    st.header("Project Controls")
    st.info("System Status: Online")
    
    # Silent Token Check (Visual only)
    ok, info = validate_token()
    if ok:
        st.success("✅ Slack Connection Active")
    else:
        st.error(f"⚠️ Slack Error: {info}")
        
    st.markdown("---")
    st.write("This system automatically detects student engagement and sends PDF reports to the instructor via Slack.")

    # Test File (NEW)
    if st.button("Test Slack File"):
        # Create a dummy file to test
        with open("test_file.txt", "w") as f:
            f.write("This is a test file from Emotion AI.")
            
        if TARGET_SLACK_USER_ID:
            success, msg = send_file_to_user(TARGET_SLACK_USER_ID, "test_file.txt", "📂 Testing file upload capability")
            if success: st.success(msg)
            else: st.error(f"Failed: {msg}")
        else:
            st.error("No User ID in .env")

# --- Load Models ---
@st.cache_resource
def load_models():
    # Ensure you have these files in your directory
    try:
        face_detector = YOLO("yolov11n-face.pt")
        emotion_model = YOLO("best.pt")
        tracker = DeepSort(max_age=30)
        return face_detector, emotion_model, tracker
    except Exception as e:
        st.error(f"Error loading models: {e}. Ensure .pt files exist.")
        return None, None, None

class_map = {0: 'bored', 1: 'confused', 2: 'focused', 3: 'frustrated', 4: 'happy', 5: 'neutral', 6: 'surprised'}

def get_emotions(frame, face_model, emotion_model, tracker):
    results = face_model(frame)[0]
    annotated_frame = frame.copy()
    detected_emotions = []

    detections = []
    for box in results.boxes:
        x1, y1, x2, y2 = map(int, box.xyxy[0])
        conf = float(box.conf[0])
        detections.append(([x1, y1, x2 - x1, y2 - y1], conf, None)) 

    tracks = tracker.update_tracks(detections, frame=frame)

    for track in tracks:
        if not track.is_confirmed():
            continue
        track_id = track.track_id
        l, t, w, h = track.to_ltrb()
        x1, y1, x2, y2 = int(l), int(t), int(w), int(h)
        
        # Boundary checks
        h_img, w_img, _ = frame.shape
        x1, y1 = max(0, x1), max(0, y1)
        x2, y2 = min(w_img, x2), min(h_img, y2)

        face_crop = frame[y1:y2, x1:x2]
        
        if face_crop.size == 0:
            continue

        face_resized = cv2.resize(face_crop, (224, 224))
        face_rgb = cv2.cvtColor(face_resized, cv2.COLOR_BGR2RGB)
        
        # Inference
        emotion_pred = emotion_model(face_rgb, verbose=False)[0]
        emotion_cls = int(emotion_pred.probs.top1)
        confidence = float(emotion_pred.probs.top1conf)
        emotion_label = class_map.get(emotion_cls, "unknown")

        detected_emotions.append({
            "id": track_id,
            "emotion": emotion_label,
            "confidence": confidence,
            "face_crop": face_crop
        })

        # Visuals
        color = (0, 0, 255) if emotion_label == 'bored' else (0, 255, 0)
        cv2.rectangle(annotated_frame, (x1, y1), (x2, y2), color, 2)
        text = f"ID {track_id}: {emotion_label} ({confidence*100:.0f}%)"
        cv2.putText(annotated_frame, text, (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)

    return annotated_frame, detected_emotions

# --- Initialization ---
os.makedirs("faces", exist_ok=True)
face_model, emotion_model, tracker = load_models()

if face_model is not None:
    FRAME_WINDOW = st.image([])

    # Session State Setup
    if 'run' not in st.session_state: st.session_state.run = False
    if 'emotion_log' not in st.session_state: st.session_state.emotion_log = []
    if 'session_id' not in st.session_state: st.session_state.session_id = str(uuid.uuid4())[:8]
    if 'report_generated' not in st.session_state: st.session_state.report_generated = False
    if 'saved_faces' not in st.session_state: st.session_state.saved_faces = {}
    if 'bored_counter' not in st.session_state: st.session_state.bored_counter = {}
    if 'last_notification_time' not in st.session_state: st.session_state.last_notification_time = datetime.min
    if "notified_bored_ids" not in st.session_state: st.session_state.notified_bored_ids = set()

    col1, col2 = st.columns(2)
    with col1:
        if st.button("▶️ Start Video"):
            st.session_state.run = True
            st.session_state.report_generated = False
    with col2:
        if st.button("⏹️ Stop & Generate Report"):
            st.session_state.run = False

    # --- Main Loop ---
    if st.session_state.run:
        cam = cv2.VideoCapture(0)
        while st.session_state.run:
            ret, frame = cam.read()
            if not ret:
                st.error("Camera not detected.")
                break
            
            frame = cv2.flip(frame, 1)
            annotated, emotions = get_emotions(frame, face_model, emotion_model, tracker)
            
            # Process Emotions
            # Process Emotions
            for emotion_data in emotions:
                face_id = emotion_data["id"]
                emotion = emotion_data["emotion"]

                # --- 1. CRITICAL FIX: Save Face Immediately if new ---
                if face_id not in st.session_state.saved_faces:
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    # Create a filename
                    face_filename = f"faces/face_{face_id}_{timestamp}.jpg"
                    # Save the image to disk
                    cv2.imwrite(face_filename, emotion_data["face_crop"])
                    # Register in session state
                    st.session_state.saved_faces[face_id] = face_filename
                # -----------------------------------------------------

                # Boredom Logic
                if emotion == "bored":
                    st.session_state.bored_counter[face_id] = st.session_state.bored_counter.get(face_id, 0) + 1
                else:
                    st.session_state.bored_counter[face_id] = 0

                # Threshold Trigger (20 Frames)
                if st.session_state.bored_counter[face_id] == 20:
                    if face_id not in st.session_state.notified_bored_ids:
                        # Retrieve the already saved face path
                        face_filename = st.session_state.saved_faces.get(face_id)
                        
                        if face_filename and TARGET_SLACK_USER_ID:
                            send_face_with_caption(
                                user_id=TARGET_SLACK_USER_ID,
                                face_path=face_filename,
                                caption=f"😴 Alert: Student ID {face_id} seems consistently bored."
                            )
                        st.session_state.notified_bored_ids.add(face_id)

                # Logging
                face_path_log = st.session_state.saved_faces.get(face_id)
                
                st.session_state.emotion_log.append({
                    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "id": face_id,
                    "emotion": emotion,
                    "confidence": emotion_data["confidence"],
                    "face_path": face_path_log
                })

            # Display
            annotated_rgb = cv2.cvtColor(annotated, cv2.COLOR_BGR2RGB)
            FRAME_WINDOW.image(annotated_rgb)
            
        cam.release()

    # --- Post-Processing ---
if not st.session_state.run and st.session_state.emotion_log and not st.session_state.report_generated:

    df = pd.DataFrame(st.session_state.emotion_log)
    session_id = st.session_state.session_id

    # Generate report
    full_report_path = generate_pdf(
        session_id,
        df,
        st.session_state.saved_faces
    )

    # Send to Slack
    if TARGET_SLACK_USER_ID and full_report_path:

        st.info("Sending report to Slack...")

        send_file_to_user(
            TARGET_SLACK_USER_ID,
            full_report_path,
            "📊 Final Session Report"
        )

    # Download button
    st.success("✅ Session Ended. Report generated.")

    with open(full_report_path, "rb") as f:
        st.download_button(
            "📄 Download Report",
            data=f,
            file_name=os.path.basename(full_report_path)
        )

    st.session_state.report_generated = True