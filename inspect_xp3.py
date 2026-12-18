import struct
import zlib
import sys
from collections import Counter

def read_xp3_index(filepath):
    with open(filepath, "rb") as f:
        magic = f.read(11)
        if magic[:3] != b"XP3":
            raise ValueError("XP3形式ではないか、暗号化されています")

        index_offset = struct.unpack("<Q", f.read(8))[0]
        f.seek(index_offset)
        flag = f.read(1)
        if flag == b"\x80":
            f.seek(index_offset + 9)
            index_offset = struct.unpack("<Q", f.read(8))[0]
            f.seek(index_offset)
            flag = f.read(1)

        if flag == b"\x01":
            comp_size, _ = struct.unpack("<QQ", f.read(16))
            return zlib.decompress(f.read(comp_size))
        elif flag == b"\x00":
            orig_size = struct.unpack("<Q", f.read(8))[0]
            return f.read(orig_size)
        else:
            raise ValueError(f"不明なフラグ: {flag}")

def parse_filenames(raw_index):
    pos = 0
    names = []
    while pos < len(raw_index):
        tag = raw_index[pos:pos+4]
        size = struct.unpack("<Q", raw_index[pos+4:pos+12])[0]
        chunk_end = pos + 12 + size

        if tag == b"File":
            sub_pos = pos + 12
            while sub_pos < chunk_end:
                sub_tag = raw_index[sub_pos:sub_pos+4]
                sub_size = struct.unpack("<Q", raw_index[sub_pos+4:sub_pos+12])[0]
                sub_data = raw_index[sub_pos+12:sub_pos+12+sub_size]
                if sub_tag == b"info":
                    name_len = struct.unpack("<H", sub_data[20:22])[0]
                    name = sub_data[22:22 + name_len * 2].decode("utf-16-le", errors="replace")
                    names.append(name)
                sub_pos += 12 + sub_size

        pos = chunk_end
    return names

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("使い方: py inspect_xp3.py <data.xp3のパス>")
        sys.exit(1)

    raw_index = read_xp3_index(sys.argv[1])
    names = parse_filenames(raw_index)
    print(f"合計ファイル数: {len(names)} 件")

    exts = Counter(n.rsplit(".", 1)[-1].lower() if "." in n else "(なし)" for n in names)
    print("拡張子の内訳:", dict(exts.most_common(15)))

    print("\n--- 最初の15件 ---")
    for n in names[:15]:
        print(" ", n)