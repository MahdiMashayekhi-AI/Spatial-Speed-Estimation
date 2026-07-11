# Highway Vehicle Speed Estimation

## 🚗 Real-Time Vehicle Speed Detection from Traffic Camera Footage

![Demo of the project](./demo.gif)

---

## 📋 Table of Contents
- [Overview](#overview)
- [Features](#features)
- [How It Works](#how-it-works)
- [Technical Architecture](#technical-architecture)
- [Installation](#installation)
- [Usage](#usage)
- [Project Structure](#project-structure)
- [Parameters & Configuration](#parameters--configuration)
- [Results](#results)
- [Limitations](#limitations)
- [Future Improvements](#future-improvements)
- [License](#license)

---

## Overview

This project implements a **real-time vehicle speed estimation system** using computer vision and deep learning techniques. It processes highway traffic footage, detects vehicles using YOLOv26, tracks them across frames, and calculates their speed in kilometers per hour (km/h).

The system applies **perspective transformation** to convert pixel coordinates to real-world measurements, making speed estimation accurate even with angled camera views.

---

## ✨ Features

- **Real-time Vehicle Detection**: Uses YOLOv26n for fast and accurate vehicle detection
- **Multi-Object Tracking**: Tracks multiple vehicles simultaneously with unique IDs
- **Speed Estimation**: Calculates vehicle speed in km/h with smoothing algorithms
- **Perspective Correction**: Applies bird's-eye view transformation for accurate distance measurement
- **Noise Reduction**: Implements moving average filtering to stabilize speed readings
- **Anomaly Filtering**: Removes unrealistic speed values (0-250 km/h range)
- **Visual Feedback**: Displays speed labels directly on each detected vehicle

---

## 🔧 How It Works

### 1. **Vehicle Detection**
- YOLOv26n detects vehicles in each frame
- Returns bounding boxes with class labels and confidence scores

### 2. **Object Tracking**
- Built-in tracking assigns persistent IDs to vehicles across frames
- Maintains position history for each tracked vehicle

### 3. **Perspective Transformation**
- Maps pixel coordinates to real-world ground plane
- Uses 4 source points (from video) to 4 destination points (bird's-eye view)
- Converts image coordinates to a 500×700 meter grid

### 4. **Speed Calculation**
```
1. Select bottom-center point of each vehicle's bounding box
2. Transform point using perspective matrix
3. Calculate distance traveled over 6 frames (0.2 seconds)
4. Convert pixel distance to meters
5. Compute speed: distance / time interval
6. Apply moving average filter (window size = 15)
```

### 5. **Noise Reduction**
- **Moving Average**: Smooths speed fluctuations over 15 readings
- **Anomaly Filtering**: Discards speeds outside 0-250 km/h range
- **Position Smoothing**: Uses bottom-center point for stable tracking

---

## 🏗 Technical Architecture

### Technologies Used
- **Python 3.8+**
- **OpenCV**: Image processing and video handling
- **Ultralytics YOLOv26**: Object detection and tracking
- **NumPy**: Mathematical computations
- **Perspective Transformation**: Coordinate mapping

### Algorithm Pipeline
```
Video Input → Frame Capture → YOLO Detection → 
Object Tracking → Perspective Transform → 
Speed Calculation → Moving Average → 
Visual Output
```

### Key Parameters
| Parameter | Value | Description |
|-----------|-------|-------------|
| Image Width | 500 px | Destination perspective view width |
| Image Height | 700 px | Destination perspective view height |
| Meters per Pixel X | 21/500 = 0.042 | Real-world width per pixel |
| Meters per Pixel Y | 200/700 = 0.286 | Real-world height per pixel |
| History Buffer | 30 frames | Number of positions stored per vehicle |
| Speed Window | 15 readings | Moving average window size |
| Frame Interval | 6 frames | Distance calculation interval |
| Speed Range | 0-250 km/h | Valid speed filtering |

---

## 📦 Installation

### Prerequisites
```bash
Python 3.8 or higher
pip package manager
```

### Setup

1. **Clone the repository**
```bash
git clone https://github.com/MahdiMashayekhi-AI/Machine-Learning-Projects/tree/main/05-deep-learning/highway-speed-estimation.git
cd highway-speed-estimation
```

2. **Install dependencies**
```bash
pip install opencv-python numpy ultralytics
```

3. **Download YOLO weights**
```bash
# The script will automatically download yolo26n.pt on first run
# Or manually download from Ultralytics
```

4. **Prepare your video**
- Place your traffic video as `Highway.mp4` in the project root
- Or modify the video path in the script

---

## 🚀 Usage

### Basic Usage

```bash
python speed_estimation.py
```

### Configuration

Modify these parameters in the script:

```python
# Perspective transformation points (source coordinates from your video)
pts_src = np.array([
    [860, 390],   # Top-left
    [1056, 390],  # Top-right
    [1870, 925],  # Bottom-right
    [0, 925]      # Bottom-left
], dtype=np.float32)

# Destination points (bird's-eye view)
pts_dst = np.array([
    [0, 0],
    [width, 0],
    [width, height],
    [0, height]
], dtype=np.float32)

# Real-world dimensions (adjust for your specific highway)
METERS_PER_PIXEL_X = 21.0 / width   # Highway width
METERS_PER_PIXEL_Y = 200.0 / height # Highway length in view

# Speed filtering parameters
speed_history_max = 15    # Moving average window
track_history_max = 30    # Position history buffer
frame_interval = 6        # Frames between speed calculations
speed_range = (0, 250)    # Valid speed range in km/h
```

### Controls
- **Press `q`** to exit the application

---

## 📁 Project Structure

```
highway-speed-estimation/
│
├── speed_estimation.py      # Main application script
├── Highway.mp4              # Input video file
├── yolo26n.pt              # YOLO model weights (auto-downloaded)
├── demo.gif                # Demonstration animation
├── README.md               # Project documentation
└── requirements.txt        # Python dependencies
```

---

## ⚙️ Parameters & Configuration

### Perspective Transformation Points

The source points (`pts_src`) must be selected from your specific video:

```python
# Default source points for a highway intersection view
pts_src = np.array([
    [860, 390],   # Top-left corner of road
    [1056, 390],  # Top-right corner of road
    [1870, 925],  # Bottom-right corner of road
    [0, 925]      # Bottom-left corner of road
], dtype=np.float32)
```

**How to select your own points:**
1. Identify four corners of the road in your video
2. Use image editing software or OpenCV to get pixel coordinates
3. Update the `pts_src` array accordingly

### Real-World Calibration

```python
# Highway width: ~21 meters (7 lanes × 3 meters)
# Highway visible length: ~200 meters (adjust based on your camera view)
METERS_PER_PIXEL_X = 21.0 / width
METERS_PER_PIXEL_Y = 200.0 / height
```

**Calibration Tips:**
- Measure actual road width using Google Maps
- Count lanes and multiply by standard lane width (3-3.5 meters)
- For more accuracy, use a reference object of known size

---

## 📊 Results

### Speed Estimation Accuracy
- **Resolution**: ±5 km/h after smoothing
- **Range**: 0-250 km/h (configurable)
- **Update Rate**: Real-time (depends on FPS)

### Visual Output
- Green bounding boxes around detected vehicles
- Speed display (km/h) above each vehicle
- Unique vehicle IDs (optional)
- Live video feed with overlay

### Performance
- **Detection**: ~10-50ms per frame (depends on hardware)
- **Tracking**: ~5ms per frame
- **Total Processing**: ~15-55ms per frame
- **Real-time**: Yes (works with 30 FPS video)

---

## ⚠️ Limitations

1. **Perspective Dependency**: Requires accurate calibration points
2. **Camera Angle**: Works best with overhead or semi-overhead views
3. **Lighting Conditions**: Performance degrades in poor lighting
4. **Occlusion**: May lose tracking when vehicles overlap
5. **Speed Accuracy**: Approximate ±10-15% without precise calibration
6. **Fixed Camera**: Assumes stationary camera position

---

## 🔮 Future Improvements

- [ ] **Kalman Filter**: For smoother trajectory prediction
- [ ] **GPU Acceleration**: For faster processing on NVIDIA GPUs
- [ ] **Web Interface**: Real-time dashboard for monitoring
- [ ] **Vehicle Classification**: Separate speed tracking by vehicle type
- [ ] **Average Speed per Lane**: Lane-specific speed monitoring
- [ ] **Export Data**: CSV/JSON export for traffic analysis
- [ ] **Automated Calibration**: Automatic perspective point detection
- [ ] **Multi-Camera Support**: Combine feeds from multiple angles

---

## 📝 License

This project is open-source and available under the MIT License.

---

## 🙏 Acknowledgments

- **Ultralytics** for the YOLOv26 implementation
- **OpenCV** for computer vision tools
- Contributors and testers of this project

---

## 📧 Contact

For questions, suggestions, or contributions:

- **GitHub**: [https://github.com/MahdiMashayekhi-AI]
- **Email**: [MahdiMashayekhi.AI@gmail.com]

---

## 🎯 Key Technical Highlights

### Speed Calculation Logic
```python
# Extract bottom-center point (contact point with road)
center_bottom = (center_x, ymax)

# Transform to bird's-eye view
transformed = perspectiveTransform(center_bottom, matrix)

# Calculate distance over time interval
distance = sqrt(dx² + dy²) * meters_per_pixel
time = frame_interval / fps
speed = (distance / time) * 3.6  # m/s to km/h
```

### Noise Reduction Strategy
1. **Position Filtering**: Use bottom-center (most stable point)
2. **Temporal Filtering**: Average over 15 speed readings
3. **Anomaly Rejection**: Discard speeds outside logical range
4. **Frame Interval**: Use 6-frame gap to reduce quantization noise

---

*Built with ❤️ for traffic analysis and computer vision research*