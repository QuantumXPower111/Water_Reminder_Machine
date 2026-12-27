from datetime import datetime
import random
import tkinter as tk
from tkinter import messagebox
from plyer import notification

# --- Configuration ---
DEFAULT_INTERVAL = 60  # minutes
START_HOUR = 8         # 8:00 AM
END_HOUR = 22          # 10:00 PM

MESSAGES = [
    "Time to hydrate! Grab a glass of water.",
    "Quick reminder to take a few sips of water.",
    "Stay refreshed—drink some water now.",
    "Hydration check! Have you had water recently?",
]


class WaterReminderApp:

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("💧 Water Reminder")
        self.root.geometry("340x290")
        self.root.resizable(False, False)
        self.root.configure(padx=20, pady=15)

        self.is_running = False
        self.remaining_seconds = 0
        self.timer_id = None
        self.glasses_drunk = 0

        self._build_ui()

    def _build_ui(self):
        # Header
        tk.Label(
            self.root, text="💧 Hydration Tracker", font=("Segoe UI", 14, "bold")
        ).pack(pady=(0, 10))

        # Interval Input Frame
        input_frame = tk.Frame(self.root)
        input_frame.pack(pady=5)

        tk.Label(
            input_frame, text="Remind every (mins):", font=("Segoe UI", 10)
        ).pack(side=tk.LEFT, padx=(0, 8))

        self.interval_var = tk.StringVar(value=str(DEFAULT_INTERVAL))
        self.interval_entry = tk.Entry(
            input_frame,
            textvariable=self.interval_var,
            width=6,
            justify="center",
            font=("Segoe UI", 10),
        )
        self.interval_entry.pack(side=tk.LEFT)

        # Countdown & Status Display
        self.timer_label = tk.Label(
            self.root,
            text="00:00",
            font=("Segoe UI", 24, "bold"),
            fg="#0078D7",
        )
        self.timer_label.pack(pady=(10, 2))

        self.status_label = tk.Label(
            self.root,
            text=f"Active hours: {START_HOUR}:00 - {END_HOUR}:00",
            font=("Segoe UI", 9),
            fg="#555555",
        )
        self.status_label.pack(pady=(0, 12))

        # Control Buttons
        btn_frame = tk.Frame(self.root)
        btn_frame.pack(pady=5)

        self.toggle_btn = tk.Button(
            btn_frame,
            text="Start",
            width=10,
            command=self.toggle_timer,
            bg="#28a745",
            fg="white",
            font=("Segoe UI", 10, "bold"),
        )
        self.toggle_btn.pack(side=tk.LEFT, padx=5)

        tk.Button(
            btn_frame,
            text="Test Alert",
            width=10,
            command=self.send_reminder,
            font=("Segoe UI", 10),
        ).pack(side=tk.LEFT, padx=5)

        # Glass Counter
        counter_frame = tk.Frame(self.root)
        counter_frame.pack(pady=(15, 0))

        self.count_label = tk.Label(
            counter_frame, text="Glasses today: 0", font=("Segoe UI", 10, "bold")
        )
        self.count_label.pack(side=tk.LEFT, padx=(0, 10))

        tk.Button(
            counter_frame,
            text="+1 Glass",
            command=self.log_glass,
            font=("Segoe UI", 9),
        ).pack(side=tk.LEFT)

    def is_active_hours(self) -> bool:
        current_hour = datetime.now().hour
        return START_HOUR <= current_hour < END_HOUR

    def send_reminder(self):
        message = random.choice(MESSAGES)
        try:
            notification.notify(
                title="💧 Hydration Reminder",
                message=message,
                app_name="Water Reminder",
                timeout=10,
            )
            self.status_label.config(
                text=f"Last alert at {datetime.now().strftime('%I:%M %p')}",
                fg="#28a745",
            )
        except Exception as e:
            self.status_label.config(
                text=f"Notification error: {e}", fg="#dc3545"
            )

    def toggle_timer(self):
        if not self.is_running:
            try:
                mins = int(self.interval_var.get())
                if mins <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showerror(
                    "Invalid Input", "Please enter a positive whole number."
                )
                return

            self.is_running = True
            self.remaining_seconds = mins * 60
            self.interval_entry.config(state="disabled")
            self.toggle_btn.config(text="Stop", bg="#dc3545")
            self.update_countdown()
        else:
            self.is_running = False
            if self.timer_id:
                self.root.after_cancel(self.timer_id)
            self.interval_entry.config(state="normal")
            self.toggle_btn.config(text="Start", bg="#28a745")
            self.timer_label.config(text="00:00")
            self.status_label.config(text="Timer stopped.", fg="#555555")

    def update_countdown(self):
        if not self.is_running:
            return

        mins, secs = divmod(self.remaining_seconds, 60)
        self.timer_label.config(text=f"{mins:02d}:{secs:02d}")

        if self.remaining_seconds <= 0:
            if self.is_active_hours():
                self.send_reminder()
            else:
                self.status_label.config(
                    text="Outside active hours (paused alerts)", fg="#888888"
                )
            # Reset timer for next cycle
            self.remaining_seconds = int(self.interval_var.get()) * 60
        else:
            self.remaining_seconds -= 1

        # Schedule the next tick in 1,000 ms (1 second)
        self.timer_id = self.root.after(1000, self.update_countdown)

    def log_glass(self):
        self.glasses_drunk += 1
        self.count_label.config(text=f"Glasses today: {self.glasses_drunk}")


if __name__ == "__main__":
    root = tk.Tk()
    app = WaterReminderApp(root)
    root.mainloop()

