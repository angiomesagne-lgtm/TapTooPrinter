import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk, ImageFilter, ImageDraw, ImageFont
import pyautogui
import threading
import time
import os
from pynput import keyboard  # Global listener that ALWAYS works

class TapTooPrinter:
    def __init__(self, root):
        self.root = root
        self.root.title("TapTooPrinter")
        self.root.geometry("400x870")  # Adjusted height for credits alignment
        
        self.img_original = None
        self.img_processed = None
        self.drawing = False
        self.stop_requested = False  # Flag for CTRL+ALT+Q interruption

        # --- GRAPHICAL USER INTERFACE ---
        lbl_title = tk.Label(root, text="TapTooPrinter", font=("Arial", 16, "bold"), fg="#333333")
        lbl_title.pack(pady=10)

        # SECTION 1: Image Loading
        frame_photo = tk.LabelFrame(root, text=" Option A: Draw Image ")
        frame_photo.pack(fill="x", padx=15, pady=5)
        btn_load = tk.Button(frame_photo, text="Load Image", font=("Arial", 10), command=self.load_photo)
        btn_load.pack(pady=5)

        # SECTION 2: Text Input
        frame_text = tk.LabelFrame(root, text=" Option B: Draw Text (Times New Roman Filled) ")
        frame_text.pack(fill="x", padx=15, pady=5)
        
        self.entry_text = tk.Entry(frame_text, font=("Times New Roman", 12), justify="center")
        self.entry_text.pack(fill="x", padx=10, pady=5)
        self.entry_text.insert(0, "Hello")
        
        btn_generate_text = tk.Button(frame_text, text="Generate Text", font=("Arial", 10), command=self.generate_text_as_image)
        btn_generate_text.pack(pady=5)

        # Line Adjustment (Threshold)
        self.lbl_threshold = tk.Label(root, text="Line Detail (Threshold): 40")
        self.lbl_threshold.pack(pady=(10, 0))
        self.slider_threshold = tk.Scale(root, from_=10, to=150, orient=tk.HORIZONTAL, command=self.update_lines)
        self.slider_threshold.set(40)
        self.slider_threshold.pack(pady=5)

        # Resolution Adjustment
        self.lbl_resolution = tk.Label(root, text="Resolution (Max Width Pixels): 120")
        self.lbl_resolution.pack(pady=(10, 0))
        self.slider_resolution = tk.Scale(root, from_=50, to=400, orient=tk.HORIZONTAL, command=self.update_lines)
        self.slider_resolution.set(120)
        self.slider_resolution.pack(pady=5)

        # Magnification Adjustment
        self.lbl_magnification = tk.Label(root, text="Magnification (Drawing Scale): 2x")
        self.lbl_magnification.pack(pady=(10, 0))
        self.slider_magnification = tk.Scale(root, from_=1, to=10, orient=tk.HORIZONTAL, command=self.update_magnification_info)
        self.slider_magnification.set(2)
        self.slider_magnification.pack(pady=5)

        # Speed Slider
        self.lbl_speed = tk.Label(root, text="Drawing Speed: Max")
        self.lbl_speed.pack(pady=(10, 0))
        self.slider_speed = tk.Scale(root, from_=1, to=10, orient=tk.HORIZONTAL, command=self.update_speed_info)
        self.slider_speed.set(10)  # Default to maximum speed
        self.slider_speed.pack(pady=5)

        # Preview Canvas
        self.canvas_preview = tk.Canvas(root, width=200, height=100, bg="gray")
        self.canvas_preview.pack(pady=10)
        self.canvas_text = self.canvas_preview.create_text(100, 50, text="Sketch Preview", fill="white")

        # Status Label
        self.lbl_status = tk.Label(root, text="Status: Load an image or generate text", font=("Arial", 10, "italic"), fg="blue")
        self.lbl_status.pack(pady=5)

        # Instructions
        info_text = (
            "HOW TO USE:\n"
            "1. Load a photo OR type a word and press 'Generate Text'.\n"
            "2. Switch to your game/Paint and hover the mouse over the canvas.\n"
            "3. START DRAWING: CTRL + ALT + S\n"
            "4. INSTANT EMERGENCY STOP: CTRL + ALT + Q\n"
            "(Or slam the mouse cursor into the TOP-LEFT corner)"
        )
        lbl_info = tk.Label(root, text=info_text, justify=tk.LEFT, font=("Arial", 9, "bold"), bd=1, relief=tk.SOLID, padx=10, pady=5, bg="#ffffd0")
        lbl_info.pack(pady=5)

        # --- CREDITS SECTION ---
        lbl_nexe = tk.Label(root, text="made by NEXE", font=("Arial", 9, "bold"), fg="#444444")
        lbl_nexe.pack(side="bottom", pady=(0, 5))
        
        lbl_credits = tk.Label(root, text="released for fnf | artmaster457", font=("Arial", 8, "italic"), fg="gray")
        lbl_credits.pack(side="bottom")

        # Start the global background hotkey listener
        self.listener = keyboard.GlobalHotKeys({
            '<ctrl>+<alt>+s': self.trigger_drawing,
            '<ctrl>+<alt>+q': self.trigger_stop
        })
        self.listener.start()

        # Safely close the listener when closing the window
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

    def load_photo(self):
        file_path = filedialog.askopenfilename(filetypes=[("Images", "*.jpg *.jpeg *.png *.bmp")])
        if file_path:
            try:
                self.img_original = Image.open(file_path)
                self.process_sketch()
                self.lbl_status.config(text="Status: Ready! Press CTRL+ALT+S to start", fg="green")
            except Exception as e:
                messagebox.showerror("Error", f"Could not read the image:\n{e}")

    def get_times_font(self, size):
        paths = [
            "C:\\Windows\\Fonts\\times.ttf",  # Windows
            "/Library/Fonts/Times New Roman.ttf",  # macOS
            "/usr/share/fonts/truetype/msttcorefonts/Times_New_Roman.ttf"  # Linux
        ]
        for p in paths:
            if os.path.exists(p):
                return ImageFont.truetype(p, size)
        return ImageFont.load_default()

    def generate_text_as_image(self):
        text = self.entry_text.get().strip()
        if not text:
            messagebox.showwarning("Warning", "Please enter a word to draw!")
            return
        
        font_size = 100
        font = self.get_times_font(font_size)
        
        dummy_img = Image.new("L", (1, 1))
        draw = ImageDraw.Draw(dummy_img)
        bbox = draw.textbbox((0, 0), text, font=font)
        text_w = bbox[2] - bbox[0]
        text_h = bbox[3] - bbox[1]
        
        padding = 20
        img_w = text_w + (padding * 2)
        img_h = text_h + (padding * 2)
        
        txt_img = Image.new("L", (img_w, img_h), color=0)
        draw = ImageDraw.Draw(txt_img)
        draw.text((padding, padding - bbox[1]), text, fill=255, font=font)
        
        self.img_original = txt_img
        self.process_sketch()
        self.lbl_status.config(text="Status: Text generated! Press CTRL+ALT+S over your target canvas", fg="green")

    def update_lines(self, val):
        self.lbl_threshold.config(text=f"Line Detail (Threshold): {self.slider_threshold.get()}")
        self.lbl_resolution.config(text=f"Resolution (Max Width Pixels): {self.slider_resolution.get()}")
        if self.img_original:
            self.process_sketch()

    def update_magnification_info(self, val):
        self.lbl_magnification.config(text=f"Magnification (Drawing Scale): {val}x")

    def update_speed_info(self, val):
        v = int(val)
        if v == 10:
            self.lbl_speed.config(text="Drawing Speed: Max")
        elif v == 1:
            self.lbl_speed.config(text="Drawing Speed: Very Slow")
        else:
            self.lbl_speed.config(text=f"Drawing Speed: Level {v}")

    def process_sketch(self):
        max_width = int(self.slider_resolution.get())
        img = self.img_original.convert("L")
        
        ratio = max_width / float(img.size[0])
        height = int((float(img.size[1]) * float(ratio)))
        img = img.resize((max_width, height), Image.Resampling.LANCZOS)
        
        edges = img.filter(ImageFilter.FIND_EDGES)
        threshold = int(self.slider_threshold.get())
        
        self.img_processed = edges.point(lambda x: 255 if x > threshold else 0)
        
        display_img = self.img_processed.resize((200, 100), Image.Resampling.NEAREST)
        self.tk_img = ImageTk.PhotoImage(display_img)
        self.canvas_preview.delete("all")
        self.canvas_preview.create_image(0, 0, anchor=tk.NW, image=self.tk_img)

    def trigger_drawing(self):
        if self.img_processed and not self.drawing:
            self.stop_requested = False
            threading.Thread(target=self.start_drawing, daemon=True).start()

    def trigger_stop(self):
        if self.drawing:
            self.stop_requested = True

    def start_drawing(self):
        self.drawing = True
        pyautogui.FAILSAFE = True

        speed_val = int(self.slider_speed.get())
        delay = 0.0005 if speed_val == 10 else (11 - speed_val) * 0.004
        pyautogui.PAUSE = delay

        for i in range(2, 0, -1):
            if self.stop_requested: break
            self.lbl_status.config(text=f"Status: Starting in {i}...", fg="orange")
            time.sleep(1)

        if self.stop_requested:
            self.lbl_status.config(text="Status: Startup Cancelled!", fg="red")
            self.drawing = False
            return

        self.lbl_status.config(text="Status: DRAWING IN PROGRESS...", fg="red")
        
        start_x, start_y = pyautogui.position()
        w, h = self.img_processed.size
        pixels = self.img_processed.load()
        
        scale = int(self.slider_magnification.get())

        pyautogui.click(start_x, start_y)
        time.sleep(0.1)

        try:
            for y in range(h):
                if self.stop_requested:
                    raise Exception("Manual stop triggered")
                
                tracing = False
                for x in range(w):
                    if self.stop_requested:
                        raise Exception("Manual stop triggered")

                    if pixels[x, y] > 200:
                        tx = start_x + (x * scale)
                        ty = start_y + (y * scale)
                        
                        if not tracing:
                            pyautogui.moveTo(tx, ty)
                            pyautogui.mouseDown(button='left')
                            tracing = True
                        else:
                            pyautogui.dragTo(tx, ty, button='left', mouseDownUp=False)
                    else:
                        if tracing:
                            pyautogui.mouseUp(button='left')
                            tracing = False
                if tracing:
                    pyautogui.mouseUp(button='left')

            self.lbl_status.config(text="Status: Drawing Completed!", fg="green")
        except (pyautogui.FailSafeException, Exception):
            self.lbl_status.config(text="Status: SUCCESSFULLY INTERRUPTED!", fg="red")
        finally:
            self.drawing = False
            pyautogui.mouseUp(button='left')

    def on_closing(self):
        self.listener.stop()
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = TapTooPrinter(root)
    root.mainloop()