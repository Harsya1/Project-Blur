# Project Blur: Hand Gesture-Controlled Screen Blurring

Project Blur is an interactive Python application that utilizes **MediaPipe** and **OpenCV** to track hands in real-time, detect a **peace sign** gesture, and apply a premium, smooth glassmorphic blur to the camera feed upon detection.

The application features a futuristic, semi-transparent Heads-Up Display (HUD) showing detailed telemetry, including real-time FPS, individual finger status, and custom-styled targeting reticles.

---

## Features

- ✌️ **Peace Sign Gesture Recognition**: Fully rotation-invariant gesture classification. Works whether your hand is upright, horizontal, or tilted.
- 🌫️ **Smooth Blur Transitions**: Cinematic fade-in and fade-out transition using linear interpolation on a dynamic Gaussian blur filter.
- 🖥️ **Premium Glassmorphic HUD**: A high-tech HUD that overlays real-time information (e.g. system status, tracking status, exact finger states).
- 🎯 **Targeting Reticle & Custom Skeleton**: Styled bounding boxes and joint trackers that glow green when the peace sign is active and cyan when scanning.
- ⚡ **Optimized Performance**: Multi-threaded framework defaults and frame flipping for an intuitive mirror view.

---

## Installation

### Prerequisites
- Python 3.8 or higher
- A working webcam

### Steps

1. **Clone or Open this workspace**:
   Navigate to the directory:
   ```bash
   cd d:\ProjectBlur
   ```

2. **Initialize a virtual environment**:
   ```bash
   python -m venv venv
   ```

3. **Activate the virtual environment**:
   - **Windows (PowerShell)**:
     ```powershell
     .\venv\Scripts\Activate.ps1
     ```
   - **Windows (CMD)**:
     ```cmd
     .\venv\Scripts\activate.bat
     ```
   - **macOS / Linux**:
     ```bash
     source venv/bin/activate
     ```

4. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

---

## Running the Application

Ensure your webcam is connected, then execute:
```bash
python app.py
```

### Controls
* **`d`**: Toggle the HUD overlay and hand skeleton graphics for a clean view.
* **`q`** or **`ESC`**: Exit the application.

---

## Technical Details

### 1. Rotation-Invariant Gesture Detection Heuristic
Traditional gesture detectors rely on absolute coordinates (e.g., checking if the tip coordinates $y_{\text{tip}} < y_{\text{pip}}$). These break down if the hand is tilted or horizontal. 

Project Blur resolves this by using **scale-invariant and orientation-independent Euclidean distance ratios**:
* **Palm Scale ($S$)**: Distance between the Wrist (landmark `0`) and Middle Finger MCP (landmark `9`). This represents the physical scale of the hand relative to the camera distance.
* **Finger Extension Status**: A finger is considered extended if the distance between its Tip and MCP is greater than its PIP to MCP distance:
  $$\text{distance}(\text{Tip}, \text{MCP}) > \text{distance}(\text{PIP}, \text{MCP})$$
* **Thumb Extension Status**: The thumb is considered extended if the ratio between the distance of the Thumb Tip (`4`) to the Index MCP (`5`) and the Palm Scale ($S$) is greater than `0.95`.
* **Peace Sign Combination**: 
  - Index & Middle: **Extended**
  - Ring & Pinky: **Folded**
  - Thumb: **Folded** (resting near the palm)

### 2. Smooth Focus Transition
To prevent abrupt changes, a state variable `blur_intensity` ($0.0 \to 1.0$) interpolates towards the target state:
$$\text{blur\_intensity}_{\text{new}} = \text{blur\_intensity}_{\text{old}} \pm 0.08$$

The Gaussian blur kernel size $K$ is calculated dynamically from this intensity:
$$K = 2 \times \text{int}(\text{blur\_intensity} \times 24) + 3$$
This smoothly adjusts $K$ between $3$ and $51$, generating an elegant, fluid depth-of-field transition.
