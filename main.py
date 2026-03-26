"""
RealSense YOLO Object Detection and Tracking System
Main application entry point
"""
import numpy as np
import cv2
import time

from config import (
    WIN_NAME, FULLSCREEN, TRACKING_COLOR, HOLDING_COLOR
)
from camera import RealSenseCamera
from detection import ObjectDetector
from depth_utils import get_depth_median, pixel_to_xyz, create_depth_colormap
from tracking import ObjectTracker
from visualization import (
    draw_detection_box, draw_tracking_indicator, 
    draw_info_panel, create_split_view
)
from geometry_utils import calculate_offsets


class DepthProcessor:
    """Helper class to make depth processing accessible"""
    @staticmethod
    def get_depth_median(depth_frame, cx, cy):
        return get_depth_median(depth_frame, cx, cy)


def setup_window():
    """Initialize OpenCV display window"""
    cv2.namedWindow(WIN_NAME, cv2.WINDOW_NORMAL)
    if FULLSCREEN:
        cv2.setWindowProperty(WIN_NAME, cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)


def process_frame(
    color_img, 
    depth_frame, 
    detector, 
    tracker, 
    depth_processor
):
    """
    Process a single frame: detect objects and update tracking
    
    Args:
        color_img: Color image (numpy array)
        depth_frame: RealSense depth frame
        detector: ObjectDetector instance
        tracker: ObjectTracker instance
        depth_processor: DepthProcessor instance
    
    Returns:
        Processed image with annotations
    """
    img = color_img.copy()
    img_h, img_w = img.shape[:2]
    
    # Run detection
    results = detector.detect(color_img)
    detections = detector.parse_detections(results, depth_frame, depth_processor)
    
    # Draw all detections
    for det in detections:
        x1, y1, x2, y2 = det["bbox"]
        cx, cy = det["center"]
        
        # Create label
        if det["depth"] is None:
            label = f"{det['class_name'].upper()} {det['confidence']*100:.0f}% | -- m"
        else:
            label = f"{det['class_name'].upper()} {det['confidence']*100:.0f}% | {det['depth']:.2f} m"
        
        # Draw detection
        draw_detection_box(
            img, x1, y1, x2, y2, 
            label, det["color"], det["confidence"]
        )

    # Find and track best spear
    best_spear = detector.find_best_spear(detections)
    
    if best_spear is not None:
        cx, cy = best_spear["center"]
        depth_m = best_spear["depth"]
        conf = best_spear["confidence"]
        
        # Calculate angle and height offsets
        h_angle = 0.0
        v_height = 0.0
        if depth_m is not None:
            h_angle, v_height = calculate_offsets(cx, cy, img_w, img_h, depth_m)
        
        # Get 3D coordinates
        xyz = None
        if depth_m is not None:
            xyz = pixel_to_xyz(depth_frame, cx, cy, depth_m)
        
        # Update tracker
        tracker.update_found(cx, cy, depth_m, xyz, conf, h_angle, v_height)
    else:
        tracker.update_lost()
    
    # Draw tracking indicator
    if tracker.is_tracking():
        state_color = TRACKING_COLOR if tracker.found_this_frame else HOLDING_COLOR
        draw_tracking_indicator(img, tracker.cx, tracker.cy, tracker.found_this_frame, state_color)
    
    return img


def main():
    """Main application loop"""
    # Initialize components
    camera = RealSenseCamera()
    detector = ObjectDetector()
    tracker = ObjectTracker("spear")
    depth_processor = DepthProcessor()
    
    # Start camera
    camera.start()
    
    # Setup display
    setup_window()
    
    # FPS tracking
    prev_time = 0.0
    
    print("\n=== Controls ===")
    print("Q or ESC: Quit")
    print("===============\n")
    
    try:
        while True:
            # Get frames
            depth_frame, color_frame = camera.get_frames()
            if depth_frame is None or color_frame is None:
                continue
            
            # Convert color frame to numpy array
            color_img = np.asanyarray(color_frame.get_data())
            
            # Calculate FPS
            now = time.time()
            fps = 1.0 / (now - prev_time) if prev_time > 0 else 0.0
            prev_time = now
            
            # Process frame with detections and tracking
            processed_img = process_frame(
                color_img, 
                depth_frame, 
                detector, 
                tracker, 
                depth_processor
            )
            
            # Create depth colormap with actual depth range calculation
            depth_colormap, actual_min_depth, actual_max_depth = create_depth_colormap(depth_frame)
            
            # Get depth at center of frame for crosshair display
            h, w = color_img.shape[:2]
            center_x, center_y = w // 2, h // 2
            center_depth = get_depth_median(depth_frame, center_x, center_y)
            
            # Draw info panel on processed image
            draw_info_panel(processed_img, fps, tracker.get_state())
            
            # Create split view: color+detections on left, depth on right with scale
            # Use actual calculated depth range from the scene
            display_img = create_split_view(
                processed_img, 
                depth_colormap, 
                center_depth=center_depth,
                depth_range=(actual_min_depth, actual_max_depth)
            )
            
            # Display
            cv2.imshow(WIN_NAME, display_img)
            
            # Handle keyboard input
            key = cv2.waitKey(1) & 0xFF
            if key == ord("q") or key == 27:  # Q or ESC
                break
    
    except KeyboardInterrupt:
        print("\nInterrupted by user")
    
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        camera.stop()
        cv2.destroyAllWindows()
        print("Shutdown complete")


if __name__ == "__main__":
    main()