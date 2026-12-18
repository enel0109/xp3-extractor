import struct
import zlib
import sys

def inspect_xp3(filepath):
    with open(filepath, "rb") as f:
        # 1. 先頭11バイトが「XP3」の目印か確認
        magic = f.read(11)
        print("先頭バイト:", magic)
        if magic[:3] != b"XP3":
            print("XP3形式ではないか、先頭が暗号化されています")
            return

        # 2. 次の8バイトが「目次(インデックス)の位置」
        index_offset = struct.unpack("<Q", f.read(8))[0]
        print(f"目次の位置: {index_offset} バイト目")

        f.seek(index_offset)
        flag = f.read(1)
        if flag == b"\x80":
            f.seek(index_offset + 9)
            index_offset = struct.unpack("<Q", f.read(8))[0]
            f.seek(index_offset)
            flag = f.read(1)

        # 3. 目次データの圧縮サイズと元のサイズを読む
        if flag == b"\x01":  # zlib圧縮されている
            comp_size, orig_size = struct.unpack("<QQ", f.read(16))
            print(f"目次(圧縮): {comp_size}B -> 展開後: {orig_size}B")
            raw_index = zlib.decompress(f.read(comp_size))
        elif flag == b"\x00":  # 非圧縮
            orig_size = struct.unpack("<Q", f.read(8))[0]
            raw_index = f.read(orig_size)
        else:
            print(f"不明なフラグです: {flag}")
            return

        print("目次の読み込み成功！先頭:", raw_index[:60])

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("使い方: python inspect_xp3.py <data.xp3のパス>")
    else:
        inspect_xp3(sys.argv[1])