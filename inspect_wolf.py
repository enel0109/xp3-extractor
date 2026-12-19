import struct, sys

KEY = bytes.fromhex("c7 05 ca 7d 8d e3 de f1 d9 0c 85 f4")

with open(sys.argv[1], "rb") as f:
    hdr = bytes(b ^ KEY[i % 12] for i, b in enumerate(f.read(48)))
    magic, ver, idx_size = struct.unpack_from("<2sHI", hdr, 0)
    data_off, idx_off, file_off, dir_off = struct.unpack_from("<QQQQ", hdr, 8)
    print(f"形式: {magic}, Ver: {ver}, 目次サイズ: {idx_size}")

    f.seek(idx_off)
    idx = bytes(b ^ KEY[i % 12] for i, b in enumerate(f.read(idx_size)))

files = []
for pos in range(file_off, dir_off, 64):
    name_pos, attr, _, _, _, d_off, size, comp = struct.unpack_from("<8Q", idx, pos)
    if attr & 0x10:
        continue
    slen = struct.unpack_from("<H", idx, name_pos)[0] * 4
    name = idx[name_pos + 4 + slen:].split(b"\x00", 1)[0].decode("cp932", errors="replace")
    files.append((name, size, comp != 0xFFFFFFFFFFFFFFFF))

print(f"ファイル数: {len(files)}件")
for name, size, is_comp in files[:15]:
    print(f"  {name} ({size:,} bytes, {'圧縮あり' if is_comp else '無圧縮'})")