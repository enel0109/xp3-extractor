import os, re, shutil

TARGET = r"C:\wolf_output"

def get_folder(name):
    stem = os.path.splitext(name)[0]
    m = re.match(r"^([^\d]+)", stem)
    group = m.group(1).rstrip("-_ ") if m else "other"
    return group or "other"

count = 0
for fname in os.listdir(TARGET):
    src = os.path.join(TARGET, fname)
    if not os.path.isfile(src):
        continue
    if not fname.lower().endswith((".png", ".jpg", ".jpeg", ".bmp")):
        continue
    dst_dir = os.path.join(TARGET, get_folder(fname))
    os.makedirs(dst_dir, exist_ok=True)
    shutil.move(src, os.path.join(dst_dir, fname))
    count += 1

print(f"仕分け完了: {count}件をフォルダ分けしました！")