import random
import time
import tkinter as tk
from tkinter import messagebox, ttk


class ModernQuizApp:

    def __init__(self):
        self.window = tk.Tk()
        self.window.title("Quiz Interaktif Modern")
        self.window.geometry("750x680")
        self.window.configure(bg="#F1F5F9")  # Light Slate Background
        self.window.resizable(False, False)

        # 1. Data Quiz (10 Soal)
        self.questions = [
            {
                "question": "Apa itu event-driven programming?",
                "options": [
                    "Program yang berjalan berurutan",
                    "Program yang merespons kejadian (event)",
                    "Program tanpa antarmuka GUI",
                    "Program khusus berbasis web",
                ],
                "correct": 1,
            },
            {
                "question": "Widget Tkinter apa yang digunakan untuk menerima input teks satu baris?",
                "options": ["Text", "Label", "Entry", "Button"],
                "correct": 2,
            },
            {
                "question": "Method apa yang digunakan untuk memulai loop utama antarmuka Tkinter?",
                "options": ["run()", "start()", "mainloop()", "execute()"],
                "correct": 2,
            },
            {
                "question": "Bagaimana cara menghubungkan event klik tombol dengan fungsi di Tkinter?",
                "options": [
                    "Menggunakan atribut command",
                    "Menggunakan method bind() saja",
                    "Menggunakan event_add()",
                    "Semua jawaban A dan B benar",
                ],
                "correct": 3,
            },
            {
                "question": "Variabel kontrol Tkinter khusus untuk nilai integer dalam Radiobutton adalah...",
                "options": [
                    "StringVar()",
                    "IntVar()",
                    "BooleanVar()",
                    "DoubleVar()",
                ],
                "correct": 1,
            },
            {
                "question": "Modul bawaan Python yang digunakan untuk membuat dialog pesan seperti info/error adalah...",
                "options": ["messagebox", "dialogbox", "alert", "win32gui"],
                "correct": 0,
            },
            {
                "question": "Fungsi utama dari Canvas pada Tkinter adalah...",
                "options": [
                    "Membuat tabel data",
                    "Menggambar grafik, animasi, dan bentuk geometri",
                    "Menampilkan teks panjang",
                    "Membuat menu drop-down",
                ],
                "correct": 1,
            },
            {
                "question": "Method after() pada Tkinter digunakan untuk...",
                "options": [
                    "Menutup aplikasi",
                    "Penjadwalan eksekusi fungsi setelah interval waktu tertentu",
                    "Menghapus widget",
                    "Mengurutkan elemen",
                ],
                "correct": 1,
            },
            {
                "question": "Sifat unik dari Radiobutton yang berada dalam satu group variable adalah...",
                "options": [
                    "Dapat dipilih semuanya",
                    "Hanya satu pilihan yang bisa aktif pada satu waktu",
                    "Tidak bisa di-click",
                    "Otomatis terisi teks",
                ],
                "correct": 1,
            },
            {
                "question": "Geometry manager di Tkinter yang mengatur posisi berdasarkan grid/tabel adalah...",
                "options": ["pack()", "place()", "grid()", "align()"],
                "correct": 2,
            },
        ]

        # State Management
        self.current_question = 0
        self.score = 0
        self.time_limit = 20  # detik per soal
        self.time_left = self.time_limit
        self.timer_job = None
        self.selected_answer = tk.IntVar(value=-1)

        # Riwayat Jawaban User untuk Kunci Pembahasan
        # Format item: {"question": str, "user_ans": int, "correct_ans": int}
        self.user_history = []

        self.setup_styles()
        self.buat_interface()
        self.setup_keyboard_shortcuts()

        # Mulai Quiz
        self.reset_quiz_data()

    def setup_styles(self):
        self.style = ttk.Style()
        self.style.theme_use("clam")

        # Custom Progressbar Style
        self.style.configure(
            "Custom.Horizontal.TProgressbar",
            thickness=8,
            troughcolor="#E2E8F0",
            background="#6366F1",
            bordercolor="#E2E8F0",
        )

    def buat_interface(self):
        # Container Utama
        self.container = tk.Frame(self.window, bg="#F1F5F9")
        self.container.pack(fill=tk.BOTH, expand=True, padx=25, pady=20)

        # ---------------------------------------------------------
        # HEADER SECTION (Score, Timer, Progress)
        # ---------------------------------------------------------
        self.header_frame = tk.Frame(self.container, bg="#F1F5F9")
        self.header_frame.pack(fill=tk.X, pady=(0, 10))

        # Top Bar Info
        top_bar = tk.Frame(self.header_frame, bg="#F1F5F9")
        top_bar.pack(fill=tk.X, pady=(0, 5))

        self.score_label = tk.Label(
            top_bar,
            text="SKOR: 0",
            font=("Helvetica", 11, "bold"),
            fg="#4338CA",
            bg="#F1F5F9",
        )
        self.score_label.pack(side=tk.LEFT)

        self.timer_label = tk.Label(
            top_bar,
            text="⏱️ 20s",
            font=("Helvetica", 11, "bold"),
            fg="#EF4444",
            bg="#F1F5F9",
        )
        self.timer_label.pack(side=tk.RIGHT)

        # Progress Bar & Counter
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(
            self.header_frame,
            variable=self.progress_var,
            maximum=len(self.questions),
            style="Custom.Horizontal.TProgressbar",
        )
        self.progress_bar.pack(fill=tk.X, pady=2)

        self.progress_label = tk.Label(
            self.header_frame,
            text="Soal 1 dari 10",
            font=("Helvetica", 9),
            fg="#64748B",
            bg="#F1F5F9",
        )
        self.progress_label.pack(anchor="e")

        # ---------------------------------------------------------
        # MAIN QUESTION CARD
        # ---------------------------------------------------------
        self.card_frame = tk.Frame(
            self.container,
            bg="#FFFFFF",
            highlightthickness=1,
            highlightbackground="#CBD5E1",
        )
        self.card_frame.pack(fill=tk.BOTH, expand=True, pady=10)

        # Soal Teks
        self.question_label = tk.Label(
            self.card_frame,
            text="",
            font=("Helvetica", 12, "bold"),
            fg="#0F172A",
            bg="#FFFFFF",
            wraplength=640,
            justify="left",
            anchor="w",
        )
        self.question_label.pack(fill=tk.X, padx=25, pady=(25, 15))

        # Opsi Pilihan Ganda Container
        self.options_frame = tk.Frame(self.card_frame, bg="#FFFFFF")
        self.options_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 20))

        self.radio_buttons = []
        self.radio_frames = []

        for i in range(4):
            # Frame wrapper per pilihan untuk styling interaktif
            rf = tk.Frame(
                self.options_frame,
                bg="#F8FAFC",
                highlightthickness=1,
                highlightbackground="#E2E8F0",
            )
            rf.pack(fill=tk.X, pady=5)

            rb = tk.Radiobutton(
                rf,
                text="",
                value=i,
                variable=self.selected_answer,
                font=("Helvetica", 10),
                bg="#F8FAFC",
                fg="#334155",
                activebackground="#F8FAFC",
                selectcolor="#F8FAFC",
                anchor="w",
                padx=15,
                pady=10,
                cursor="hand2",
                command=self.on_option_select,
            )
            rb.pack(fill=tk.X)

            self.radio_buttons.append(rb)
            self.radio_frames.append(rf)

        # ---------------------------------------------------------
        # FOOTER ACTION BUTTONS
        # ---------------------------------------------------------
        self.action_frame = tk.Frame(self.container, bg="#F1F5F9")
        self.action_frame.pack(fill=tk.X, pady=(10, 0))

        self.skip_btn = tk.Button(
            self.action_frame,
            text="LEWATI (Esc)",
            font=("Helvetica", 10, "bold"),
            bg="#E2E8F0",
            fg="#475569",
            activebackground="#CBD5E1",
            activeforeground="#334155",
            bd=0,
            padx=20,
            pady=10,
            cursor="hand2",
            command=self.skip_question,
        )
        self.skip_btn.pack(side=tk.LEFT)

        self.submit_btn = tk.Button(
            self.action_frame,
            text="JAWAB (Enter)",
            font=("Helvetica", 10, "bold"),
            bg="#6366F1",  # Indigo Accent
            fg="white",
            activebackground="#4F46E5",
            activeforeground="white",
            bd=0,
            padx=20,
            pady=10,
            cursor="hand2",
            command=self.submit_answer,
        )
        self.submit_btn.pack(side=tk.RIGHT)

        # ---------------------------------------------------------
        # RESULT & ANSWER KEY VIEW (Hidden by Default)
        # ---------------------------------------------------------
        self.result_frame = tk.Frame(self.container, bg="#F1F5F9")

    def setup_keyboard_shortcuts(self):
        self.window.bind("<Return>", lambda e: self.submit_answer())
        self.window.bind("<Escape>", lambda e: self.skip_question())

    def reset_quiz_data(self):
        random.shuffle(self.questions)
        self.current_question = 0
        self.score = 0
        self.user_history.clear()

        # Swapping Frame (jika dari menu hasil kembali ke quiz)
        self.result_frame.pack_forget()
        self.header_frame.pack(fill=tk.X, pady=(0, 10))
        self.card_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        self.action_frame.pack(fill=tk.X, pady=(10, 0))

        self.score_label.config(text="SKOR: 0")
        self.load_question()
        self.start_timer()

    def load_question(self):
        q_data = self.questions[self.current_question]

        # Update Progress
        self.progress_var.set(self.current_question)
        self.progress_label.config(
            text=f"Soal {self.current_question + 1} dari {len(self.questions)}"
        )

        # Reset state & visual kartu
        self.selected_answer.set(-1)
        self.card_frame.config(bg="#FFFFFF", highlightbackground="#CBD5E1")
        self.question_label.config(
            text=f"{self.current_question + 1}. {q_data['question']}",
            bg="#FFFFFF",
            fg="#0F172A",
        )
        self.options_frame.config(bg="#FFFFFF")

        # Load opsi ke Radiobutton
        labels = ["A. ", "B. ", "C. ", "D. "]
        for i, option in enumerate(q_data["options"]):
            self.radio_frames[i].config(
                bg="#F8FAFC", highlightbackground="#E2E8F0"
            )
            self.radio_buttons[i].config(
                text=labels[i] + option,
                bg="#F8FAFC",
                fg="#334155",
                selectcolor="#F8FAFC",
                state=tk.NORMAL,
            )

        # Reset & Start Timer
        self.time_left = self.time_limit
        self.timer_label.config(text=f"⏱️ {self.time_left}s", fg="#EF4444")

    def on_option_select(self):
        """Efek visual saat user memilih salah satu opsi"""
        chosen = self.selected_answer.get()
        for i, rf in enumerate(self.radio_frames):
            if i == chosen:
                rf.config(bg="#EEF2FF", highlightbackground="#818CF8")
                self.radio_buttons[i].config(
                    bg="#EEF2FF", selectcolor="#EEF2FF"
                )
            else:
                rf.config(bg="#F8FAFC", highlightbackground="#E2E8F0")
                self.radio_buttons[i].config(
                    bg="#F8FAFC", selectcolor="#F8FAFC"
                )

    def start_timer(self):
        if self.timer_job:
            self.window.after_cancel(self.timer_job)

        def count_down():
            if self.time_left > 0:
                self.time_left -= 1
                self.timer_label.config(text=f"⏱️ {self.time_left}s")

                if self.time_left <= 5:
                    self.timer_label.config(fg="#DC2626")

                self.timer_job = self.window.after(1000, count_down)
            else:
                # Waktu Habis -> Auto Skip
                self.process_answer(chosen_idx=-1, is_timeout=True)

        self.timer_job = self.window.after(1000, count_down)

    def submit_answer(self):
        chosen = self.selected_answer.get()
        if chosen == -1:
            messagebox.showwarning(
                "Peringatan", "Pilih salah satu jawaban terlebih dahulu!"
            )
            return

        self.process_answer(chosen_idx=chosen)

    def skip_question(self):
        self.process_answer(chosen_idx=-1)

    def process_answer(self, chosen_idx, is_timeout=False):
        if self.timer_job:
            self.window.after_cancel(self.timer_job)

        correct_idx = self.questions[self.current_question]["correct"]
        is_correct = chosen_idx == correct_idx

        # Update Skor
        if is_correct:
            self.score += 10
            self.score_label.config(text=f"SKOR: {self.score}")

        # Simpan History Jawaban
        self.user_history.append(
            {
                "question": self.questions[self.current_question]["question"],
                "options": self.questions[self.current_question]["options"],
                "user_ans": chosen_idx,
                "correct_ans": correct_idx,
            }
        )

        # Tampilkan Animasi Feedback
        self.animate_feedback(is_correct, chosen_idx, correct_idx, is_timeout)

    def animate_feedback(
        self, is_correct, chosen_idx, correct_idx, is_timeout
    ):
        """Animasi kilasan warna hijau (benar) atau merah (salah)"""
        bg_color = "#DCFCE7" if is_correct else "#FEE2E2"
        border_color = "#22C55E" if is_correct else "#EF4444"

        self.card_frame.config(bg=bg_color, highlightbackground=border_color)
        self.question_label.config(
            bg=bg_color, fg="#15803D" if is_correct else "#B91C1C"
        )
        self.options_frame.config(bg=bg_color)

        for i, rf in enumerate(self.radio_frames):
            if i == correct_idx:
                rf.config(bg="#BBF7D0", highlightbackground="#16A34A")
                self.radio_buttons[i].config(
                    bg="#BBF7D0", selectcolor="#BBF7D0"
                )
            elif i == chosen_idx and not is_correct:
                rf.config(bg="#FECDD3", highlightbackground="#E11D48")
                self.radio_buttons[i].config(
                    bg="#FECDD3", selectcolor="#FECDD3"
                )
            else:
                rf.config(bg=bg_color, highlightbackground=bg_color)
                self.radio_buttons[i].config(bg=bg_color, selectcolor=bg_color)

        # Tunda 700ms lalu pindah ke soal berikutnya
        self.window.after(700, self.next_question)

    def next_question(self):
        self.current_question += 1

        if self.current_question < len(self.questions):
            self.load_question()
            self.start_timer()
        else:
            self.show_result_page()

    # ---------------------------------------------------------
    # HALAMAN HASIL AKHIR & KUNCI JAWABAN
    # ---------------------------------------------------------
    def show_result_page(self):
        if self.timer_job:
            self.window.after_cancel(self.timer_job)

        # Sembunyikan Frame Quiz Utama
        self.header_frame.pack_forget()
        self.card_frame.pack_forget()
        self.action_frame.pack_forget()

        # Reset & Tampilkan Result Frame
        for widget in self.result_frame.winfo_children():
            widget.destroy()

        self.result_frame.pack(fill=tk.BOTH, expand=True)

        # Header Hasil Ringkasan
        max_score = len(self.questions) * 10
        percentage = (self.score / max_score) * 100

        summary_card = tk.Frame(
            self.result_frame,
            bg="#FFFFFF",
            highlightthickness=1,
            highlightbackground="#CBD5E1",
        )
        summary_card.pack(fill=tk.X, pady=(0, 15), ipady=10)

        title_res = tk.Label(
            summary_card,
            text="HASIL QUIZ SELESAI",
            font=("Helvetica", 14, "bold"),
            fg="#4338CA",
            bg="#FFFFFF",
        )
        title_res.pack(pady=(10, 5))

        score_res = tk.Label(
            summary_card,
            text=f"{self.score} / {max_score}",
            font=("Helvetica", 28, "bold"),
            fg="#0F172A",
            bg="#FFFFFF",
        )
        score_res.pack()

        pct_res = tk.Label(
            summary_card,
            text=f"Akurasi: {percentage:.0f}%",
            font=("Helvetica", 10, "bold"),
            fg="#16A34A" if percentage >= 70 else "#DC2626",
            bg="#FFFFFF",
        )
        pct_res.pack(pady=(0, 10))

        # Judul Kunci Jawaban
        key_header = tk.Label(
            self.result_frame,
            text="KUNCI JAWABAN & PEMBAHASAN",
            font=("Helvetica", 11, "bold"),
            fg="#475569",
            bg="#F1F5F9",
        )
        key_header.pack(anchor="w", pady=(0, 5))

        # Scrollable Area Kunci Jawaban
        list_container = tk.Frame(self.result_frame, bg="#F1F5F9")
        list_container.pack(fill=tk.BOTH, expand=True)

        canvas = tk.Canvas(
            list_container, bg="#F1F5F9", highlightthickness=0
        )
        scrollbar = ttk.Scrollbar(
            list_container, orient="vertical", command=canvas.yview
        )
        scrollable_frame = tk.Frame(canvas, bg="#F1F5F9")

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all")),
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Populate Items Kunci Jawaban
        for idx, item in enumerate(self.user_history, start=1):
            q_card = tk.Frame(
                scrollable_frame,
                bg="#FFFFFF",
                bd=1,
                relief="solid",
            )
            q_card.pack(fill=tk.X, pady=4, padx=2)

            q_title = tk.Label(
                q_card,
                text=f"{idx}. {item['question']}",
                font=("Helvetica", 10, "bold"),
                fg="#0F172A",
                bg="#FFFFFF",
                anchor="w",
                justify="left",
                wraplength=620,
            )
            q_title.pack(fill=tk.X, padx=10, pady=(8, 4))

            # Info Jawaban User vs Jawaban Benar
            user_ans_str = (
                item["options"][item["user_ans"]]
                if item["user_ans"] != -1
                else "(Tidak Dijawab/Lewat)"
            )
            correct_ans_str = item["options"][item["correct_ans"]]

            is_user_correct = item["user_ans"] == item["correct_ans"]

            ans_user_label = tk.Label(
                q_card,
                text=f"Jawaban Anda: {user_ans_str}",
                font=("Helvetica", 9),
                fg="#16A34A" if is_user_correct else "#DC2626",
                bg="#FFFFFF",
                anchor="w",
            )
            ans_user_label.pack(fill=tk.X, padx=10)

            if not is_user_correct:
                ans_correct_label = tk.Label(
                    q_card,
                    text=f"Kunci Jawaban: {correct_ans_str}",
                    font=("Helvetica", 9, "bold"),
                    fg="#2563EB",
                    bg="#FFFFFF",
                    anchor="w",
                )
                ans_correct_label.pack(fill=tk.X, padx=10, pady=(0, 6))

        # Tombol Ulangi Quiz
        restart_btn = tk.Button(
            self.result_frame,
            text="COBA QUIZ LAGI",
            font=("Helvetica", 11, "bold"),
            bg="#6366F1",
            fg="white",
            activebackground="#4F46E5",
            activeforeground="white",
            bd=0,
            pady=10,
            cursor="hand2",
            command=self.reset_quiz_data,
        )
        restart_btn.pack(fill=tk.X, pady=(10, 0))

    def jalankan(self):
        self.window.mainloop()


if __name__ == "__main__":
    app = ModernQuizApp()
    app.jalankan()