import math
import os
import platform
import struct
import time
import tkinter as tk
import wave


# =========================================================
# FUNGSI SUMBER SUARA DETAK (TICK SOUND GENERATOR)
# =========================================================
def create_tick_sound():
    filename = "tick.wav"
    if not os.path.exists(filename):
        sample_rate = 44100
        duration = 0.03
        num_samples = int(sample_rate * duration)

        with wave.open(filename, "w") as wav_file:
            wav_file.setnchannels(1)
            wav_file.setsampwidth(2)
            wav_file.setframerate(sample_rate)

            for i in range(num_samples):
                t = float(i) / sample_rate
                freq = 1200 * math.exp(-i / (num_samples * 0.3))
                volume = 32767 * math.exp(-i / (num_samples * 0.2))
                value = int(volume * math.sin(2 * math.pi * freq * t))
                data = struct.pack("<h", value)
                wav_file.writeframesraw(data)


def play_tick_sound():
    try:
        if platform.system() == "Windows":
            import winsound

            winsound.PlaySound(
                "tick.wav", winsound.SND_FILENAME | winsound.SND_ASYNC
            )
        else:
            os.system(
                "afplay tick.wav &"
                if platform.system() == "Darwin"
                else "aplay -q tick.wav &"
            )
    except Exception:
        pass


create_tick_sound()


