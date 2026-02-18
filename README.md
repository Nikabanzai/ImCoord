# Image Coordinate Picker
A lightweight Python tool using the `Pillow` library that allows users to draw rectangles on images to retrieve (x, y) pixel coordinates.

## Versions and Capabilities

`imagetool.py` has only rectangular shape capability.
`imagetoolwithpointspicker.py` has rectangular and point coordinate capability.

## Requirements

```bash
pip install pillow

```

> **Note:** Python usually ships with `tkinter` pre-installed. If you encounter an error regarding `tkinter`, please ensure your Python installation included the "tcl/tk and IDLE" option, or install it via your OS package manager (e.g., `sudo apt-get install python3-tk` on Linux).

## Quick Guide

1. Run the Python script from any location on your computer.
2. A file selection window will appear; select your target image.
3. The image will open in the labeling interface.
4. A `.json` file containing coordinates and a labeled `.png` image can be saved automatically.
5. All rectangles will have a unique number identifier which is the same in `.json` file. 

## User Guide & Controls

* **Left Click & Drag:** Draw a new rectangle.
* **Left Click & Drag (Existing Box):** Move/reposition an existing rectangle.
* **Middle Mouse Button (Click & Hold):** Pan/navigate around the image (useful for high-res images).
* **Right Click:** Delete the rectangle under the cursor.

*Note: There is no resize functionality. If a box size is incorrect, simply right-click to delete it and redraw.*
*Save tool saves the image with the markers. It does NOT override the image, saves attaching "_labaled" suffix.*

## License

No license involved.
Developed by **Muhammed Ali Kul** to speed up coordinate gathering for the **Inspectrone** drone software, with the assistance of Gemini.

## Example Images
A python code necessitating only pillow package allowing to draw rectangles on images to retrieve the (x,y) pixel coordinates.
![image.png](./image.png)
![image-1.png](./image-1.png)
