# Interactive 2D Image Registration

A Python tool for aligning two images by selecting corresponding points and applying homography. Once aligned, images can be blended using different modes: overlay, difference, or multiply. Ideal for defect analysis, image comparison, or registration tasks.

---

## Features

- Interactive point selection on two images
- Compute homography transformation
- Warp one image to align with another
- Blend images with `overlay`, `difference`, or `multiply` modes
- Save results (warped image, blended overlay, and homography matrix)
- Optional inversion of the mapping (warp scan → defect)

---

## Requirements

- Python 3.8+
- OpenCV (`opencv-python`)
- NumPy

Install dependencies via pip:

```bash
pip install opencv-python numpy

```

## Usage

```bash

python interactive_registration.py --defect <path_to_defect_image> --scan <path_to_scan_image> [options]

```

Arguments

<defect_image> : Path to the defect image (required)

<scan_image> : Path to the scan image (required)

--outdir : Output directory (default: out_interactive)

--blend : Blending mode (overlay, difference, multiply; default: overlay)

--alpha : Alpha blending factor (default: 0.5)

--invert : Invert mapping to warp scan → defect


## Steps

1- The program will open two windows sequentially:

   * Click 4 points on the defect image

   * Click the corresponding 4 points on the scan image

The script computes the homography, warps the image, blends them, and saves outputs in the specified folder.


## Output

* warped.png — Warped image aligned to the base image

* overlay.png — Blended overlay of the images

* H.npy — NumPy file containing the homography matrix


## Notes

* Ensure both images are clearly visible for point selection.

* Press ESC at any point to exit early from point selection.

* More than 4 points can be supported by modifying the script if desired.