# =========================================================
# APLIKASI STOPWATCH TEMA TERANG (WHITE, PINK, BLUE)
# =========================================================
class LightStopwatchApp:

    def __init__(self):
        self.window = tk.Tk()
        self.window.title("Stopwatch Soft Pastel")
        self.window.geometry("500x720")
        self.window.configure(bg="#F8FAFC")  # Putih / Soft Off-White
        self.window.resizable(False, False)

        # State stopwatch
        self.start_time = 0
        self.elapsed_time = 0
        self.is_running = False
        self.last_sound_second = -1

        # State animasi
        self.hue_phase = 0
        self.lap_times = []
        self.lap_count = 0

        self.buat_interface()
        self.animate_loop()

    def buat_interface(self):
        title_label = tk.Label(
            self.window,
            text="STOPWATCH",
            font=("Helvetica", 12, "bold"),
            fg="#94A3B8",
            bg="#F8FAFC",
        )
        title_label.pack(pady=(15, 0))

        # Display Waktu Digital
        time_frame = tk.Frame(self.window, bg="#F8FAFC")
        time_frame.pack(pady=(5, 5))

        self.time_label = tk.Label(
            time_frame,
            text="00:00:00",
            font=("Consolas", 42, "bold"),
            fg="#0284C7",  # Biru Cerah
            bg="#F8FAFC",
        )
        self.time_label.pack()

        self.ms_label = tk.Label(
            time_frame,
            text=".000",
            font=("Consolas", 18, "bold"),
            fg="#EC4899",  # Pink Cerah
            bg="#F8FAFC",
        )
        self.ms_label.pack()

        # Canvas Jam Analog
        self.canvas_size = 260
        self.center = self.canvas_size // 2

        self.canvas = tk.Canvas(
            self.window,
            width=self.canvas_size,
            height=self.canvas_size,
            bg="#F8FAFC",
            highlightthickness=0,
        )
        self.canvas.pack(pady=10)

        # Inner soft circle
        self.canvas.create_oval(
            15,
            15,
            self.canvas_size - 15,
            self.canvas_size - 15,
            fill="#FFFFFF",
            outline="#E2E8F0",
            width=1,
        )

        # Outer animating ring
        self.outer_ring = self.canvas.create_oval(
            20,
            20,
            self.canvas_size - 20,
            self.canvas_size - 20,
            outline="#BAE6FD",  # Biru Muda
            width=4,
        )

        self.buat_penanda_waktu()

        # Jarum Detik & Ekor
        self.jarum_tail = self.canvas.create_line(
            self.center,
            self.center,
            self.center,
            self.center,
            fill="#F472B6",  # Soft Pink
            width=2,
        )

        self.jarum_detik = self.canvas.create_line(
            self.center,
            self.center,
            self.center,
            self.center - 80,
            fill="#38BDF8",  # Biru Muda Cerah
            width=3,
            capstyle=tk.ROUND,
        )

        self.canvas.create_oval(
            self.center - 6,
            self.center - 6,
            self.center + 6,
            self.center + 6,
            fill="#EC4899",  # Pink Pusat
            outline="#FFFFFF",
            width=2,
        )

        # Tombol Kontrol
        control_frame = tk.Frame(self.window, bg="#F8FAFC")
        control_frame.pack(pady=15)

        self.start_stop_btn = tk.Button(
            control_frame,
            text="START",
            font=("Helvetica", 11, "bold"),
            bg="#38BDF8",  # Biru Muda
            fg="white",
            activebackground="#0284C7",
            activeforeground="white",
            width=9,
            height=2,
            bd=0,
            cursor="hand2",
            command=self.toggle_stopwatch,
        )
        self.start_stop_btn.pack(side=tk.LEFT, padx=8)

        self.lap_btn = tk.Button(
            control_frame,
            text="LAP",
            font=("Helvetica", 11, "bold"),
            bg="#F472B6",  # Soft Pink
            fg="white",
            activebackground="#DB2777",
            activeforeground="white",
            width=9,
            height=2,
            bd=0,
            cursor="hand2",
            state=tk.DISABLED,
            command=self.record_lap,
        )
        self.lap_btn.pack(side=tk.LEFT, padx=8)

        self.reset_btn = tk.Button(
            control_frame,
            text="RESET",
            font=("Helvetica", 11, "bold"),
            bg="#CBD5E1",  # Abu-abu Soft
            fg="#475569",
            activebackground="#94A3B8",
            activeforeground="white",
            width=9,
            height=2,
            bd=0,
            cursor="hand2",
            command=self.reset_stopwatch,
        )
        self.reset_btn.pack(side=tk.LEFT, padx=8)

        # Lap History Frame
        lap_frame = tk.Frame(self.window, bg="#FFFFFF", bd=1, relief="flat")
        lap_frame.pack(fill=tk.BOTH, expand=True, padx=25, pady=(5, 20))

        lap_title = tk.Label(
            lap_frame,
            text="LAP HISTORY",
            font=("Helvetica", 10, "bold"),
            fg="#0284C7",
            bg="#FFFFFF",
        )
        lap_title.pack(anchor="w", padx=12, pady=(10, 5))

        self.lap_listbox = tk.Listbox(
            lap_frame,
            font=("Consolas", 10),
            bg="#FFFFFF",
            fg="#334155",
            bd=0,
            highlightthickness=0,
            selectbackground="#F1F5F9",
            selectforeground="#0284C7",
            activestyle="none",
        )
        self.lap_listbox.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))

    def buat_penanda_waktu(self):
        radius = 95
        for i in range(60):
            angle = math.radians(i * 6 - 90)
            if i % 5 == 0:
                inner_radius = radius - 12
                color = "#38BDF8"  # Biru Muda untuk Penanda Jam
                width = 2
            else:
                inner_radius = radius - 6
                color = "#F472B6"  # Soft Pink untuk Penanda Detik
                width = 1

            x1 = self.center + radius * math.cos(angle)
            y1 = self.center + radius * math.sin(angle)
            x2 = self.center + inner_radius * math.cos(angle)
            y2 = self.center + inner_radius * math.sin(angle)

            self.canvas.create_line(x1, y1, x2, y2, fill=color, width=width)

    def toggle_stopwatch(self):
        if not self.is_running:
            self.start_stopwatch()
        else:
            self.stop_stopwatch()

    def start_stopwatch(self):
        self.is_running = True
        self.start_time = time.time() - self.elapsed_time
        self.start_stop_btn.config(
            text="STOP", bg="#EC4899", activebackground="#DB2777"
        )
        self.lap_btn.config(state=tk.NORMAL)

    def stop_stopwatch(self):
        self.is_running = False
        self.start_stop_btn.config(
            text="START", bg="#38BDF8", activebackground="#0284C7"
        )
        self.lap_btn.config(state=tk.DISABLED)

    def reset_stopwatch(self):
        self.stop_stopwatch()
        self.elapsed_time = 0
        self.last_sound_second = -1

        self.time_label.config(text="00:00:00")
        self.ms_label.config(text=".000")

        self.lap_times.clear()
        self.lap_count = 0
        self.lap_listbox.delete(0, tk.END)

        self.update_second_hand(0)

    def record_lap(self):
        if self.is_running:
            self.lap_count += 1
            current_time = self.elapsed_time

            if self.lap_times:
                lap_time = current_time - self.lap_times[-1][1]
            else:
                lap_time = current_time

            self.lap_times.append((self.lap_count, current_time, lap_time))

            total_fmt = self.format_time(current_time)
            lap_fmt = self.format_time(lap_time)
            ms_fmt = f"{int((lap_time % 1) * 1000):03d}"

            lap_text = f"  Lap {self.lap_count:02d}    + {lap_fmt}.{ms_fmt}    Total: {total_fmt}"
            self.lap_listbox.insert(0, lap_text)

    def update_second_hand(self, seconds):
        angle = math.radians(seconds * 6 - 90)

        length = 80
        end_x = self.center + length * math.cos(angle)
        end_y = self.center + length * math.sin(angle)
        self.canvas.coords(self.jarum_detik, self.center, self.center, end_x, end_y)

        tail_length = 20
        tail_x = self.center - tail_length * math.cos(angle)
        tail_y = self.center - tail_length * math.sin(angle)
        self.canvas.coords(self.jarum_tail, self.center, self.center, tail_x, tail_y)

    def format_time(self, seconds):
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"

    def animate_loop(self):
        if self.is_running:
            current_time = time.time()
            self.elapsed_time = current_time - self.start_time

            # Bunyi Detak Jam
            current_second_int = int(self.elapsed_time)
            if current_second_int != self.last_sound_second:
                play_tick_sound()
                self.last_sound_second = current_second_int

            # Update Display
            time_str = self.format_time(self.elapsed_time)
            ms = int((self.elapsed_time % 1) * 1000)

            self.time_label.config(text=time_str)
            self.ms_label.config(text=f".{ms:03d}")

            # Update Jarum Detik
            seconds = self.elapsed_time % 60
            self.update_second_hand(seconds)

            # Transisi Warna Outer Ring Soft (Perpaduan Pink & Biru)
            self.hue_phase = (self.hue_phase + 0.03) % (2 * math.pi)
            r = int(236 + 15 * math.sin(self.hue_phase))
            g = int(120 + 80 * math.cos(self.hue_phase))
            b = 245
            border_color = f"#{r:02x}{g:02x}{b:02x}"

            self.canvas.itemconfig(self.outer_ring, outline=border_color, width=4)
        else:
            self.canvas.itemconfig(self.outer_ring, outline="#BAE6FD", width=3)

        self.window.after(16, self.animate_loop)

    def jalankan(self):
        self.window.mainloop()


if __name__ == "__main__":
    app = LightStopwatchApp()
    app.jalankan()