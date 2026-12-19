import os, struct, sys

KEY = bytes.fromhex("c7 05 ca 7d 8d e3 de f1 d9 0c 85 f4")

def xor_fast(raw, shift):
    size = len(raw)
    k = KEY[shift:] + KEY[:shift]
    mask = (k * ((size // 12) + 1))[:size]
    return (int.from_bytes(raw, "little") ^ int.from_bytes(mask, "little")).to_bytes(size, "little")

def extract_wolf(wolf_path, out_dir=r"C:\wolf_output", limit=None):
    os.makedirs(out_dir, exist_ok=True)
    with open(wolf_path, "rb") as f:
        hdr = bytes(b ^ KEY[i % 12] for i, b in enumerate(f.read(48)))
        magic, ver, idx_size = struct.unpack_from("<2sHI", hdr, 0)
        data_off, idx_off, file_off, dir_off = struct.unpack_from("<QQQQ", hdr, 8)

        f.seek(idx_off)
        idx = bytes(b ^ KEY[i % 12] for i, b in enumerate(f.read(idx_size)))

        count, seen = 0, set()
        for pos in range(file_off, dir_off, 64):
            name_pos, attr, _, _, _, d_off, size, comp = struct.unpack_from("<8Q", idx, pos)
            if attr & 0x10 or comp != 0xFFFFFFFFFFFFFFFF:
                continue
            slen = struct.unpack_from("<H", idx, name_pos)[0] * 4
            name = idx[name_pos + 4 + slen:].split(b"\x00", 1)[0].decode("cp932", errors="replace")
            if not name.lower().endswith((".png", ".jpg", ".jpeg", ".bmp")):
                continue

            f.seek(data_off + d_off)
            dec = xor_fast(f.read(size), size % 12)

            if name in seen:
                base, ext = os.path.splitext(name)
                name = f"{base}_{count}{ext}"
            seen.add(name)

            with open(os.path.join(out_dir, name), "wb") as out:
                out.write(dec)
            count += 1
            if count % 300 == 0:
                print(f"{count}件 完了...")
            if limit and count >= limit:
                break
        print(f"全件完了: {count}件を {out_dir} に保存しました！")

if __name__ == "__main__":
    extract_wolf(sys.argv[1])