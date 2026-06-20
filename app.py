import streamlit as st
import cv2
import numpy as np
import os
import time
from PIL import Image
import matplotlib.pyplot as plt
from tomato_analyser import TomatoAnalyser

# Import serial for ESP32 connection
try:
    import serial
    import serial.tools.list_ports
    serial_available = True
except ImportError:
    serial_available = False

# Page Configuration
st.set_page_config(
    page_title="TomaTech | AI Tomato Quality Sorting System",
    page_icon="🍅",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Styling (CSS) for premium aesthetics (glassmorphism look & feel)
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
    }
    
    .stApp {
        background: linear-gradient(135deg, #0f0c20 0%, #15102a 50%, #06020f 100%);
        color: #e2e8f0;
    }
    
    /* Title container styling */
    .title-container {
        padding: 1.5rem;
        background: rgba(255, 255, 255, 0.03);
        border-radius: 20px;
        border: 1px rgba(255, 255, 255, 0.05) solid;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.3);
        backdrop-filter: blur(10px);
        margin-bottom: 2rem;
        text-align: center;
    }
    
    .main-title {
        background: linear-gradient(90deg, #ff4e50 0%, #f9d423 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 2.8rem;
        font-weight: 800;
        margin-bottom: 0.2rem;
    }
    
    .subtitle {
        color: #94a3b8;
        font-size: 1.1rem;
        font-weight: 400;
    }

    /* Metric card design */
    .metric-card {
        background: rgba(255, 255, 255, 0.02);
        border-radius: 16px;
        border: 1px rgba(255, 255, 255, 0.05) solid;
        padding: 1rem;
        text-align: center;
        transition: transform 0.3s ease, border 0.3s ease;
        box-shadow: 0 4px 20px rgba(0,0,0,0.15);
    }
    .metric-card:hover {
        transform: translateY(-5px);
        border: 1px rgba(255, 78, 80, 0.3) solid;
        background: rgba(255, 255, 255, 0.04);
    }
    .metric-title {
        font-size: 0.85rem;
        color: #94a3b8;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-bottom: 0.3rem;
    }
    .metric-value {
        font-size: 1.6rem;
        font-weight: 700;
        color: #ffffff;
    }
    .metric-score {
        font-size: 0.85rem;
        font-weight: 600;
        color: #10b981;
        margin-top: 0.2rem;
    }

    /* Large result boxes */
    .result-container-good {
        background: linear-gradient(135deg, rgba(16, 185, 129, 0.15) 0%, rgba(5, 150, 105, 0.05) 100%);
        border: 2px #10b981 solid;
        border-radius: 20px;
        padding: 1.8rem;
        text-align: center;
        box-shadow: 0 8px 32px 0 rgba(16, 185, 129, 0.1);
    }
    .result-container-bad {
        background: linear-gradient(135deg, rgba(239, 68, 68, 0.15) 0%, rgba(220, 38, 38, 0.05) 100%);
        border: 2px #ef4444 solid;
        border-radius: 20px;
        padding: 1.8rem;
        text-align: center;
        box-shadow: 0 8px 32px 0 rgba(239, 68, 68, 0.1);
    }
    .result-header {
        font-size: 1.2rem;
        color: #94a3b8;
        text-transform: uppercase;
        margin-bottom: 0.5rem;
    }
    .result-decision {
        font-size: 2.2rem;
        font-weight: 800;
        margin-bottom: 0.5rem;
    }
    .good-text { color: #10b981; }
    .bad-text { color: #ef4444; }
    
    .score-gauge {
        font-size: 3rem;
        font-weight: 800;
        color: #ffffff;
    }
</style>
""", unsafe_allow_html=True)

# Helper function to generate synthetic testing tomatoes
def generate_synthetic_tomato(tomato_type="perfect"):
    # Dark gray background
    img = np.ones((400, 400, 3), dtype=np.uint8) * 30
    center = (200, 200)
    radius = 120
    
    if tomato_type == "perfect":
        # Draw healthy red sphere (with shading/gradient)
        for r in range(radius, 0, -2):
            color_val = int(120 + 135 * (1 - r/radius))  # brighter at center
            cv2.circle(img, center, r, (20, 20, color_val), -1) # BGR: Red
        # Stem
        cv2.circle(img, (200, 75), 10, (40, 150, 40), -1)
        cv2.line(img, (200, 75), (200, 95), (40, 150, 40), 4)
        for angle in [0, 45, 135, 180, 225, 315]:
            rad = np.deg2rad(angle)
            end_x = int(200 + 20 * np.cos(rad))
            end_y = int(75 + 20 * np.sin(rad))
            cv2.line(img, (200, 75), (end_x, end_y), (45, 160, 45), 3)

    elif tomato_type == "green":
        # Draw unripe green tomato
        for r in range(radius, 0, -2):
            color_val = int(80 + 120 * (1 - r/radius))
            cv2.circle(img, center, r, (20, color_val, 20), -1) # BGR: Green
        # Stem
        cv2.circle(img, (200, 75), 10, (20, 90, 20), -1)
        cv2.line(img, (200, 75), (200, 95), (20, 90, 20), 4)

    elif tomato_type == "diseased":
        # Red tomato with black spots
        for r in range(radius, 0, -2):
            color_val = int(120 + 135 * (1 - r/radius))
            cv2.circle(img, center, r, (20, 20, color_val), -1)
        # Add black/dark spots
        cv2.circle(img, (150, 180), 12, (10, 15, 12), -1)
        cv2.circle(img, (240, 220), 16, (8, 12, 10), -1)
        cv2.circle(img, (180, 250), 9, (12, 18, 15), -1)
        # Stem
        cv2.circle(img, (200, 75), 10, (40, 150, 40), -1)
        cv2.line(img, (200, 75), (200, 95), (40, 150, 40), 4)

    elif tomato_type == "cracked":
        # Red tomato with cracks/damage
        for r in range(radius, 0, -2):
            color_val = int(120 + 135 * (1 - r/radius))
            cv2.circle(img, center, r, (20, 20, color_val), -1)
        # Draw cracks
        points = [(130, 130), (160, 160), (180, 170), (210, 160), (250, 140)]
        for i in range(len(points)-1):
            cv2.line(img, points[i], points[i+1], (10, 10, 10), 3)
        points2 = [(220, 220), (240, 250), (260, 280)]
        for i in range(len(points2)-1):
            cv2.line(img, points2[i], points2[i+1], (10, 10, 10), 4)
        # Stem
        cv2.circle(img, (200, 75), 10, (40, 150, 40), -1)

    elif tomato_type == "undersized":
        # Perfect shape but very small
        small_radius = 65
        for r in range(small_radius, 0, -2):
            color_val = int(120 + 135 * (1 - r/small_radius))
            cv2.circle(img, center, r, (20, 20, color_val), -1)
        # Stem
        cv2.circle(img, (200, 130), 6, (40, 150, 40), -1)
        cv2.line(img, (200, 130), (200, 145), (40, 150, 40), 2)

    return img

# Initialize analyzer
analyser = TomatoAnalyser()

# Main Title Header
st.markdown("""
<div class="title-container">
    <div class="main-title">🍅 TomaTech Control Center</div>
    <div class="subtitle">AI-Powered Tomato Quality Grading & Automated Sorting Pipeline</div>
</div>
""", unsafe_allow_html=True)

# -------------------------------------------------------------
# SIDEBAR - Hardware & Config
# -------------------------------------------------------------
st.sidebar.markdown("### ⚙️ Pipeline Configuration")

# ESP32 Connection
st.sidebar.markdown("#### 🔌 ESP32 Microcontroller")
serial_port = None
connected = False

if serial_available:
    ports = [p.device for p in serial.tools.list_ports.comports()]
    ports = ["Mock Serial (Simulation)"] + ports
    selected_port = st.sidebar.selectbox("Select COM Port", ports)
    baud_rate = st.sidebar.selectbox("Baud Rate", [115200, 9600])
    
    if selected_port != "Mock Serial (Simulation)":
        connect_btn = st.sidebar.button("Connect to ESP32")
        if connect_btn:
            try:
                serial_port = serial.Serial(selected_port, baud_rate, timeout=1)
                st.sidebar.success(f"Connected to {selected_port}")
                connected = True
            except Exception as e:
                st.sidebar.error(f"Error connecting: {e}")
    else:
        st.sidebar.info("Running in Serial Simulation Mode")
else:
    st.sidebar.warning("pyserial not detected. Running in Simulation Mode.")

# Image Source Selection
st.sidebar.markdown("#### 📷 Input Feed Source")
source_option = st.sidebar.radio(
    "Choose Input Method",
    ("Synthetic Sample Generator", "Upload Image File", "Live Camera Feed", "Browse Local Dataset Folder")
)

# Sorting Criteria overrides
st.sidebar.markdown("#### 🎚️ Grading Parameters")
min_good_score = st.sidebar.slider("Minimum Score for Good Basket (A)", 50, 95, 80)

# -------------------------------------------------------------
# IMAGE ACQUISITION
# -------------------------------------------------------------
img_to_analyze = None

if source_option == "Synthetic Sample Generator":
    sample_type = st.selectbox(
        "Select Sample Tomato Profile to Test",
        ["Premium Red Tomato (Good)", "Unripe Green Tomato (Bad)", "Diseased Tomato with Black Spots (Bad)", "Cracked/Damaged Tomato (Bad)", "Undersized Tomato (Bad)"]
    )
    
    if sample_type == "Premium Red Tomato (Good)":
        img_to_analyze = generate_synthetic_tomato("perfect")
    elif sample_type == "Unripe Green Tomato (Bad)":
        img_to_analyze = generate_synthetic_tomato("green")
    elif sample_type == "Diseased Tomato with Black Spots (Bad)":
        img_to_analyze = generate_synthetic_tomato("diseased")
    elif sample_type == "Cracked/Damaged Tomato (Bad)":
        img_to_analyze = generate_synthetic_tomato("cracked")
    elif sample_type == "Undersized Tomato (Bad)":
        img_to_analyze = generate_synthetic_tomato("undersized")

elif source_option == "Upload Image File":
    uploaded_file = st.file_uploader("Upload Tomato Image...", type=["jpg", "jpeg", "png"])
    if uploaded_file is not None:
        file_bytes = np.asarray(bytearray(uploaded_file.read()), dtype=np.uint8)
        img_to_analyze = cv2.imdecode(file_bytes, 1)
    else:
        st.info("Please upload a tomato image in the panel above.")

elif source_option == "Live Camera Feed":
    camera_img = st.camera_input("Capture Tomato Image")
    if camera_img is not None:
        file_bytes = np.asarray(bytearray(camera_img.read()), dtype=np.uint8)
        img_to_analyze = cv2.imdecode(file_bytes, 1)

elif source_option == "Browse Local Dataset Folder":
    dataset_dir = "C:/Users/WINDOWS/OneDrive/Desktop/sortex/dataset"
    if not os.path.exists(dataset_dir):
        st.warning(f"Dataset folder does not exist at {dataset_dir}")
        st.info("💡 Run `python download_dataset.py` in your terminal to download your Drive dataset, or copy your tomato images to this directory manually.")
    else:
        # Find all images recursively
        valid_extensions = (".jpg", ".jpeg", ".png", ".bmp")
        image_files = []
        for root, _, files in os.walk(dataset_dir):
            for file in files:
                if file.lower().endswith(valid_extensions):
                    rel_path = os.path.relpath(os.path.join(root, file), dataset_dir)
                    image_files.append(rel_path)
        
        if not image_files:
            st.warning("No images found in your dataset folder.")
            st.info("Please add image files (.jpg, .jpeg, .png) to your dataset folder.")
        else:
            selected_file = st.selectbox(
                f"Select an image from dataset ({len(image_files)} files found)",
                sorted(image_files)
            )
            full_path = os.path.join(dataset_dir, selected_file)
            img_to_analyze = cv2.imread(full_path)
            st.success(f"Loaded: `{selected_file}`")

# -------------------------------------------------------------
# PROCESSING & VISUALIZATION
# -------------------------------------------------------------
if img_to_analyze is not None:
    # Run OpenCV Feature extraction
    with st.spinner("Analyzing tomato quality parameters..."):
        # Let's add a slight delay to simulate camera frame extraction
        time.sleep(0.3)
        res = analyser.analyze(img_to_analyze)
    
    # Adjust decision based on sidebar score override
    total_score = res["total_score"]
    decision = "Good (Basket A)" if total_score >= min_good_score else "Bad (Basket B)"
    
    # Send Command to ESP32
    esp32_log_text = ""
    if decision == "Good (Basket A)":
        cmd_char = 'A'
    else:
        cmd_char = 'B'
        
    if connected and serial_port:
        try:
            serial_port.write(cmd_char.encode())
            esp32_log_text = f"Sent '{cmd_char}' to ESP32 successfully. Waiting for servo actuation..."
        except Exception as e:
            esp32_log_text = f"Failed to send to ESP32: {e}"
    else:
        esp32_log_text = f"[SIMULATION] Serial command '{cmd_char}' sent to simulated ESP32."

    # LAYOUT: Two main columns
    col1, col2 = st.columns([1, 1.2])

    with col1:
        st.subheader("📸 Camera Capture")
        st.image(res["images"]["original"], use_container_width=True, caption="Raw Frame from Camera")
        
        # Display large Decision Box
        st.markdown("### Pipeline Output Decision")
        if decision == "Good (Basket A)":
            st.markdown(f"""
            <div class="result-container-good">
                <div class="result-header">Sorting Output</div>
                <div class="result-decision good-text">🟢 BASKET A (GOOD)</div>
                <div>Quality Score: <span class="score-gauge">{total_score}</span> / 100</div>
                <div style="margin-top: 10px; font-size: 0.9rem; color: #a7f3d0;">Tomato meets all safety and aesthetic criteria. Ready to pack.</div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div class="result-container-bad">
                <div class="result-header">Sorting Output</div>
                <div class="result-decision bad-text">🔴 BASKET B (BAD)</div>
                <div>Quality Score: <span class="score-gauge">{total_score}</span> / 100</div>
                <div style="margin-top: 10px; font-size: 0.9rem; color: #fca5a5;">Tomato does not meet standard parameters. Actuating rejecter.</div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown(f"**ESP32 Serial Feedback:** `{esp32_log_text}`")

    with col2:
        st.subheader("🔬 Computer Vision Feature Extraction")
        
        # Tabs for visual steps
        tab1, tab2, tab3, tab4 = st.tabs([
            "🎨 Color Segmentation", 
            "📐 Bounding Box & Size", 
            "🕸️ Surface Texture (LBP)", 
            "⚠️ Defect & Spot Map"
        ])
        
        with tab1:
            st.image(res["images"]["color_split"], use_container_width=True, 
                     caption="Color Masks Overlay (Red = Ripe, Yellow = Turning, Green = Unripe)")
            col_a, col_b, col_c = st.columns(3)
            col_a.metric("Red Component", f"{res['metrics']['color']['red_pct']:.1f}%")
            col_b.metric("Yellow Component", f"{res['metrics']['color']['yellow_pct']:.1f}%")
            col_c.metric("Green Component", f"{res['metrics']['color']['green_pct']:.1f}%")
            
        with tab2:
            st.image(res["images"]["contours"], use_container_width=True, 
                     caption="OpenCV Contour Detection & Bounding Box Area measurement")
            col_d, col_e = st.columns(2)
            col_d.metric("Contour Area", f"{int(res['metrics']['size']['contour_area_px'])} px")
            col_e.metric("Aspect Ratio (W/H)", f"{res['metrics']['size']['aspect_ratio']:.2f}")
            
        with tab3:
            st.image(res["images"]["texture_lbp"], use_container_width=True, 
                     caption="Local Binary Pattern (LBP) texture map to detect cracks/wrinkles")
            st.metric("LBP Texture Roughness Index", f"{res['metrics']['texture']['roughness_index']:.2f}")

        with tab4:
            st.image(res["images"]["defects"], use_container_width=True, 
                     caption="Adaptive Intensity Thresholding of spots/blemishes")
            st.metric("Blemish/Spot Coverage Area", f"{res['metrics']['health']['spot_pct']:.2f}%")

    # Metrics Details Grid
    st.markdown("### 📊 Detailed Quality Breakdown")
    m_col1, m_col2, m_col3, m_col4, m_col5, m_col6 = st.columns(6)

    m_col1.markdown(f"""
    <div class="metric-card">
        <div class="metric-title">Color Class</div>
        <div class="metric-value">HSV Split</div>
        <div class="metric-score">Score: {res['metrics']['color']['score']}/25</div>
    </div>
    """, unsafe_allow_html=True)

    m_col2.markdown(f"""
    <div class="metric-card">
        <div class="metric-title">Size Grade</div>
        <div class="metric-value">{res['metrics']['size']['size_class']}</div>
        <div class="metric-score">Score: {res['metrics']['size']['score']}/15</div>
    </div>
    """, unsafe_allow_html=True)

    m_col3.markdown(f"""
    <div class="metric-card">
        <div class="metric-title">Texture</div>
        <div class="metric-value">{res['metrics']['texture']['texture_class']}</div>
        <div class="metric-score">Score: {res['metrics']['texture']['score']}/15</div>
    </div>
    """, unsafe_allow_html=True)

    m_col4.markdown(f"""
    <div class="metric-card">
        <div class="metric-title">Ripeness</div>
        <div class="metric-value">{res['metrics']['ripeness']['class']}</div>
        <div class="metric-score">Score: {res['metrics']['ripeness']['score']}/20</div>
    </div>
    """, unsafe_allow_html=True)

    m_col5.markdown(f"""
    <div class="metric-card">
        <div class="metric-title">Health</div>
        <div class="metric-value">{res['metrics']['health']['class']}</div>
        <div class="metric-score">Score: {res['metrics']['health']['score']}/20</div>
    </div>
    """, unsafe_allow_html=True)

    m_col6.markdown(f"""
    <div class="metric-card">
        <div class="metric-title">Defects</div>
        <div class="metric-value">{res['metrics']['defects']['class']}</div>
        <div class="metric-score">Score: {res['metrics']['defects']['score']}/5</div>
    </div>
    """, unsafe_allow_html=True)

else:
    # Landing page state
    st.info("👈 Please select or upload a tomato image in the left sidebar to start the grading system.")
    
    # Quick architecture flow diagram
    st.markdown("### 🔗 System Pipeline Architecture")
    st.markdown("""
    ```
    +------------------+     +-------------------+     +-------------------------+     +--------------------+
    |  Tomato Camera   | --> | YOLOv11 Detector  | --> | OpenCV Feature Analyzer | --> |  Streamlit Portal  |
    |  (Real/Synthetic)|     | (Location Crops)  |     | (Color, Texture, Size)  |     | (Scoring Dashboard)|
    +------------------+     +-------------------+     +-------------------------+     +--------------------+
                                                                                                  |
                                                                                                  v
                                                                                           +--------------------+
                                                                                           |  ESP32 Controller  |
                                                                                           |  (Servo Actuation) |
                                                                                           +--------------------+
    ```
    """)
