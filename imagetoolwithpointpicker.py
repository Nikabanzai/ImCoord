
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk, ImageDraw, ImageFont
import json
import os

class LabelTool:
    def __init__(self, root):
        self.root = root
        self.root.title("Inspector Gadget - Labeling Tool v6 (Points & Rects)")
        self.root.geometry("1200x800")

        # --- Top Control Panel ---
        self.panel = tk.Frame(root)
        self.panel.pack(side="top", fill="x", padx=5, pady=5)
        
        # Mode Button
        self.mode = "RECT" # or "POINT"
        self.btn_mode = tk.Button(self.panel, text="Current Mode: 🔲 RECTANGLE", command=self.toggle_mode, bg="#ffcccc", width=25)
        self.btn_mode.pack(side="left", padx=5)

        self.btn_save_img = tk.Button(self.panel, text="💾 Save PNG", command=self.export_image, bg="#dddddd")
        self.btn_save_img.pack(side="left", padx=5)
        
        self.lbl_info = tk.Label(self.panel, text="Wheel: Pan | Right Click: Delete")
        self.lbl_info.pack(side="right")

        # --- Load Image ---
        self.file_path = filedialog.askopenfilename(
            title="Select Image", 
            filetypes=[("Images", "*.jpg *.png *.jpeg")]
        )
        if not self.file_path:
            root.destroy()
            return

        base_name = os.path.splitext(self.file_path)[0]
        self.json_path = base_name + ".json"
        self.export_path = base_name + "_labeled.png"
        
        self.original_image = Image.open(self.file_path)
        self.tk_image = ImageTk.PhotoImage(self.original_image)

        # --- Canvas ---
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

        # --- Data Storage ---
        # We'll store both in a unified dict: 
        # ID -> { "type": "rect"/"point", "coords": [...], "tags": [canvas_ids...] }
        self.items = {} 
        
        self.current_rect_id = None
        self.start_x = 0
        self.start_y = 0
        self.drag_mode = None  
        self.selected_item_id = None

        self.load_existing_labels()

        # --- Bindings ---
        self.canvas.bind("<ButtonPress-1>", self.on_left_down)
        self.canvas.bind("<B1-Motion>", self.on_mouse_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_left_release)
        self.canvas.bind("<ButtonPress-3>", self.on_right_click)
        self.canvas.bind("<ButtonPress-2>", self.start_pan)
        self.canvas.bind("<B2-Motion>", self.pan)

        print(f"Ready. JSON: {self.json_path}")

    # --- Mode Toggle ---
    def toggle_mode(self):
        if self.mode == "RECT":
            self.mode = "POINT"
            self.btn_mode.config(text="Current Mode: 📍 POINT", bg="#ccffcc")
            self.canvas.config(cursor="dot")
        else:
            self.mode = "RECT"
            self.btn_mode.config(text="Current Mode: 🔲 RECTANGLE", bg="#ffcccc")
            self.canvas.config(cursor="cross")

    # --- Panning ---
    def start_pan(self, event):
        self.canvas.scan_mark(event.x, event.y)
    def pan(self, event):
        self.canvas.scan_dragto(event.x, event.y, gain=1)

    # --- Helper: Draw ID/Text ---
    def draw_item_label(self, item_id, x, y, text_content):
        t_id = self.canvas.create_text(
            x, y, 
            text=text_content, 
            fill="blue", 
            font=("Arial", 10, "bold"),
            tags=f"item_{item_id}"
        )
        return t_id

    # --- File I/O ---
    def load_existing_labels(self):
        if os.path.exists(self.json_path):
            try:
                with open(self.json_path, 'r') as f:
                    data = json.load(f)
                    for entry in data:
                        i_id = entry.get("id") # Unique integer ID
                        i_type = entry.get("type", "rect")
                        coords = entry.get("coordinates")
                        
                        # Use the saved ID as the key
                        # NOTE: We need to ensure new IDs don't clash. 
                        # Ideally, we find max ID and increment.
                        # For simplicity, we assume we just trust the file or use canvas IDs.
                        # Let's use the canvas primary shape ID as the key for runtime.
                        
                        if i_type == "rect":
                            # Draw Rect
                            r_id = self.canvas.create_rectangle(
                                coords[0], coords[1], coords[2], coords[3],
                                outline="red", width=2, tags=("item", f"item_{r_id if 'r_id' in locals() else 'temp'}")
                            )
                            # Update tag to match actual ID
                            self.canvas.itemconfig(r_id, tags=("item", f"item_{r_id}"))
                            
                            lbl_id = self.draw_item_label(r_id, coords[2]+5, coords[1]-10, str(r_id))
                            
                            self.items[r_id] = {
                                "type": "rect", 
                                "coords": coords, 
                                "visuals": [r_id, lbl_id]
                            }
                        elif i_type == "point":
                            x, y = coords[0], coords[1]
                            r = 3
                            p_id = self.canvas.create_oval(
                                x-r, y-r, x+r, y+r, 
                                fill="green", outline="black", tags=("item", f"item_{p_id if 'p_id' in locals() else 'temp'}")
                            )
                            self.canvas.itemconfig(p_id, tags=("item", f"item_{p_id}"))
                            
                            lbl_text = f"({x},{y})"
                            lbl_id = self.draw_item_label(p_id, x+10, y, lbl_text)
                            
                            self.items[p_id] = {
                                "type": "point",
                                "coords": [x, y],
                                "visuals": [p_id, lbl_id]
                            }

            except Exception as e:
                print(f"Error loading JSON: {e}")

    def save_json(self):
        out = []
        for i_id, data in self.items.items():
            out.append({
                "id": i_id,
                "type": data["type"],
                "coordinates": data["coords"]
            })
        with open(self.json_path, 'w') as f:
            json.dump(out, f, indent=4)

    def export_image(self):
        export = self.original_image.convert("RGBA").copy()
        draw = ImageDraw.Draw(export)
        try:
            font = ImageFont.truetype("arial.ttf", 15)
        except:
            font = ImageFont.load_default()

        for i_id, data in self.items.items():
            c = data["coords"]
            if data["type"] == "rect":
                draw.rectangle(c, outline="red", width=3)
                draw.text((c[2], c[1]-20), str(i_id), fill="blue", font=font)
            elif data["type"] == "point":
                x, y = c[0], c[1]
                r = 4
                draw.ellipse((x-r, y-r, x+r, y+r), fill="green", outline="black")
                draw.text((x+10, y), f"({x},{y})", fill="blue", font=font)

        export.save(self.export_path, "PNG")
        messagebox.showinfo("Saved", f"Exported to:\n{self.export_path}")

    # --- Mouse Actions ---
    def on_left_down(self, event):
        x = int(self.canvas.canvasx(event.x))
        y = int(self.canvas.canvasy(event.y))

        # Check click on existing
        clicked = self.canvas.find_overlapping(x-2, y-2, x+2, y+2)
        # Filter for items tagged "item"
        valid_items = [i for i in clicked if "item" in self.canvas.gettags(i)]

        if valid_items:
            # EDIT MODE (Move)
            self.drag_mode = "MOVE"
            # Get the primary shape ID (which is our key in self.items)
            # The click might hit the text label, so we need to find the shape ID.
            # But simplest is to just assume they click the shape.
            shape_id = valid_items[-1]
            
            # If they clicked text, we have to find parent. 
            # (Skipping complex lookup for simplicity: user should click the box/dot)
            if shape_id not in self.items: 
                return 

            self.selected_item_id = shape_id
            self.start_x, self.start_y = x, y
            self.canvas.config(cursor="fleur")
        
        else:
            # CREATE NEW
            if self.mode == "POINT":
                r = 3
                p_id = self.canvas.create_oval(
                    x-r, y-r, x+r, y+r, 
                    fill="green", outline="black", tags=("item")
                )
                # re-tag with unique ID
                self.canvas.itemconfig(p_id, tags=("item", f"item_{p_id}"))
                
                lbl_text = f"({x},{y})"
                lbl_id = self.draw_item_label(p_id, x+10, y, lbl_text)
                
                self.items[p_id] = {
                    "type": "point",
                    "coords": [x, y],
                    "visuals": [p_id, lbl_id]
                }
                self.save_json()

            elif self.mode == "RECT":
                self.drag_mode = "DRAW"
                self.start_x, self.start_y = x, y
                self.current_rect_id = self.canvas.create_rectangle(
                    x, y, x, y, outline="green", width=2, tags="item"
                )

    def on_mouse_drag(self, event):
        cur_x = int(self.canvas.canvasx(event.x))
        cur_y = int(self.canvas.canvasy(event.y))

        if self.drag_mode == "DRAW":
            self.canvas.coords(self.current_rect_id, self.start_x, self.start_y, cur_x, cur_y)
        
        elif self.drag_mode == "MOVE":
            dx = cur_x - self.start_x
            dy = cur_y - self.start_y
            
            # Move all visual parts (shape + label)
            item_data = self.items[self.selected_item_id]
            for vis_id in item_data["visuals"]:
                self.canvas.move(vis_id, dx, dy)
            
            # Update internal coords text if it's a point
            if item_data["type"] == "point":
                # recalculate center
                old_c = item_data["coords"]
                new_x, new_y = old_c[0] + dx, old_c[1] + dy
                # update text label content
                # visuals[1] is the text id
                self.canvas.itemconfig(item_data["visuals"][1], text=f"({new_x},{new_y})")

            self.start_x, self.start_y = cur_x, cur_y

    def on_left_release(self, event):
        if self.drag_mode == "DRAW":
            # Finalize Rect
            coords = self.canvas.coords(self.current_rect_id)
            x1, y1 = int(min(coords[0], coords[2])), int(min(coords[1], coords[3]))
            x2, y2 = int(max(coords[0], coords[2])), int(max(coords[1], coords[3]))
            
            # Prevent tiny accidental boxes
            if abs(x2-x1) < 5 or abs(y2-y1) < 5:
                self.canvas.delete(self.current_rect_id)
            else:
                self.canvas.coords(self.current_rect_id, x1, y1, x2, y2)
                self.canvas.itemconfig(self.current_rect_id, outline="red", tags=("item", f"item_{self.current_rect_id}"))
                
                lbl_id = self.draw_item_label(self.current_rect_id, x2, y1, str(self.current_rect_id))
                
                self.items[self.current_rect_id] = {
                    "type": "rect",
                    "coords": [x1, y1, x2, y2],
                    "visuals": [self.current_rect_id, lbl_id]
                }
                self.save_json()

        elif self.drag_mode == "MOVE":
            # Update stored coords
            item_data = self.items[self.selected_item_id]
            shape_coords = self.canvas.coords(self.selected_item_id)
            
            if item_data["type"] == "rect":
                self.items[self.selected_item_id]["coords"] = [int(c) for c in shape_coords]
            elif item_data["type"] == "point":
                # For oval (x1,y1,x2,y2), center is (x1+x2)/2
                cx = int((shape_coords[0] + shape_coords[2]) / 2)
                cy = int((shape_coords[1] + shape_coords[3]) / 2)
                self.items[self.selected_item_id]["coords"] = [cx, cy]
            
            self.save_json()
            self.canvas.config(cursor="arrow")

        self.drag_mode = None

    def on_right_click(self, event):
        x = self.canvas.canvasx(event.x)
        y = self.canvas.canvasy(event.y)
        clicked = self.canvas.find_overlapping(x-2, y-2, x+2, y+2)
        valid_items = [i for i in clicked if "item" in self.canvas.gettags(i)]

        if valid_items:
            # Find which item ID this shape belongs to
            # (If visuals overlap, deleting top one is standard)
            shape_id = valid_items[-1]
            if shape_id in self.items:
                # Delete all visuals (shape + text)
                for vis_id in self.items[shape_id]["visuals"]:
                    self.canvas.delete(vis_id)
                del self.items[shape_id]
                self.save_json()

if __name__ == "__main__":
    root = tk.Tk()
    app = LabelTool(root)
    root.mainloop()