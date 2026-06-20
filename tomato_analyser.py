import cv2
import numpy as np
import os
try:
    from skimage.feature import local_binary_pattern
    skimage_available = True
except ImportError:
    skimage_available = False

class TomatoAnalyser:
    def __init__(self):
        pass

    def analyze(self, image_path_or_array):
        """
        Analyze a tomato image and return features, scores, visual debug images, and good/bad decision.
        """
        # Load image
        if isinstance(image_path_or_array, str):
            if not os.path.exists(image_path_or_array):
                raise FileNotFoundError(f"Image not found at {image_path_or_array}")
            img_bgr = cv2.imread(image_path_or_array)
        else:
            img_bgr = image_path_or_array.copy()

        if img_bgr is None:
            raise ValueError("Invalid image input.")

        # Resize to standard size for consistency (e.g., 400x400)
        img_bgr = cv2.resize(img_bgr, (400, 400))
        img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
        img_gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
        img_hsv = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HSV)

        # -------------------------------------------------------------
        # 1. COLOR ANALYSIS (RGB/HSV)
        # -------------------------------------------------------------
        # Define ranges for Red, Green, Yellow in HSV
        # Red spans 0-10 and 170-180 in OpenCV Hue
        lower_red1 = np.array([0, 70, 50])
        upper_red1 = np.array([10, 255, 255])
        lower_red2 = np.array([170, 70, 50])
        upper_red2 = np.array([180, 255, 255])

        lower_green = np.array([35, 40, 40])
        upper_green = np.array([85, 255, 255])

        lower_yellow = np.array([11, 50, 50])
        upper_yellow = np.array([34, 255, 255])

        # Create masks
        mask_red1 = cv2.inRange(img_hsv, lower_red1, upper_red1)
        mask_red2 = cv2.inRange(img_hsv, lower_red2, upper_red2)
        mask_red = cv2.bitwise_or(mask_red1, mask_red2)
        mask_green = cv2.inRange(img_hsv, lower_green, upper_green)
        mask_yellow = cv2.inRange(img_hsv, lower_yellow, upper_yellow)

        # Total pixels in image
        total_pixels = 400 * 400
        
        # Calculate percentages
        pct_red = (np.sum(mask_red > 0) / total_pixels) * 100
        pct_green = (np.sum(mask_green > 0) / total_pixels) * 100
        pct_yellow = (np.sum(mask_yellow > 0) / total_pixels) * 100
        pct_other = 100 - (pct_red + pct_green + pct_yellow)

        # Determine ripeness category
        if pct_red > 50:
            ripeness_class = "Red (Fully Ripe)"
            ripeness_score = 20
        elif pct_red > 20:
            ripeness_class = "Pink / Light Red"
            ripeness_score = 18
        elif pct_yellow > 30:
            ripeness_class = "Turning / Breaker"
            ripeness_score = 15
        elif pct_green > 40:
            ripeness_class = "Green (Unripe)"
            ripeness_score = 10
        else:
            ripeness_class = "Undetermined (Mixed)"
            ripeness_score = 12

        # -------------------------------------------------------------
        # 2. SIZE ANALYSIS (Contour & Geometry)
        # -------------------------------------------------------------
        # Segment tomato from background
        # Create a combined mask of all tomato-like colors
        tomato_mask = cv2.bitwise_or(mask_red, mask_yellow)
        tomato_mask = cv2.bitwise_or(tomato_mask, mask_green)
        
        # Apply morphological operations to clean mask
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        tomato_mask = cv2.morphologyEx(tomato_mask, cv2.MORPH_CLOSE, kernel)
        tomato_mask = cv2.morphologyEx(tomato_mask, cv2.MORPH_OPEN, kernel)

        # Find contours
        contours, _ = cv2.findContours(tomato_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        size_pixels = 0
        width = 0
        height = 0
        aspect_ratio = 1.0
        contour_img = img_rgb.copy()

        if contours:
            # Assume largest contour is the tomato
            c = max(contours, key=cv2.contourArea)
            size_pixels = cv2.contourArea(c)
            x, y, w, h = cv2.boundingRect(c)
            width = w
            height = h
            aspect_ratio = float(w) / h if h != 0 else 1.0
            
            # Draw bounding box and contours for debug view
            cv2.drawContours(contour_img, [c], -1, (0, 255, 0), 2)
            cv2.rectangle(contour_img, (x, y), (x + w, y + h), (255, 0, 0), 2)
            cv2.putText(contour_img, f"Size: {int(size_pixels)}px", (x, y - 10), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        else:
            # Fallback if segmentation fails (use center crop dimensions)
            size_pixels = 25000 
            width, height = 150, 150
            aspect_ratio = 1.0

        # Size Scoring (optimal size is in the range 20,000 to 45,000 pixels)
        # Penalize if it's too small or too large
        if 18000 <= size_pixels <= 50000:
            size_score = 15
            size_class = "Standard"
        elif size_pixels < 18000:
            # Penalize undersized
            size_score = max(5, int(15 * (size_pixels / 18000)))
            size_class = "Undersized"
        else:
            # Oversized
            size_score = 12
            size_class = "Oversized"

        # -------------------------------------------------------------
        # 3. TEXTURE ANALYSIS (LBP & Gray level distribution)
        # -------------------------------------------------------------
        lbp_img = np.zeros_like(img_gray)
        roughness_val = 0.0

        if skimage_available:
            # Local Binary Pattern parameters
            radius = 3
            n_points = 24
            lbp_img = local_binary_pattern(img_gray, n_points, radius, method='uniform')
            # Calculate standard deviation of LBP - represents uniformity/texture roughness
            roughness_val = np.std(lbp_img)
            # Normalize to debug image viewable by OpenCV/Streamlit
            lbp_display = cv2.normalize(lbp_img, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
        else:
            # Fallback texture analysis: Sobel variance
            sobelx = cv2.Sobel(img_gray, cv2.CV_64F, 1, 0, ksize=3)
            sobely = cv2.Sobel(img_gray, cv2.CV_64F, 0, 1, ksize=3)
            sobel_mag = cv2.magnitude(sobelx, sobely)
            roughness_val = np.std(sobel_mag)
            lbp_display = cv2.normalize(sobel_mag, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)

        # Texture scoring: smoother surface = higher score
        # roughness_val ranges usually from 2 to 10 for LBP, lower is smoother
        if roughness_val < 4.5:
            texture_score = 15
            texture_class = "Smooth / Premium"
        elif roughness_val < 7.0:
            texture_score = 12
            texture_class = "Normal"
        else:
            texture_score = 7
            texture_class = "Rough / Dull"

        # -------------------------------------------------------------
        # 4. HEALTH, DISEASES, DEFECTS DETECTIONS
        # -------------------------------------------------------------
        # Detect spots/bruises: dark regions inside the tomato color mask
        # We look at regions inside tomato that are dark or have high color variance
        gray_masked = cv2.bitwise_and(img_gray, img_gray, mask=tomato_mask)
        
        # Calculate standard deviation of intensities within tomato mask
        mean_intensity = cv2.mean(img_gray, mask=tomato_mask)[0]
        
        # Black spots detection: threshold gray image below mean/2 inside mask
        spot_threshold = int(mean_intensity * 0.55)
        _, spot_mask = cv2.threshold(gray_masked, spot_threshold, 255, cv2.THRESH_BINARY_INV)
        spot_mask = cv2.bitwise_and(spot_mask, tomato_mask) # keep only inside tomato
        
        # Remove small noise from spot mask
        spot_mask = cv2.morphologyEx(spot_mask, cv2.MORPH_OPEN, np.ones((3,3), np.uint8))
        spot_area = np.sum(spot_mask > 0)
        spot_percentage = (spot_area / max(1, size_pixels)) * 100

        # Health Scoring (based on spot percentage)
        if spot_percentage < 1.0:
            health_score = 20
            health_class = "Healthy"
            defect_score = 5
            defect_class = "No Defects"
        elif spot_percentage < 3.5:
            health_score = 14
            health_class = "Minor Spots"
            defect_score = 4
            defect_class = "Light Bruise"
        else:
            health_score = 6
            health_class = "Diseased / Rotten"
            defect_score = 1
            defect_class = "Deep Spots / Cracks"

        # Color Scoring (max 25):
        # Good red color gets full score
        color_score = int(25 * (pct_red / max(1, pct_red + pct_green + pct_yellow)))
        color_score = max(5, min(25, color_score + 10)) # add base offset

        # -------------------------------------------------------------
        # 5. OVERALL SCORE & BASKET SELECTION
        # -------------------------------------------------------------
        total_score = color_score + texture_score + size_score + ripeness_score + health_score + defect_score
        decision = "Good (Basket A)" if total_score >= 80 else "Bad (Basket B)"

        # Prepare visual overlays
        color_ranges_img = img_rgb.copy()
        # Highlight Red pixels in red overlay, green in green, yellow in yellow
        color_overlay = np.zeros_like(img_rgb)
        color_overlay[mask_red > 0] = [230, 50, 50]
        color_overlay[mask_green > 0] = [50, 200, 50]
        color_overlay[mask_yellow > 0] = [230, 220, 50]
        color_ranges_img = cv2.addWeighted(color_ranges_img, 0.6, color_overlay, 0.4, 0)

        # Defect visual display
        defect_display = img_rgb.copy()
        defect_overlay = np.zeros_like(img_rgb)
        defect_overlay[spot_mask > 0] = [255, 0, 0] # Highlight defects in bright blue
        defect_display = cv2.addWeighted(defect_display, 0.7, defect_overlay, 0.3, 0)

        results = {
            "metrics": {
                "color": {
                    "red_pct": pct_red,
                    "green_pct": pct_green,
                    "yellow_pct": pct_yellow,
                    "ripeness_class": ripeness_class,
                    "score": color_score,
                },
                "size": {
                    "contour_area_px": size_pixels,
                    "width": width,
                    "height": height,
                    "aspect_ratio": aspect_ratio,
                    "size_class": size_class,
                    "score": size_score,
                },
                "texture": {
                    "roughness_index": roughness_val,
                    "texture_class": texture_class,
                    "score": texture_score,
                },
                "ripeness": {
                    "class": ripeness_class,
                    "score": ripeness_score,
                },
                "health": {
                    "class": health_class,
                    "spot_pct": spot_percentage,
                    "score": health_score,
                },
                "defects": {
                    "class": defect_class,
                    "score": defect_score,
                }
            },
            "total_score": total_score,
            "decision": decision,
            "images": {
                "original": img_rgb,
                "color_split": color_ranges_img,
                "contours": contour_img,
                "texture_lbp": lbp_display,
                "defects": defect_display
            }
        }
        return results
