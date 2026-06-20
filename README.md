# 🍅 TomaTech: AI Tomato Quality Grading & Sorting System

This project is a computer vision-driven tomato sorting system that detects quality using six different categories (Color, Texture, Size, Ripeness, Health, defects) and splits tomatoes into two baskets: **Good (Basket A)** or **Bad (Basket B)**.

---

## 📂 Project Directory Structure

```text
sortex/
│
├── requirements.txt         # Required Python libraries
├── app.py                   # Streamlit control dashboard & simulation UI
├── tomato_analyser.py       # OpenCV feature extraction & scoring rules
├── train_yolo.py            # Custom YOLOv11 model training script template
├── data_template.yaml       # Dataset YAML file template for YOLOv11
├── download_dataset.py      # Downloader utility for custom drive dataset
├── esp32_sorter.ino         # Arduino C++ script for ESP32 & Servo sorting motor
└── README.md                # System documentation & 8-week POA (this file)
```

---

## 🛠️ Step-by-Step Environment Setup

### 1. Python environment configuration
Open your terminal (PowerShell / Command Prompt) and navigate to the project folder, then install the dependencies:
```bash
cd "C:\Users\WINDOWS\OneDrive\Desktop\sortex"
pip install -r requirements.txt
```

### 2. Download your Custom Tomato Dataset
Run the download script to automatically retrieve your Drive dataset images and save them directly inside the `dataset/` folder:
```bash
python download_dataset.py
```
*Note: If Google Drive rate-limits the automated download, open the link manually in your browser: [Google Drive Folder](https://drive.google.com/drive/folders/1Tz1JEbsakMc4KU31ZWEVFDD2CWnWY7IL), download it as a ZIP, and extract it to the `C:\Users\WINDOWS\OneDrive\Desktop\sortex\dataset` folder.*

### 3. Running the Control Center UI
Launch the interactive Streamlit dashboard:
```bash
streamlit run app.py
```
*Note: After launching the app, change the "Input Feed Source" in the sidebar to **Browse Local Dataset Folder** to directly test your custom Drive images!*

---

## 📶 Hardware Wiring Diagram (ESP32 + Servo)

Connect the SG90 or MG996R Servo motor to the ESP32 as follows:

| SG90/MG996R Pin | Color | ESP32 Pin | Note |
| :--- | :--- | :--- | :--- |
| **Signal** | Orange / Yellow | **GPIO 18** | High-speed PWM pin |
| **VCC** | Red | **VBUS (5V)** | Connect to external 5V if servo stutters |
| **GND** | Brown / Black | **GND** | Common ground reference |

To flash the code:
1. Open the [esp32_sorter.ino](file:///C:/Users/WINDOWS/OneDrive/Desktop/sortex/esp32_sorter.ino) in the Arduino IDE.
2. In Arduino IDE, install the library: **ESP32Servo** by Kevin Sweet (Sketch -> Include Library -> Manage Libraries).
3. Connect your ESP32 board, select it in the IDE, and click **Upload**.

---

## 📈 Tech Stack Comparison & Justification

### 1. Object Detection: YOLOv11 vs. Others
- **Alternatives**: Faster R-CNN, SSD (Single Shot Detector), EfficientDet.
- **Why YOLOv11?**:
  - **Speed**: YOLOv11 has a highly optimized lightweight architecture running at 60+ FPS on edge computers.
  - **Single Stage**: Detects and classifies object features in a single pass.
  - **Developer Friendly**: Ultralytics provides a Python SDK that can be trained and exported to ONNX or OpenVINO with a single line of code.

### 2. Image Processing: OpenCV vs. Pillow / Scikit-Image
- **Alternatives**: PIL (Pillow), Scikit-Image, ImageAI.
- **Why OpenCV?**:
  - **Speed**: Built on highly optimized C/C++ libraries.
  - **Color Spaces**: Provides extremely simple conversion APIs (`cv2.cvtColor`) and range filters (`cv2.inRange`) for color masking.
  - **Geometry**: Built-in contour calculations (`cv2.findContours`, `cv2.contourArea`) which allow real-time dimension sizing.

### 3. deep Learning Framework: PyTorch vs. TensorFlow / Keras
- **Why PyTorch?**:
  - YOLOv11 is natively built and optimized on top of PyTorch.
  - Easier debugging using standard Python stack traces and dynamic computation graphs.

### 4. Interactive Portal: Streamlit vs. Flask / React
- **Why Streamlit?**:
  - **Rapid UI Construction**: Allows creating complex image sliders, graphs, camera feeds, and connection panels in pure Python without writing HTML/JS/CSS.
  - **Built-in components**: Supports charts, webcam modules, file upload handlers out-of-the-box.

---

## 📅 8-Week Plan of Action (POA)

### 🗓️ Week 1: Dataset Gathering & Cleaning
- Acquire your custom dataset.
- Clean bad datasets: delete blurry, corrupted, duplicate, or overly dark frames.
- Organize directory structure into clean quality labels.

### 🗓️ Week 2: Image Annotation
- Run CVAT or Label Studio locally.
- Annotate tomatoes with bounding boxes. Export labels in **YOLOv8/YOLOv11** text format.
- Split dataset into: `train` (70%), `val` (20%), `test` (10%).

### 🗓️ Week 3: Model Training
- Set up PyTorch CUDA drivers on your computer to enable GPU acceleration.
- Launch [train_yolo.py](file:///C:/Users/WINDOWS/OneDrive/Desktop/sortex/train_yolo.py) script to train a custom YOLO model.
- Monitor training metrics (Loss curves, mAP50, mAP50-95).

### 🗓️ Week 4: Model Optimization & Fine-tuning
- Evaluate model accuracy on the test split.
- Identify false detections (e.g. green stems misidentified as spots). Add negative background images to resolve false positives.
- Export trained model weights to `best.pt`.

### 🗓️ Week 5: OpenCV Extraction Tuning
- Calibrate the Hue-Saturation-Value (HSV) bounds inside [tomato_analyser.py](file:///C:/Users/WINDOWS/OneDrive/Desktop/sortex/tomato_analyser.py) to match your camera sensor.
- Fine-tune size thresholds (contour area size) based on physical distance between camera lens and conveyor belt.

### 🗓️ Week 6: Grading & Scoring Rules Development
- Set up weights for categories: Color (25%), Ripeness (20%), Health (20%), Size (15%), Texture (15%), Defects (5%).
- Adjust the grading threshold (e.g., minimum score = 80) inside the Streamlit dashboard to match commercial guidelines.

### 🗓️ Week 7: Microcontroller Integration
- Flash the [esp32_sorter.ino](file:///C:/Users/WINDOWS/OneDrive/Desktop/sortex/esp32_sorter.ino) onto your ESP32.
- Build the physical sorting tray/arm using the SG90 or MG996R servo motor.
- Test serial inputs from a serial monitor manually.

### 🗓️ Week 8: End-to-End Pipeline Testing & Calibration
- Connect Webcam + ESP32 to your PC.
- Launch Streamlit dashboard, select the correct COM port, and start the conveyor belt.
- Test and calibrate real-time sorting latency. Document results for final submission.
