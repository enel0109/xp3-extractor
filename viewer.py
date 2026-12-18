import os
import random
import tkinter as tk
from tkinter import filedialog, ttk
from PIL import Image, ImageTk

EXTS = (".png", ".jpg", ".jpeg", ".webp")

class SimpleViewer:
    def __init__(self, root):
        self.root = root
        self.root.title("シンプル CG ビューアー")
        self.root.geometry("1100x750")
        self.root.configure(bg="#111111")

        self.images = []
        self.index = 0
        self.playing = False
        self.timer_id = None
        self.fullscreen = False
        self.photo = None

        # 上部バー
        self.bar = tk.Frame(root, bg="#222222", pady=5)
        self.bar.pack(fill="x")

        tk.Button(self.bar, text="フォルダを開く", command=self.open_folder).pack(side="left", padx=6)
        tk.Button(self.bar, text="◀ 前", command=self.prev_img).pack(side="left", padx=2)
        tk.Button(self.bar, text="次 ▶", command=self.next_img).pack(side="left", padx=2)

        self.btn_play = tk.Button(self.bar, text="▶ スライドショー", command=self.toggle_play)
        self.btn_play.pack(side="left", padx=8)

        tk.Label(self.bar, text="間隔(秒):", bg="#222222", fg="white").pack(side="left")
        self.sec_var = tk.StringVar(value="3")
        ttk.Combobox(self.bar, textvariable=self.sec_var, values=["1", "2", "3", "5", "10"], width=4, state="readonly").pack(side="left", padx=4)

        tk.Button(self.bar, text="シャッフル", command=self.shuffle_imgs).pack(side="left", padx=6)
        tk.Button(self.bar, text="全画面 (F11)", command=self.toggle_fullscreen).pack(side="left", padx=6)

        self.info_var = tk.StringVar(value="フォルダを開いてください")
        tk.Label(self.bar, textvariable=self.info_var, bg="#222222", fg="#cccccc").pack(side="right", padx=10)

        # 画像表示エリア
        self.canvas = tk.Label(root, bg="#111111")
        self.canvas.pack(fill="both", expand=True)

        # キー操作
        root.bind("<Right>", lambda e: self.next_img())
        root.bind("<space>", lambda e: self.next_img())
        root.bind("<Left>", lambda e: self.prev_img())
        root.bind("<F11>", lambda e: self.toggle_fullscreen())
        root.bind("<Escape>", lambda e: self.exit_fullscreen())
        root.bind("<Configure>", self.on_resize)

    def open_folder(self):
        init_dir = r"C:\xp3_output" if os.path.isdir(r"C:\xp3_output") else None
        folder = filedialog.askdirectory(initialdir=init_dir)
        if not folder:
            return
        files = []
        for dirpath, _, filenames in os.walk(folder):
            for fn in sorted(filenames):
                if fn.lower().endswith(EXTS):
                    files.append(os.path.join(dirpath, fn))
        if not files:
            self.info_var.set("画像が見つかりませんでした")
            return
        self.images = files
        self.index = 0
        self.show_image()

    def show_image(self):
        if not self.images:
            return
        path = self.images[self.index]
        w = max(self.canvas.winfo_width(), 200)
        h = max(self.canvas.winfo_height(), 200)

        img = Image.open(path)
        img.thumbnail((w, h), Image.Resampling.LANCZOS)
        self.photo = ImageTk.PhotoImage(img)
        self.canvas.config(image=self.photo)

        name = os.path.basename(path)
        self.info_var.set(f"{self.index + 1} / {len(self.images)}  |  {name}")

    def next_img(self):
        if not self.images:
            return
        self.index = (self.index + 1) % len(self.images)
        self.show_image()
        if self.playing:
            self.schedule_next()

    def prev_img(self):
        if not self.images:
            return
        self.index = (self.index - 1) % len(self.images)
        self.show_image()

    def toggle_play(self):
        if not self.images:
            return
        self.playing = not self.playing
        if self.playing:
            self.btn_play.config(text="⏸ 停止")
            self.schedule_next()
        else:
            self.btn_play.config(text="▶ スライドショー")
            if self.timer_id:
                self.root.after_cancel(self.timer_id)
                self.timer_id = None

    def schedule_next(self):
        if self.timer_id:
            self.root.after_cancel(self.timer_id)
        ms = int(float(self.sec_var.get()) * 1000)
        self.timer_id = self.root.after(ms, self.next_img)

    def shuffle_imgs(self):
        if not self.images:
            return
        random.shuffle(self.images)
        self.index = 0
        self.show_image()

    def toggle_fullscreen(self):
        self.fullscreen = not self.fullscreen
        self.root.attributes("-fullscreen", self.fullscreen)
        if self.fullscreen:
            self.bar.pack_forget()
        else:
            self.bar.pack(fill="x", before=self.canvas)
        self.root.after(50, self.show_image)

    def exit_fullscreen(self):
        if self.fullscreen:
            self.toggle_fullscreen()

    def on_resize(self, event):
        if event.widget == self.root and self.images:
            self.show_image()

if __name__ == "__main__":
    root = tk.Tk()
    SimpleViewer(root)
    root.mainloop()