"""Архивы CryoBF 2.02 (Kheops: «Возвращение на таинственный остров» 1 и 2).
Заголовок: 'CryoBF - 2.02.0\\x1a' + 8 нулей, u32 смещение оглавления, u32 начало данных (0x20).
Оглавление: u32 число записей; запись = u32 длина имени, имя, u32 тип; тип 1 = папка (дальше её оглавление),
тип 2 = файл: u32 размер, u32 (0), u32 смещение от начала данных.
  python bf.py list  archive.bf [фильтр]
  python bf.py get   archive.bf путь/в/архиве  куда
  python bf.py grep  archive.bf байтовая-строка
  python bf.py pack  archive.bf новый.bf  путь=файл ...   (заменить файлы, архив собирается заново)
"""
import sys, struct, os, re

MAGIC = b'CryoBF - 2.02.0\x1a'

def read_tree(d):
    assert d[:16] == MAGIC, d[:16]
    diroff, data0 = struct.unpack_from('<II', d, 0x18)
    out = []
    def node(pos, prefix):
        n = struct.unpack_from('<I', d, pos)[0]; pos += 4
        for _ in range(n):
            ln = struct.unpack_from('<I', d, pos)[0]; pos += 4
            name = d[pos:pos + ln].decode('cp1251'); pos += ln
            t = struct.unpack_from('<I', d, pos)[0]; pos += 4
            path = prefix + name
            if t == 1:
                out.append((path, 'dir', 0, 0, 0))
                pos = node(pos, path + '\\')
            elif t == 2:
                size, unk, off = struct.unpack_from('<III', d, pos); pos += 12
                out.append((path, 'file', size, unk, data0 + off))
            else:
                raise ValueError(f'тип {t} у {path} на {pos}')
        return pos
    end = node(diroff, '')
    return out, diroff, data0, end

def load(p):
    return open(p, 'rb').read()

def files(tree):
    return [e for e in tree if e[1] == 'file']

def cmd_list(p, flt=None):
    d = load(p); tree, diroff, data0, end = read_tree(d)
    fs = files(tree)
    print(f'файлов {len(fs)}, оглавление {diroff}..{end} из {len(d)}, unk≠0: {sum(1 for e in fs if e[3])}')
    for path, _, size, unk, off in fs:
        if flt and not re.search(flt, path, re.I): continue
        print(f'{size:10d} {unk} {off:10d} {path}')

def cmd_get(p, inner, dst):
    d = load(p); tree, *_ = read_tree(d)
    for path, _, size, unk, off in files(tree):
        if path.lower() == inner.lower():
            os.makedirs(os.path.dirname(os.path.abspath(dst)), exist_ok=True)
            open(dst, 'wb').write(d[off:off + size]); print('ok', size); return
    sys.exit('нет такого файла: ' + inner)

def cmd_grep(p, needle):
    d = load(p); tree, *_ = read_tree(d)
    nb = needle.encode('cp1251')
    for path, _, size, unk, off in files(tree):
        c = d[off:off + size].count(nb)
        if c: print(c, path)

def cmd_pack(src, dst, repl):
    """Собрать архив заново: те же папки и порядок, данные файлов подряд, заменённые — из файлов на диске."""
    d = load(src); tree, diroff, data0, end = read_tree(d)
    repl = {k.lower(): v for k, v in repl.items()}
    used = set()
    body = bytearray(); newoff = {}
    for path, kind, size, unk, off in tree:
        if kind != 'file': continue
        if path.lower() in repl:
            blob = open(repl[path.lower()], 'rb').read(); used.add(path.lower())
        else:
            blob = d[off:off + size]
        newoff[path] = (len(body), len(blob))
        body += blob
    missing = set(repl) - used
    if missing: sys.exit('не найдены в архиве: ' + ', '.join(missing))
    # оглавление: переписываем исходное, меняя только размер и смещение файлов
    out_dir = bytearray(); pos = diroff
    def node(prefix):
        nonlocal pos
        n = struct.unpack_from('<I', d, pos)[0]; out_dir.extend(d[pos:pos + 4]); pos += 4
        for _ in range(n):
            ln = struct.unpack_from('<I', d, pos)[0]
            name = d[pos + 4:pos + 4 + ln].decode('cp1251')
            t = struct.unpack_from('<I', d, pos + 4 + ln)[0]
            out_dir.extend(d[pos:pos + 8 + ln]); pos += 8 + ln
            path = prefix + name
            if t == 1:
                node(path + '\\')
            else:
                size, unk, off = struct.unpack_from('<III', d, pos); pos += 12
                no, ns = newoff[path]
                out_dir.extend(struct.pack('<III', ns, unk, no))
    node('')
    tail = d[end:]  # что-то после оглавления (обычно пусто)
    hdr = bytearray(d[:data0])
    struct.pack_into('<I', hdr, 0x18, data0 + len(body))
    with open(dst, 'wb') as f:
        f.write(hdr); f.write(body); f.write(out_dir); f.write(tail)
    # самопроверка
    d2 = load(dst); t2, *_ = read_tree(d2)
    for (p1, k1, s1, u1, o1), (p2, k2, s2, u2, o2) in zip(tree, t2):
        assert p1 == p2 and k1 == k2
        if k1 == 'file':
            want = open(repl[p1.lower()], 'rb').read() if p1.lower() in repl else d[o1:o1 + s1]
            assert d2[o2:o2 + s2] == want, p1
    print('собрано', dst, len(d2), 'файлов заменено', len(used))

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    a = sys.argv[1:]
    if a[0] == 'list': cmd_list(a[1], a[2] if len(a) > 2 else None)
    elif a[0] == 'get': cmd_get(a[1], a[2], a[3])
    elif a[0] == 'grep': cmd_grep(a[1], a[2])
    elif a[0] == 'extract':  # extract archive.bf папка [фильтр]
        d = load(a[1]); tree, *_ = read_tree(d)
        for path, _, size, unk, off in files(tree):
            if len(a) > 3 and not re.search(a[3], path, re.I): continue
            dst = os.path.join(a[2], *path.split('\\')); os.makedirs(os.path.dirname(dst), exist_ok=True)
            open(dst, 'wb').write(d[off:off + size])
    elif a[0] == 'pack': cmd_pack(a[1], a[2], dict(x.split('=', 1) for x in a[3:]))
