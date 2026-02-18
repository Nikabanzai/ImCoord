
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk, ImageDraw, ImageFont
import json
import os

class LabelTool:
    def __init__(self, root):
        self.root = root
        self.root.title("Inspector Gadget - Labeling Tool v5 (PNG Support)")
        self.root.geometry("1200x800")

        # --- Top Control Panel ---
        self.panel = tk.Frame(root)
        self.panel.pack(side="top", fill="x", padx=5, pady=5)
        
        self.btn_save_img = tk.Button(self.panel, text="💾 Save Labeled PNG", command=self.export_image, bg="#dddddd")
        self.btn_save_img.pack(side="left")
        
        self.lbl_info = tk.Label(self.panel, text="Middle Click (Wheel) to Pan | Right Click to Delete")
        self.lbl_info.pack(side="right")

        # --- Load Image ---
        self.file_path = filedialog.askopenfilename(
            title="Select Image", 
            filetypes=[("Images", "*.jpg *.png *.jpeg")]
        )
        if not self.file_path:
            root.destroy()
            return

        # Prepare filenames
        base_name = os.path.splitext(self.file_path)[0]
        self.json_path = base_name + ".json"
        # CHANGED: Now saves as .png to keep transparency
        self.export_path = base_name + "_labeled.png"
        
        self.original_image = Image.open(self.file_path)
        self.tk_image = ImageTk.PhotoImage(self.original_image)

        # --- Canvas & Scrollbars ---
        self.frame = tk.Frame(root)
        self.frame.pack(fill="both", expand=True)

        self.v_scroll = tk.Scrollbar(self.frame, orient="vertical")
        self.h_scroll = tk.Scrollbar(self.frame, orient="horizontal")

        self.canvas = tk.Canvas(
            self.frame, 
            cursor="cross",
            yscrollcommand=self.v_scroll.set, 
            xscrollcommand=self.h_scroll.set,
            scrollregion=(0, 0, self.tk_image.width(), self.tk_image.height())
        )

        self.v_scroll.config(command=self.canvas.yview)
        self.h_scroll.config(command=self.canvas.xview)
        
        self.canvas.grid(row=0, column=0, sticky="nsew")
        self.v_scroll.grid(row=0, column=1, sticky="ns")
        self.h_scroll.grid(row=1, column=0, sticky="ew")
        
        self.frame.grid_rowconfigure(0, weight=1)
        self.frame.grid_columnconfigure(0, weight=1)

        self.canvas.create_image(0, 0, image=self.tk_image, anchor="nw")

        # --- State Variables ---
        self.rectangles = {}    
        self.text_ids = {}      
        
        self.current_rect_id = None
        self.start_x = 0
        self.start_y = 0
        self.drag_mode = None  
        self.selected_item = None

        self.load_existing_labels()

        # --- Bindings ---
        self.canvas.bind("<ButtonPress-1>", self.on_left_down)
        self.canvas.bind("<B1-Motion>", self.on_mouse_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_left_release)
        self.canvas.bind("<ButtonPress-3>", self.on_right_click)
        
        # Middle Click (Wheel)
        self.canvas.bind("<ButtonPress-2>", self.start_pan)
        self.canvas.bind("<B2-Motion>", self.pan)
        # Backup binding for mice that map wheel to button 3
        # self.canvas.bind("<ButtonPress-3>", self.start_pan) 

        print(f"JSON Target: {self.json_path}")
        print(f"Export Target: {self.export_path}")

    # --- Panning Logic ---
    def start_pan(self, event):
        self.canvas.scan_mark(event.x, event.y)

    def pan(self, event):
        self.canvas.scan_dragto(event.x, event.y, gain=1)

    # --- Labeling Logic ---
    def create_label_text(self, rect_id, x2, y1):
        text_id = self.canvas.create_text(
            x2 + 5, y1 - 10, 
            text=str(rect_id), 
            fill="blue", 
            font=("Arial", 12, "bold")
        )
        self.text_ids[rect_id] = text_id

    def load_existing_labels(self):
        if os.path.exists(self.json_path):
            try:
                with open(self.json_path, 'r') as f:
                    data = json.load(f)
                    for item in data:
                        coords = item['coordinates']
                        rect_id = self.canvas.create_rectangle(
                            coords[0], coords[1], coords[2], coords[3],
                            outline="red", width=2, tags="rect"
                        )
                        self.rectangles[rect_id] = coords
                        self.create_label_text(rect_id, coords[2], coords[1])
            except Exception as e:
                print(f"Error loading JSON: {e}")

    def save_json(self):
        output_data = []
        for rect_id, coords in self.rectangles.items():
            output_data.append({"id": rect_id, "coordinates": coords})
        with open(self.json_path, 'w') as f:
            json.dump(output_data, f, indent=4)

    def export_image(self):
        # CHANGED: Ensure we copy in RGBA mode to keep transparency
        export_img = self.original_image.convert("RGBA").copy()
        draw = ImageDraw.Draw(export_img)
        
        try:
            font = ImageFont.truetype("arial.ttf", 20)
        except:
            font = ImageFont.load_default()

        for rect_id, coords in self.rectangles.items():
            draw.rectangle(coords, outline="red", width=5)
            draw.text((coords[2], coords[1]-25), str(rect_id), fill="blue", font=font)
        
        # CHANGED: Explicitly save as PNG
        export_img.save(self.export_path, "PNG")
        messagebox.showinfo("Export Saved", f"Image saved to:\n{self.export_path}")

    # --- Mouse Events ---
    def on_left_down(self, event):
        x = self.canvas.canvasx(event.x)
        y = self.canvas.canvasy(event.y)
        
        clicked = self.canvas.find_overlapping(x-1, y-1, x+1, y+1)
        rect_items = [i for i in clicked if "rect" in self.canvas.gettags(i)]

        if rect_items:
            self.drag_mode = "MOVE"
            self.selected_item = rect_items[-1]
            self.start_x, self.start_y = x, y
            self.canvas.config(cursor="fleur")
        else:
            self.drag_mode = "DRAW"
            self.start_x, self.start_y = x, y
            self.current_rect_id = self.canvas.create_rectangle(x, y, x, y, outline="green", width=2, tags="rect")

    def on_mouse_drag(self, event):
        cur_x = self.canvas.canvasx(event.x)
        cur_y = self.canvas.canvasy(event.y)

        if self.drag_mode == "DRAW":
            self.canvas.coords(self.current_rect_id, self.start_x, self.start_y, cur_x, cur_y)
        elif self.drag_mode == "MOVE":
            dx, dy = cur_x - self.start_x, cur_y - self.start_y
            self.canvas.move(self.selected_item, dx, dy)
            if self.selected_item in self.text_ids:
                self.canvas.move(self.text_ids[self.selected_item], dx, dy)
            self.start_x, self.start_y = cur_x, cur_y

    def on_left_release(self, event):
        if self.drag_mode == "DRAW":
            coords = self.canvas.coords(self.current_rect_id)
            x1, y1 = min(coords[0], coords[2]), min(coords[1], coords[3])
            x2, y2 = max(coords[0], coords[2]), max(coords[1], coords[3])
            self.canvas.coords(self.current_rect_id, x1, y1, x2, y2)
            self.canvas.itemconfig(self.current_rect_id, outline="red")
            self.rectangles[self.current_rect_id] = [int(x1), int(y1), int(x2), int(y2)]
            self.create_label_text(self.current_rect_id, x2, y1)
        elif self.drag_mode == "MOVE":
            coords = self.canvas.coords(self.selected_item)
            self.rectangles[self.selected_item] = [int(c) for c in coords]
            self.canvas.config(cursor="cross")
        self.save_json()
        self.drag_mode = None

    def on_right_click(self, event):
        x = self.canvas.canvasx(event.x)
        y = self.canvas.canvasy(event.y)
        clicked = self.canvas.find_overlapping(x-1, y-1, x+1, y+1)
        rect_items = [i for i in clicked if "rect" in self.canvas.gettags(i)]

        if rect_items:
            rid = rect_items[-1]
            self.canvas.delete(rid)
            if rid in self.rectangles: del self.rectangles[rid]
            if rid in self.text_ids: 
                self.canvas.delete(self.text_ids[rid])
                del self.text_ids[rid]
            self.save_json()

if __name__ == "__main__":
    root = tk.Tk()
    app = LabelTool(root)
    root.mainloop()