import tkinter as tk
from tkinter import colorchooser, messagebox, filedialog

class PaintApp:
    def __init__(self):
        self.window = tk.Tk()
        self.window.title("Paint App - Event Handling Demo")
        self.window.geometry("850x600")

        # Variabel untuk painting
        self.last_x = None
        self.last_y = None
        self.pen_color = "black"
        self.pen_size = 2
        self.is_drawing = False
        self.is_eraser = False
        self.saved_color = "black"

        # Variabel untuk Undo & Redo (menyimpan ID garis)
        self.history = []     # Menampung aksi menggambar/menghapus
        self.redo_stack = []  # Menampung aksi yang di-undo
        self.current_stroke = []

        self.buat_interface()
        self.bind_events()

    def buat_interface(self):
        # Frame untuk toolbar
        toolbar = tk.Frame(self.window, bg="lightgray", height=50)
        toolbar.pack(fill=tk.X, side=tk.TOP)
        toolbar.pack_propagate(False)

        # Canvas untuk menggambar
        self.canvas = tk.Canvas(
            self.window, 
            bg="white", 
            cursor="pencil"
        )
        self.canvas.pack(fill=tk.BOTH, expand=True)

        # --- Tombol Toolbar ---
        # Tombol Mode Pensil / Warna
        btn_color = tk.Button(
            toolbar,
            text="Pilih Warna",
            command=self.pilih_warna,
            bg="lightblue"
        )
        btn_color.pack(side=tk.LEFT, padx=3, pady=5)

        # Tombol Penghapus
        self.btn_eraser = tk.Button(
            toolbar,
            text="Penghapus",
            command=self.toggle_eraser,
            bg="lightgray"
        )
        self.btn_eraser.pack(side=tk.LEFT, padx=3, pady=5)

        # Tombol Undo & Redo
        btn_undo = tk.Button(toolbar, text="Undo (Ctrl+Z)", command=self.undo, bg="#e0e0e0")
        btn_undo.pack(side=tk.LEFT, padx=3, pady=5)

        btn_redo = tk.Button(toolbar, text="Redo (Ctrl+Y)", command=self.redo, bg="#e0e0e0")
        btn_redo.pack(side=tk.LEFT, padx=3, pady=5)

        # Label dan slider ukuran
        tk.Label(toolbar, text="Ukuran:", bg="lightgray").pack(side=tk.LEFT, padx=(5, 0))
        self.size_var = tk.IntVar(value=2)
        size_scale = tk.Scale(
            toolbar,
            from_=1,
            to=30,
            orient=tk.HORIZONTAL,
            variable=self.size_var,
            command=self.ubah_ukuran
        )
        size_scale.pack(side=tk.LEFT, padx=3)

        # Tombol clear
        btn_clear = tk.Button(
            toolbar,
            text="Clear",
            command=self.clear_canvas,
            bg="red",
            fg="white"
        )
        btn_clear.pack(side=tk.LEFT, padx=3, pady=5)

        # Label info status
        self.info_label = tk.Label(
            toolbar,
            text=f"Mode: Pensil | Warna: {self.pen_color} | Ukuran: {self.pen_size}",
            bg="lightgray"
        )
        self.info_label.pack(side=tk.RIGHT, padx=10)

    # --- Mode Penghapus & Warna ---
    def pilih_warna(self):
        """Event handler untuk memilih warna dan otomatis balik ke mode pensil"""
        color = colorchooser.askcolor(title="Pilih Warna Pen")
        if color[1]:
            self.pen_color = color[1]
            self.saved_color = color[1]
            self.is_eraser = False
            self.btn_eraser.config(bg="lightgray")
            self.canvas.config(cursor="pencil")
            self.update_info()

    def toggle_eraser(self):
        """Toggle antara mode Penghapus dan Pensil"""
        if not self.is_eraser:
            self.is_eraser = True
            self.saved_color = self.pen_color
            self.pen_color = "white"  # Warna canvas
            self.btn_eraser.config(bg="yellow")
            self.canvas.config(cursor="dotbox")
        else:
            self.is_eraser = False
            self.pen_color = self.saved_color
            self.btn_eraser.config(bg="lightgray")
            self.canvas.config(cursor="pencil")
        self.update_info()

    def ubah_ukuran(self, value):
        self.pen_size = int(value)
        self.update_info()

    def update_info(self):
        mode = "Penghapus" if self.is_eraser else "Pensil"
        warna_tampil = "Putih (Hapus)" if self.is_eraser else self.pen_color
        self.info_label.config(
            text=f"Mode: {mode} | Warna: {warna_tampil} | Ukuran: {self.pen_size}"
        )

    # --- Event Binding ---
    def bind_events(self):
        self.canvas.bind("<Button-1>", self.start_draw)
        self.canvas.bind("<B1-Motion>", self.draw)
        self.canvas.bind("<ButtonRelease-1>", self.stop_draw)
        self.canvas.bind("<Motion>", self.show_position)

        # Shortcut Keyboard Undo, Redo, Save, Open, New
        self.window.bind("<Control-z>", lambda e: self.undo())
        self.window.bind("<Control-y>", lambda e: self.redo())
        self.window.bind("<Control-s>", self.save_image)
        self.window.bind("<Control-o>", self.open_image)
        self.window.bind("<Control-n>", self.new_canvas)

        self.window.protocol("WM_DELETE_WINDOW", self.on_closing)

    # --- Menggambar & Event Mouse ---
    def start_draw(self, event):
        self.last_x = event.x
        self.last_y = event.y
        self.is_drawing = True
        self.current_stroke = []  # Reset stroke baru

    def draw(self, event):
        if self.is_drawing and self.last_x and self.last_y:
            line_id = self.canvas.create_line(
                self.last_x, self.last_y,
                event.x, event.y,
                width=self.pen_size,
                fill=self.pen_color,
                capstyle=tk.ROUND,
                smooth=tk.TRUE
            )
            self.current_stroke.append(line_id)
            self.last_x = event.x
            self.last_y = event.y

    def stop_draw(self, event):
        self.is_drawing = False
        self.last_x = None
        self.last_y = None
        if self.current_stroke:
            self.history.append(self.current_stroke)
            self.redo_stack.clear()  # Hapus redo stack kalau ada goresan baru

    def show_position(self, event):
        if hasattr(self, 'pos_label'):
            self.pos_label.destroy()
        self.pos_label = tk.Label(
            self.window,
            text=f"Posisi: ({event.x}, {event.y})",
            bg="yellow"
        )
        self.pos_label.place(x=event.x + 10, y=event.y + 10)
        self.window.after(1000, lambda: self.pos_label.destroy() if hasattr(self, 'pos_label') else None)

    # --- Fitur Undo & Redo ---
    def undo(self):
        """Membatalkan goresan terakhir"""
        if self.history:
            last_stroke = self.history.pop()
            for line_id in last_stroke:
                self.canvas.itemconfigure(line_id, state="hidden")
            self.redo_stack.append(last_stroke)

    def redo(self):
        """Mengembalikan goresan yang di-undo"""
        if self.redo_stack:
            restored_stroke = self.redo_stack.pop()
            for line_id in restored_stroke:
                self.canvas.itemconfigure(line_id, state="normal")
            self.history.append(restored_stroke)

    def clear_canvas(self):
        if messagebox.askyesno("Konfirmasi", "Hapus semua gambar?"):
            self.canvas.delete("all")
            self.history.clear()
            self.redo_stack.clear()

    # --- File Operations ---
    def save_image(self, event=None):
        filename = filedialog.asksaveasfilename(
            defaultextension=".ps",
            filetypes=[("PostScript files", "*.ps"), ("All files", "*.*")]
        )
        if filename:
            self.canvas.postscript(file=filename)
            messagebox.showinfo("Info", f"Gambar disimpan sebagai {filename}")

    def open_image(self, event=None):
        messagebox.showinfo("Info", "Fitur buka gambar belum diimplementasi")

    def new_canvas(self, event=None):
        if messagebox.askyesno("Canvas Baru", "Buat canvas baru? Gambar saat ini akan hilang."):
            self.canvas.delete("all")
            self.history.clear()
            self.redo_stack.clear()

    def on_closing(self):
        if messagebox.askokcancel("Keluar", "Yakin ingin keluar? Gambar yang belum disimpan akan hilang."):
            self.window.destroy()

    def jalankan(self):
        self.window.mainloop()

if __name__ == "__main__":
    app = PaintApp()
    app.jalankan()