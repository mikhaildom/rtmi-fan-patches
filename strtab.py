# Таблица строк RTMI2 (STRv02.00.00).
# Запись оглавления: id, длина имени звука, длина текста, 0.
# Данные: имя звука + '\0\0\0' (пустое имя = один '\0'), затем текст + '\0\0\0'. cp1251.
import sys, struct
def parse(d):
    assert d[:12] == b'STRv02.00.00'
    start, n = struct.unpack_from('<II', d, 12)
    ents = []; pos = start
    for i in range(n):
        id_, a, b, z = struct.unpack_from('<4I', d, 20 + 16*i)
        ents.append([id_, d[pos:pos+a], d[pos+a:pos+a+b], z]); pos += a + b
    return ents, d[pos:]
def build(ents, tail=b''):
    n = len(ents); start = 20 + 16*n
    h = b'STRv02.00.00' + struct.pack('<II', start, n)
    tab = b''.join(struct.pack('<4I', i, len(a), len(b), z) for i, a, b, z in ents)
    return h + tab + b''.join(a + b for i, a, b, z in ents) + tail
def enc(s): return s.encode('cp1251') + b'\0\0\0'
def dec(b): return b[:-3].decode('cp1251', 'replace') if len(b) >= 3 else b.decode('cp1251', 'replace')
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    d = open(sys.argv[2], 'rb').read(); ents, tail = parse(d)
    assert build(ents, tail) == d, 'не совпало'
    if sys.argv[1] == 'dump':
        for i, a, b, z in ents: print(i, dec(a) if a != b'\0' else '-', repr(dec(b)))
        print('хвост', len(tail))
