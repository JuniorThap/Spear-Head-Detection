import pyrealsense2 as rs
import numpy as np
import cv2

pipeline = rs.pipeline()
config = rs.config()

config.enable_device_from_file("stairs.bag", repeat_playback=True)
config.enable_stream(rs.stream.depth)
config.enable_stream(rs.stream.color)

profile = pipeline.start(config)

depth_sensor = profile.get_device().first_depth_sensor()
depth_scale = depth_sensor.get_depth_scale()
print(f"Depth scale: {depth_scale} meters/unit")

# RealSense filters
decimation = rs.decimation_filter()
spatial = rs.spatial_filter()
temporal = rs.temporal_filter()
hole_filling = rs.hole_filling_filter()

decimation.set_option(rs.option.filter_magnitude, 2)
spatial.set_option(rs.option.filter_magnitude, 2)
spatial.set_option(rs.option.filter_smooth_alpha, 0.5)
spatial.set_option(rs.option.filter_smooth_delta, 20)
temporal.set_option(rs.option.filter_smooth_alpha, 0.4)
temporal.set_option(rs.option.filter_smooth_delta, 20)

playback = profile.get_device().as_playback()
playback.set_real_time(False)

def angle_cos(p0, p1, p2):
    d1 = (p0 - p1).astype(np.float32)
    d2 = (p2 - p1).astype(np.float32)
    denom = np.linalg.norm(d1) * np.linalg.norm(d2) + 1e-8
    return abs(np.dot(d1, d2) / denom)

try:
    while True:
        frames = pipeline.wait_for_frames()
        depth_frame = frames.get_depth_frame()
        if not depth_frame:
            continue

        # -----------------------------
        # RealSense depth filtering
        # -----------------------------
        depth_frame = decimation.process(depth_frame)
        depth_frame = spatial.process(depth_frame)
        depth_frame = temporal.process(depth_frame)
        depth_frame = hole_filling.process(depth_frame)

        depth_raw = np.asanyarray(depth_frame.get_data()).astype(np.float32)
        depth_m = depth_raw * depth_scale

        # For display
        depth_vis = cv2.normalize(depth_m, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
        display = cv2.cvtColor(depth_vis, cv2.COLOR_GRAY2BGR)

        # -----------------------------
        # Depth segmentation
        # Detect objects within a depth band
        # Tune these depending on your scene
        # -----------------------------
        min_depth = 0.3
        max_depth = 2.0

        mask = ((depth_m >= min_depth) & (depth_m <= max_depth)).astype(np.uint8) * 255

        # Remove invalid/noisy regions
        kernel = np.ones((5, 5), np.uint8)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)

        # Optional: blur mask a little
        mask = cv2.GaussianBlur(mask, (5, 5), 0)
        _, mask = cv2.threshold(mask, 127, 255, cv2.THRESH_BINARY)

        # -----------------------------
        # Find contours
        # -----------------------------
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        for cnt in contours:
            area = cv2.contourArea(cnt)
            if area < 2000:
                continue

            peri = cv2.arcLength(cnt, True)
            approx = cv2.approxPolyDP(cnt, 0.03 * peri, True)

            # Keep rectangles / quadrilaterals
            if len(approx) == 4 and cv2.isContourConvex(approx):
                pts = approx.reshape(-1, 2)

                # Check corner angles are roughly 90 deg
                max_cos = 0
                for i in range(4):
                    p0 = pts[i]
                    p1 = pts[(i + 1) % 4]
                    p2 = pts[(i + 2) % 4]
                    max_cos = max(max_cos, angle_cos(p0, p1, p2))

                # smaller max_cos => angles closer to 90 deg
                if max_cos < 0.3:
                    # Draw contour
                    cv2.drawContours(display, [approx], -1, (0, 255, 0), 2)

                    # Bounding box
                    x, y, w, h = cv2.boundingRect(approx)
                    cv2.rectangle(display, (x, y), (x + w, y + h), (255, 255, 255), 2)

                    # Label
                    cx, cy = x + w // 2, y + h // 2
                    z = depth_m[cy, cx] if 0 <= cy < depth_m.shape[0] and 0 <= cx < depth_m.shape[1] else 0
                    cv2.putText(
                        display,
                        f"rect {z:.2f} m",
                        (x, max(y - 10, 20)),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.6,
                        (0, 255, 0),
                        2
                    )

                    # Draw corners
                    for px, py in pts:
                        cv2.circle(display, (int(px), int(py)), 5, (0, 0, 255), -1)

        cv2.imshow("Depth", depth_vis)
        cv2.imshow("Mask", mask)
        cv2.imshow("Rectangle Detection", display)

        key = cv2.waitKey(1)
        if key == 27 or key == ord("q"):
            break

finally:
    pipeline.stop()
    cv2.destroyAllWindows()