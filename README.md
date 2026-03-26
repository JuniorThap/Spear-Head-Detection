# RealSense YOLO Object Detection and Tracking System

A modular Python application for real-time object detection and 3D tracking using Intel RealSense cameras and YOLO deep learning models.

## Features

✅ **Real-time Object Detection** - Uses YOLO for fast, accurate object detection  
✅ **3D Position Tracking** - Tracks objects in 3D space using depth data  
✅ **Smooth Tracking** - Exponential moving average for stable tracking  
✅ **Multi-object Support** - Detects multiple object classes simultaneously  
✅ **Angle & Height Display** - Shows horizontal angle and vertical height offsets  
✅ **Dual View** - Side-by-side color and depth visualization  
✅ **Modular Design** - Clean separation of concerns for easy maintenance  

## Project Structure

```
├── main.py              # Main application entry point
├── config.py            # Configuration and constants
├── camera.py            # RealSense camera management
├── detection.py         # YOLO object detection
├── tracking.py          # Object tracking and state management
├── depth_utils.py       # Depth processing utilities
├── visualization.py     # Drawing and UI utilities
├── geometry_utils.py    # Geometry calculations
└── README.md            # This file
```

## Module Overview

### `main.py`
Main application that integrates all modules. Handles the main processing loop, frame capture, detection, tracking, and display.

### `config.py`
Central configuration file containing all constants and settings:
- Model parameters (path, confidence threshold)
- Camera settings (resolution, FPS)
- Tracking parameters (smoothing, hold frames)
- UI colors and display settings

### `camera.py`
RealSense camera wrapper with methods for:
- Camera initialization and configuration
- Frame capture and alignment
- Stream management

### `detection.py`
YOLO object detection wrapper:
- Model loading and inference
- Detection parsing and filtering
- Best target selection logic

### `tracking.py`
Object tracking with state management:
- Exponential moving average smoothing
- Lost object handling
- State persistence across frames

### `depth_utils.py`
Depth processing utilities:
- Median depth calculation in windows
- Pixel to 3D coordinate conversion
- Depth colormap generation

### `visualization.py`
Drawing and UI functions:
- Bounding box rendering
- Text with background
- Info panel display
- Split-screen view creation

### `geometry_utils.py`
Geometric calculations:
- Horizontal angle calculation
- Vertical height offset computation
- Camera FOV to real-world mapping

## Requirements

```bash
pip install pyrealsense2 --break-system-packages
pip install opencv-python --break-system-packages
pip install numpy --break-system-packages
pip install ultralytics --break-system-packages
```

## Configuration

Edit `config.py` to customize:

```python
# Model settings
MODEL_PATH = r"best.pt"          # Path to your YOLO model
CONF_THRES = 0.70                # Detection confidence threshold

# Camera settings
CAMERA_WIDTH = 640
CAMERA_HEIGHT = 480
CAMERA_FPS = 30

# Tracking parameters
SMOOTH_ALPHA = 0.25              # Smoothing factor (0-1)
HOLD_FRAMES = 8                  # Frames to hold track after loss
DEPTH_WIN = 5                    # Window size for depth median

# Display
FULLSCREEN = True                # Start in fullscreen mode
```

## Usage

1. **Place your YOLO model** (`best.pt`) in the project directory
2. **Connect your RealSense camera**
3. **Run the application**:

```bash
python main.py
```

### Controls

- **Q** or **ESC**: Quit application

## Display Information

The application shows:

### Left Panel (Color + Detections)
- Bounding boxes for all detected objects
- Class labels with confidence scores
- Distance to each object
- FPS counter
- Tracking status
- Horizontal angle offset (degrees)
- Vertical height offset (meters)
- 3D XYZ coordinates

### Right Panel (Depth Map)
- Colorized depth visualization
- Shows distance information visually
- Helps verify depth accuracy

## Tracking Indicators

- 🟢 **Green circle**: Object currently detected and tracking
- 🟡 **Yellow circle**: Object lost but track held (within hold frames)

## Object Classes

The system currently detects:
- **Fist** (Red)
- **Hand** (Green)
- **Spear** (Orange)

Add more classes by editing `COLORS` in `config.py`.

## How It Works

1. **Frame Capture**: RealSense camera captures aligned color and depth frames
2. **Object Detection**: YOLO model detects objects in the color frame
3. **Depth Measurement**: For each detection, depth is measured using median of surrounding pixels
4. **3D Positioning**: Pixel coordinates and depth are converted to real-world XYZ coordinates
5. **Tracking**: Exponential moving average smooths position across frames
6. **Visualization**: Results are drawn on both color and depth views

## Customization

### Add New Object Classes

1. Train your YOLO model with new classes
2. Add color mapping to `config.py`:
```python
COLORS = {
    "your_class": (B, G, R),  # BGR format
}
```

### Adjust Tracking Sensitivity

In `config.py`:
- Increase `SMOOTH_ALPHA` for more responsive tracking (less smooth)
- Decrease `SMOOTH_ALPHA` for smoother tracking (less responsive)
- Increase `HOLD_FRAMES` to keep tracks longer after loss

### Change Camera Parameters

Edit camera settings in `config.py` or create a custom `RealSenseCamera` instance in `main.py`.

## Troubleshooting

### No depth values showing
- Check that objects are within depth camera range (typically 0.1m - 10m)
- Increase `DEPTH_WIN` for larger median filter window
- Verify camera is properly connected and aligned

### Tracking is jittery
- Decrease `SMOOTH_ALPHA` for more smoothing
- Increase `DEPTH_WIN` for more stable depth readings
- Check for reflective surfaces interfering with depth

### Low FPS
- Reduce camera resolution in `config.py`
- Decrease `CONF_THRES` to reduce detections
- Use a smaller YOLO model (e.g., YOLOv8n instead of YOLOv8x)

### Model not loading
- Verify `MODEL_PATH` in `config.py` points to your `.pt` file
- Ensure the model is compatible with your ultralytics version

## Performance Tips

- Use YOLOv8n or YOLOv8s for faster inference
- Reduce camera resolution if real-time performance is critical
- Consider using CUDA-enabled GPU for faster YOLO inference
- Adjust `CONF_THRES` to filter out low-confidence detections

## License

This project uses:
- Intel RealSense SDK (Apache 2.0)
- Ultralytics YOLO (AGPL-3.0)
- OpenCV (Apache 2.0)

## Future Enhancements

Potential improvements:
- [ ] Multi-object tracking (track multiple spears)
- [ ] Recording and playback functionality
- [ ] Network streaming
- [ ] Calibration tool for camera parameters
- [ ] Distance-based alarm/notification system
- [ ] Export tracking data to CSV/JSON

## Contributing

To add new features:
1. Create a new module in a separate `.py` file
2. Import and integrate in `main.py`
3. Add configuration options to `config.py`
4. Update this README

## Contact & Support

For issues or questions, please check:
- RealSense documentation: https://dev.intelrealsense.com/
- Ultralytics YOLO: https://docs.ultralytics.com/