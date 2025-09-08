import argparse, os, cv2, numpy as np
from pathlib import Path

# ----------------------------
# Image utilities
# ----------------------------
def read_rgb(path):
    """Reads an image from a path into RGB format."""
    img = cv2.imread(str(path), cv2.IMREAD_COLOR)
    if img is None:
        raise FileNotFoundError(f"Cannot read {path}")
    return cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

def warp_homo(src_rgb, H, dst_shape):
    """Warp an image using a homography."""
    h, w = dst_shape[:2]
    return cv2.warpPerspective(src_rgb, H, (w, h), flags=cv2.INTER_LINEAR)

def blend_images(img1, img2, mode="overlay", alpha=0.5):
    """Blend two aligned images with different modes."""
    if img1.shape != img2.shape:
        raise ValueError("Images must have the same shape to blend.")

    if mode == "overlay":
        return cv2.addWeighted(img1, 1 - alpha, img2, alpha, 0)
    elif mode == "difference":
        return cv2.absdiff(img1, img2)
    elif mode == "multiply":
        return cv2.multiply(img1, img2, scale=1.0/255.0)
    else:
        raise ValueError(f"Unknown blending mode: {mode}")

def visualize_points(img, pts, color=(255, 0, 0)):
    """Draw selected points on an image."""
    vis = img.copy()
    for (x, y) in pts.astype(int):
        cv2.circle(vis, (x, y), 6, color, -1, lineType=cv2.LINE_AA)
    return vis

# ----------------------------
# Interactive point selection
# ----------------------------
class PointCollector:
    def __init__(self, win_name, img, n_points=4):
        self.win_name = win_name
        self.img = img
        self.clone = img.copy()
        self.points = []
        self.n_points = n_points
        cv2.namedWindow(self.win_name)
        cv2.setMouseCallback(self.win_name, self.on_click)

    def on_click(self, event, x, y, flags, param):
        if event == cv2.EVENT_LBUTTONDOWN and len(self.points) < self.n_points:
            self.points.append((x, y))
            cv2.circle(self.clone, (x, y), 6, (0, 0, 255), -1)
            cv2.imshow(self.win_name, self.clone)

    def collect(self):
        print(f"[INFO] Please click {self.n_points} points on {self.win_name}")
        cv2.imshow(self.win_name, self.clone)
        while len(self.points) < self.n_points:
            if cv2.waitKey(1) & 0xFF == 27:  # ESC to exit
                break
        cv2.destroyWindow(self.win_name)
        return np.array(self.points, dtype=np.float32)

# ----------------------------
# Main function
# ----------------------------
def main(args):
    outdir = Path(args.outdir); outdir.mkdir(parents=True, exist_ok=True)

    # Load images
    img_def = read_rgb(args.defect)
    img_scan = read_rgb(args.scan)

    # Collect points interactively
    pts_defect = PointCollector("Defect image", cv2.cvtColor(img_def, cv2.COLOR_RGB2BGR)).collect()
    pts_scan = PointCollector("Scan image", cv2.cvtColor(img_scan, cv2.COLOR_RGB2BGR)).collect()

    if len(pts_defect) < 4 or len(pts_scan) < 4:
        print("[ERROR] Not enough points selected.")
        return

    # Compute homography (option to invert mapping)
    print("[INFO] Calculating transformation matrix...")
    if args.invert:
        H, mask = cv2.findHomography(pts_scan, pts_defect, cv2.RANSAC, 5.0)
        warped = warp_homo(img_scan, H, img_def.shape)
        base = img_def
    else:
        H, mask = cv2.findHomography(pts_defect, pts_scan, cv2.RANSAC, 5.0)
        warped = warp_homo(img_def, H, img_scan.shape)
        base = img_scan

    if H is None:
        print("[ERROR] Transformation could not be calculated.")
        return

    # Blending
    print(f"[INFO] Blending mode: {args.blend}")
    overlay = blend_images(base, warped, mode=args.blend, alpha=args.alpha)

    # Save outputs
    cv2.imwrite(str(outdir/"warped.png"), cv2.cvtColor(warped, cv2.COLOR_RGB2BGR))
    cv2.imwrite(str(outdir/"overlay.png"), cv2.cvtColor(overlay, cv2.COLOR_RGB2BGR))
    np.save(outdir/"H.npy", H)

    print(f"[DONE] Results saved in: {outdir}")
    print("Homography matrix (H):")
    print(H)

# ----------------------------
# Entry point
# ----------------------------
if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Interactive 2D image registration with homography.")
    p.add_argument("--defect", required=True, help="Path to the defect image.")
    p.add_argument("--scan", required=True, help="Path to the scan image.")
    p.add_argument("--outdir", default="out_interactive", help="Output directory.")
    p.add_argument("--alpha", type=float, default=0.5, help="Alpha blending factor.")
    p.add_argument("--blend", choices=["overlay", "difference", "multiply"], default="overlay", help="Blending mode.")
    p.add_argument("--invert", action="store_true", help="Invert mapping (warp scan → defect).")
    args = p.parse_args()
    main(args)
