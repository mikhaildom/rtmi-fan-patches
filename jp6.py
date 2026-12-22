"""Панорамы Kheops .jp6 (куб из 6 граней JPEG).
Заголовок: 'JP6\\0', u16 1, u16 2, u16 ширина, u16 высота, u16 ?, u16 16, u16 0;
с 0x12 — 6 записей по 16 байт: u32 смещение, u32 размер куска, u32 флаг (0x41,0x42,0x44,0x48,0x50,0x60), u32 16.
Кусок: 'JPG\\0' + u32 длина JPEG + JPEG.
  python jp6.py unpack файл.jp6 папка
  python jp6.py pack   исходный.jp6 папка новый.jp6   (грани face0..5.jpg из папки; размер берётся из картинок)
"""
import sys, struct, os

def parse(d):
    # заголовок 'JP6\0' + 5 x u16 (1, 2, ширина, высота, ?), затем 6 записей: u32 16, u32 смещение, u32 размер (JPEG+8), u32 флаг
    assert d[:4] == b'JP6\x00'
    head = list(struct.unpack_from('<5H', d, 4))
    faces = []; ends = []
    for i in range(6):
        x, off, size, flag = struct.unpack_from('<4I', d, 0x0e + 16 * i)
        assert d[off:off + 4] == b'JPG\x00', (i, d[off:off + 4])
        n = struct.unpack_from('<I', d, off + 4)[0]
        faces.append((x, flag, d[off + 8:off + 4 + n], d[off + 4 + n:off + size])); ends.append(off + size)  # u32 n = длина JPEG + 4; после JPEG во 2-й части маска 'AL'
    first = min(struct.unpack_from('<I', d, 0x12 + 16 * i)[0] for i in range(6))
    return head, faces, d[0x0e + 96:first], d[max(ends):]

def build(head, faces, gap, tail):
    hdr_len = 0x0e + 96 + len(gap)
    body = bytearray(); table = bytearray()
    for x, flag, jpg, extra in faces:
        off = hdr_len + len(body)
        table += struct.pack('<4I', x, off, len(jpg) + 8 + len(extra), flag)
        body += b'JPG\x00' + struct.pack('<I', len(jpg) + 4) + jpg + extra
    return b'JP6\x00' + struct.pack('<5H', *head) + table + gap + body + tail

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    a = sys.argv[1:]
    d = open(a[1], 'rb').read()
    head, faces, gap, tail = parse(d)
    assert build(head, faces, gap, tail) == d, 'пересборка не совпала с оригиналом'
    if a[0] == 'unpack':
        os.makedirs(a[2], exist_ok=True)
        for i, (x, flag, jpg, extra) in enumerate(faces):
            open(os.path.join(a[2], f'face{i}.jpg'), 'wb').write(jpg)
        print('заголовок', head, 'хвост', len(tail), 'промежуток', len(gap))
    elif a[0] == 'pack':
        from PIL import Image
        new = []
        for i, (x, flag, jpg, extra) in enumerate(faces):
            p = os.path.join(a[2], f'face{i}.jpg')
            new.append((x, flag, open(p, 'rb').read(), extra))
            w, h = Image.open(p).size
        head[2], head[3] = w, h
        open(a[3], 'wb').write(build(head, new, gap, tail))
        print('собрано', a[3], w, h)
