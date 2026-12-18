import os
import struct
import zlib
import sys

def read_xp3_index(f):
    magic = f.read(11)
    if magic[:3] != b"XP3":
        raise ValueError("XP3形式ではありません")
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
    raise ValueError(f"不明なフラグ: {flag}")

def parse_entries(raw_index):
    pos = 0
    entries = []
    while pos < len(raw_index):
        tag = raw_index[pos:pos+4]
        size = struct.unpack("<Q", raw_index[pos+4:pos+12])[0]
        chunk_end = pos + 12 + size
        if tag == b"File":
            name, segments, enc_flag = None, [], 0
            sub_pos = pos + 12
            while sub_pos < chunk_end:
                sub_tag = raw_index[sub_pos:sub_pos+4]
                sub_size = struct.unpack("<Q", raw_index[sub_pos+4:sub_pos+12])[0]
                sub_data = raw_index[sub_pos+12:sub_pos+12+sub_size]
                if sub_tag == b"info":
                    enc_flag = struct.unpack("<I", sub_data[0:4])[0]
                    name_len = struct.unpack("<H", sub_data[20:22])[0]
                    name = sub_data[22:22 + name_len * 2].decode("utf-16-le", errors="replace")
                elif sub_tag == b"segm":
                    for i in range(0, len(sub_data), 28):
                        s_flags, offset, orig_sz, arch_sz = struct.unpack("<IQQQ", sub_data[i:i+28])
                        segments.append((s_flags, offset, orig_sz, arch_sz))
                sub_pos += 12 + sub_size
            if name and segments:
                entries.append((name, enc_flag, segments))
        pos = chunk_end
    return entries

def extract_images(xp3_path, out_dir, limit=5):
    with open(xp3_path, "rb") as f:
        raw_index = read_xp3_index(f)
        entries = parse_entries(raw_index)

        count = 0
        for name, enc_flag, segments in entries:
            ext = name.rsplit(".", 1)[-1].lower() if "." in name else ""
            if ext not in ("png", "jpg", "jpeg"):
                continue

            data = bytearray()
            for s_flags, offset, orig_sz, arch_sz in segments:
                f.seek(offset)
                chunk = f.read(arch_sz)
                if s_flags & 1:  # zlib圧縮あり
                    chunk = zlib.decompress(chunk)
                data.extend(chunk)

            save_path = os.path.join(out_dir, name.replace("/", os.sep))
            os.makedirs(os.path.dirname(save_path), exist_ok=True)
            with open(save_path, "wb") as out_f:
                out_f.write(data)

            print(f"[{count+1}] {name} (暗号化フラグ:{enc_flag}, 先頭:{bytes(data[:4])})")
            count += 1
            if limit and count >= limit:
                break

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("使い方: py extract_xp3.py <data.xp3のパス>")
        sys.exit(1)
    extract_images(sys.argv[1], r"C:\xp3_output", limit=None)