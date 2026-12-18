import os
import zlib
import threading
import subprocess
import tkinter as tk
from tkinter import filedialog, messagebox
from extract_xp3 import read_xp3_index, parse_entries

def guess_title(xp3_path):
    parent = os.path.dirname(os.path.abspath(xp3_path))
    folder_name = os.path.basename(parent)
    if folder_name.lower() == "data":
        grandparent = os.path.basename(os.path.dirname(parent))
        if grandparent:
            return grandparent
    return folder_name or os.path.splitext(os.path.basename(xp3_path))[0]

class Xp3App:
    def __init__(self, root):
        self.root = root
        self.root.title("XP3 CG抽出ツール")
        self.root.geometry("500x220")

        tk.Label(root, text="1. .xp3 ファイルを選択").pack(anchor="w", padx=15, pady=(15, 5))

        frame = tk.Frame(root)
        frame.pack(fill="x", padx=15)
        self.path_var = tk.StringVar()
        tk.Entry(frame, textvariable=self.path_var).pack(side="left", fill="x", expand=True)
        tk.Button(frame, text="参照...", command=self.browse_file).pack(side="left", padx=(5, 0))

        self.btn_run = tk.Button(root, text="CGを抽出する", command=self.start_extract, height=2, bg="#2563eb", fg="white")
        self.btn_run.pack(fill="x", padx=15, pady=15)

        self.status_var = tk.StringVar(value="準備OK！ファイルを選んでください")
        tk.Label(root, textvariable=self.status_var, fg="#333").pack(anchor="w", padx=15)

    def browse_file(self):
        path = filedialog.askopenfilename(filetypes=[("XP3ファイル", "*.xp3"), ("すべて", "*.*")])
        if path:
            self.path_var.set(path)

    def start_extract(self):
        xp3_path = self.path_var.get().strip().strip('"')
        if not os.path.isfile(xp3_path):
            messagebox.showerror("エラー", "正しい .xp3 ファイルを選んでください")
            return
        self.btn_run.config(state="disabled")
        self.status_var.set("目次を読み込み中...")
        threading.Thread(target=self.run_extract, args=(xp3_path,), daemon=True).start()

    def run_extract(self, xp3_path):
        try:
            title = guess_title(xp3_path)
            out_dir = os.path.join(r"C:\xp3_output", title)

            with open(xp3_path, "rb") as f:
                raw_index = read_xp3_index(f)
                entries = parse_entries(raw_index)

                images = [e for e in entries if "." in e[0] and e[0].rsplit(".", 1)[-1].lower() in ("png", "jpg", "jpeg")]
                total = len(images)

                for i, (name, enc_flag, segments) in enumerate(images, 1):
                    data = bytearray()
                    for s_flags, offset, orig_sz, arch_sz in segments:
                        f.seek(offset)
                        chunk = f.read(arch_sz)
                        if s_flags & 1:
                            chunk = zlib.decompress(chunk)
                        data.extend(chunk)

                    save_path = os.path.join(out_dir, name.replace("/", os.sep))
                    os.makedirs(os.path.dirname(save_path), exist_ok=True)
                    with open(save_path, "wb") as out_f:
                        out_f.write(data)

                    if i % 20 == 0 or i == total:
                        self.root.after(0, self.status_var.set, f"抽出中... {i} / {total} 枚")

            self.root.after(0, self.on_done, out_dir, total)
        except Exception as e:
            self.root.after(0, self.on_error, str(e))

    def on_done(self, out_dir, total):
        self.btn_run.config(state="normal")
        self.status_var.set(f"完了！ {total} 枚を保存しました")
        if messagebox.askyesno("完了", f"{total} 枚の画像を抽出しました！\nフォルダを開きますか？"):
            subprocess.Popen(["explorer", out_dir])

    def on_error(self, msg):
        self.btn_run.config(state="normal")
        self.status_var.set("エラーが発生しました")
        messagebox.showerror("エラー", msg)

if __name__ == "__main__":
    root = tk.Tk()
    Xp3App(root)
    root.mainloop()