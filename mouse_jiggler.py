import customtkinter as ctk
import pyautogui
import threading
import time
import random
import datetime
from typing import Optional

# Setup User Interface Apperance
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# Enable PyAutoGUI Failsafe (moving mouse to the top-left corner will trigger an exception)
pyautogui.FAILSAFE = True

class MouseJigglerApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Mouse Jiggler")
        self.geometry("420x350")
        self.resizable(False, False)

        self.running = False
        self.thread: Optional[threading.Thread] = None
        
        # Screen dimensions
        self.screen_width, self.screen_height = pyautogui.size()
        self.buffer = 100

        # UI Elements
        self.status_label = ctk.CTkLabel(self, text="Status: Idle", font=("Arial", 22, "bold"))
        self.status_label.pack(pady=(20, 5))

        self.last_move_label = ctk.CTkLabel(self, text="Last Movement: N/A", font=("Arial", 14))
        self.last_move_label.pack(pady=5)

        self.countdown_label = ctk.CTkLabel(self, text="", font=("Arial", 14))
        self.countdown_label.pack(pady=5)

        self.start_button = ctk.CTkButton(self, text="Start", fg_color="#28a745", hover_color="#218838",
                                          font=("Arial", 18, "bold"), height=50, command=self.start_jiggler)
        self.start_button.pack(padx=50, pady=15, fill="x")

        self.stop_button = ctk.CTkButton(self, text="Stop", fg_color="#dc3545", hover_color="#c82333",
                                         font=("Arial", 18, "bold"), height=50, command=self.stop_jiggler)
        self.stop_button.pack(padx=50, pady=10, fill="x")
        self.stop_button.configure(state="disabled")

        # Handle window close gracefully
        self.protocol("WM_DELETE_WINDOW", self.on_closing)

    def start_jiggler(self):
        if not self.running:
            self.running = True
            
            # Update UI
            self.status_label.configure(text="Status: Running", text_color="#28a745")
            self.start_button.configure(state="disabled")
            self.stop_button.configure(state="normal")
            self.countdown_label.configure(text="Initial movement starting...", text_color="white")
            self.last_move_label.configure(text="Last Movement: Starting now...")
            
            # Start background thread
            new_thread = threading.Thread(target=self.jiggle_loop, daemon=True)
            self.thread = new_thread
            new_thread.start()

    def stop_jiggler(self):
        if self.running:
            self.running = False
            
            # Update UI
            self.status_label.configure(text="Status: Idle", text_color="white")
            self.start_button.configure(state="normal")
            self.stop_button.configure(state="disabled")
            self.countdown_label.configure(text="")

    def jiggle_loop(self):
        while self.running:
            # Constrain movement area to respect the buffer
            min_x, max_x = self.buffer, self.screen_width - self.buffer
            min_y, max_y = self.buffer, self.screen_height - self.buffer
            
            # Safety check: avoid ValueError for small screens or too large buffer
            if max_x <= min_x: max_x = min_x + 10
            if max_y <= min_y: max_y = min_y + 10
            
            new_x = random.randint(min_x, max_x)
            new_y = random.randint(min_y, max_y)
            
            try:
                # Perform the mouse movement
                pyautogui.moveTo(new_x, new_y, duration=0.5)
                
                # Press a harmless virtual key to prevent Microsoft Teams from going "Away"
                pyautogui.press('f15')
                
                # Update UI elements safely from the thread
                current_time = datetime.datetime.now().strftime("%H:%M:%S")
                self.after(0, self.update_last_movement, current_time)
            except pyautogui.FailSafeException:
                # User moved mouse to a corner, triggering the failsafe
                self.after(0, self.stop_jiggler)
                self.after(0, self.update_failsafe_label)
                break
                
            # 20 seconds countdown loop, sliced for quick response to stop events
            for i in range(200): 
                if not self.running:
                    return
                # Update countdown label every 1 second (10 * 0.1s iteration)
                if i % 10 == 0:
                    remaining = 20 - (i // 10)
                    self.after(0, self.update_countdown, remaining)
                time.sleep(0.1)

    def update_last_movement(self, time_str):
        if self.running:
            self.last_move_label.configure(text=f"Last Movement: {time_str}")

    def update_countdown(self, remaining):
        if self.running:
            self.countdown_label.configure(text=f"Next movement in: {remaining}s")

    def update_failsafe_label(self):
        self.status_label.configure(text="Status: Failsafe Triggered!", text_color="#dc3545")
        self.countdown_label.configure(text="Mouse was moved to the corner! Stopped.")

    def on_closing(self):
        # Allow thread to gracefully terminate
        self.running = False
        self.destroy()

if __name__ == "__main__":
    app = MouseJigglerApp()
    app.mainloop()
