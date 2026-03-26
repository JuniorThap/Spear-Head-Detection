# Depth Scale and Measurement Guide

## Understanding the Depth Visualization

### Automatic Depth Range Calculation

The system **automatically calculates** the depth range based on the actual scene:
- **Minimum depth**: 5th percentile of valid depth values in the current frame
- **Maximum depth**: 95th percentile of valid depth values in the current frame
- This ensures optimal color contrast for whatever objects are visible

### Color-to-Distance Mapping

The depth map uses a color gradient that adapts to your scene. The scale shows the **actual measured range**:

```
CLOSEST OBJECT         ████████  Blue → Cyan
(auto-detected min)    ▓▓▓▓▓▓▓▓
MEDIUM RANGE           ████████  Cyan → Green → Yellow  
(middle of range)      ▓▓▓▓▓▓▓▓
FARTHEST OBJECT        ████████  Yellow → Red
(auto-detected max)    
```

### Example Scenarios:

**Close-up work (e.g., desktop objects):**
- Auto-detected range: 0.3m - 1.5m
- Blue = 0.3m, Red = 1.5m

**Room scanning:**
- Auto-detected range: 1.0m - 5.0m  
- Blue = 1.0m, Red = 5.0m

**Long range (e.g., hallway):**
- Auto-detected range: 2.0m - 8.0m
- Blue = 2.0m, Red = 8.0m

### Distance Color Guide (Relative to Scene):

The colors represent **relative distances within the current scene**:

| Color | Position in Range | Meaning |
|-------|------------------|---------|
| 🔵 **Deep Blue** | 0% - 25% | Closest objects in scene |
| 🔵 **Blue-Cyan** | 25% - 50% | Near-medium range |
| 🟢 **Green-Yellow** | 50% - 75% | Medium-far range |
| 🔴 **Yellow-Red** | 75% - 100% | Farthest objects in scene |
| ⚫ **Black** | N/A | Invalid/no data (< 0.05m) |

**Important**: The actual meter values for each color change based on what's in the scene. Check the depth scale legend on the right side to see the current range in meters.

## Display Elements

### 1. Depth Scale Legend (Right side of depth view)
```
DEPTH
┌──┐ 0.8m  ← Actual minimum (closest object detected)
│▓▓│
│▓▓│
│▒▒│
│▒▒│ 2.5m  ← Middle of actual range
│░░│
│░░│
└──┘ 4.2m  ← Actual maximum (farthest object detected)
```

**Note**: These values update in real-time based on what's in the camera's view! The scale always shows the **actual measured range** from the current scene, using the 5th and 95th percentiles to ignore outliers.

### 2. Center Crosshair
- **Yellow crosshair (+)** marks the center of the depth frame
- **Distance label** appears below crosshair showing exact depth at center
- Example: `2.45m` means center point is 2.45 meters away

### 3. Object Center Labels
- **Green labels** appear at each detected object's center
- Shows precise distance measurement for that object
- Example: `1.23m` on a detected hand

### 4. Bounding Box Labels
- Appear above each detected object
- Format: `CLASSNAME XX% | X.XXm`
- Example: `SPEAR 85% | 3.42m`

## How to Use This Information

### For Calibration:
1. Place an object at a known distance (e.g., use a measuring tape)
2. Check the depth reading at the crosshair or on the object
3. Verify accuracy and adjust `MIN_VALID_DEPTH`/`MAX_VALID_DEPTH` if needed

### For Object Detection:
- Objects closer than `MIN_VALID_DEPTH` (default 0.05m/5cm) are ignored
- Objects farther than `MAX_VALID_DEPTH` (default 10m) may be unreliable
- Green depth labels on objects are the most accurate measurements

### For Tracking:
- The spear tracking info panel shows:
  - **Confidence**: Detection confidence (0-1)
  - **Depth**: Distance in meters
  - **H-Angle**: Horizontal angle offset from center (±degrees)
  - **V-Height**: Vertical height offset from camera (±meters)
  - **XYZ**: 3D coordinates in camera space

## Troubleshooting Depth Issues

### Black spots in depth map?
- Caused by reflective surfaces, transparent objects, or distance limits
- Try adjusting lighting or object position

### Incorrect depth readings?
- Check for infrared interference (sunlight, other IR sources)
- Increase `DEPTH_WIN` for more stable readings (trades accuracy for stability)
- Ensure objects are within 0.1m - 10m range

### Noisy depth at object edges?
- Normal behavior - depth cameras have lower resolution than color
- The median filter (`DEPTH_WIN`) helps smooth these readings

## Understanding Automatic Depth Range

### How It Works

The system automatically adapts to your scene:

1. **Captures a frame** from the depth camera
2. **Filters valid depths** (> 0.05m)
3. **Calculates percentiles**:
   - Minimum = 5th percentile (ignores closest 5% outliers)
   - Maximum = 95th percentile (ignores farthest 5% outliers)
4. **Maps colors** from Blue (min) to Red (max)

### Benefits

- **Optimal contrast**: Always uses full color range for visible objects
- **Noise reduction**: Ignores outlier pixels from reflections or errors
- **Adaptive**: Works well in any environment (desktop, room, outdoor)
- **Real-time**: Updates every frame as objects move

### Manual Override (Advanced)

If you need a fixed depth range, you can modify `depth_utils.py`:

```python
# In main.py, before calling create_depth_colormap:
depth_colormap, actual_min, actual_max = create_depth_colormap(
    depth_frame, 
    min_depth=0.5,  # Force 0.5m minimum
    max_depth=3.0   # Force 3.0m maximum
)
```

This is useful for:
- Comparing multiple scenes with consistent colors
- Focusing on a specific distance range
- Recording videos where colors should stay constant

## Visual Example of Screen Layout

```
┌────────────────────────────┬────────────────────────────┬──┐
│  COLOR + DETECTIONS        │  DEPTH MAP                 │ D│
│                            │                            │ E│
│  FPS: 30.0                 │         (+)  2.45m        │ P│
│  SPEAR | conf 0.85 | ...   │                            │ T│
│  H-Angle: +15.3°           │                            │ H│
│  V-Height: +0.45m          │                            │  │
│  XYZ: (0.5, 0.45, 2.3) m   │                            │ S│
│                            │                            │ C│
│    ┌──────────┐            │    [depth visualization]   │ A│
│    │  SPEAR   │ 3.42m      │                            │ L│
│    │    85%   │            │                            │ E│
│    └──────────┘            │                            │  │
│         (x)  3.42m         │                            │ L│
│                            │                            │ E│
│                            │                            │ G│
│                            │                            │ E│
│                            │                            │ N│
│                            │                            │ D│
└────────────────────────────┴────────────────────────────┴──┘
```

Legend:
- `(+)` = Center crosshair with depth
- `(x)` = Object center with green depth label
- `DEPTH SCALE LEGEND` = Vertical color bar on right

## Tips for Best Results

1. **Lighting**: Depth cameras work in any light (they use infrared)
2. **Surfaces**: Avoid shiny, transparent, or very dark surfaces
3. **Range**: Keep objects within 0.1m - 10m for best results
4. **Calibration**: The center crosshair is perfect for quick distance checks
5. **Movement**: Smooth tracking uses exponential averaging, so fast movements lag slightly