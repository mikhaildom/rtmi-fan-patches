# RTMI fan patches - патчер «Возвращения на таинственный остров» 1 и 2 (Steam).
# В комплекте только свои файлы и правки; файлы игры берутся у пользователя.
#   python rtmi_patcher.py <папка игры> <модули через запятую>      поставить
#   python rtmi_patcher.py <папка игры> undo                         вернуть оригинал
# Модули 1-й части: fix1, skip1, cab1, stages1   2-й части: fix2, skip2, cheats2, stages2, menu2, monkeys2   обе: compat, wide
#   python rtmi_patcher.py <папка игры> -skip1                       убрать один модуль
# Всегда собирает из оригинала (*.orig, создаётся при первом запуске). Что уже поставлено, помнит
# в rtmi_patches.json в папке игры: новый запуск ДОБАВЛЯЕТ модули к поставленным, а не заменяет их.
import sys, os, re, struct, shutil, json
HERE = os.path.dirname(os.path.abspath(sys.executable if getattr(sys, 'frozen', False) else __file__)); sys.path.insert(0, HERE)
from bf import read_tree, load
import strtab
FILES = os.path.join(HERE, 'files')
STATE = {'mods': [], 'files': {}}; GAME = ['']
ORDER = ['fix1', 'skip1', 'cab1', 'stages1', 'fix2', 'skip2', 'cheats2', 'stages2', 'menu2', 'monkeys2', 'compat', 'wide']   # wide — после compat

def _stamp(path): st = os.stat(path); return [st.st_size, st.st_mtime_ns]
def _key(path): return os.path.normcase(os.path.abspath(path))[len(os.path.normcase(os.path.abspath(GAME[0]))):].lstrip('\\/')
def orig_of(path):
    """Путь к оригиналу path + '.orig'; создаёт его, только если path сейчас точно не наш изменённый файл."""
    o = path + '.orig'; rec = STATE['files'].get(_key(path))
    if os.path.exists(o):
        if rec and _stamp(path) != rec and not path.lower().endswith('config.ini'):  # config.ini игра переписывает сама
               # файл заменили после нас (обновление или проверка файлов в Steam) — это новый оригинал
            shutil.copy2(path, o); print('  файл обновлён игрой, беру его за оригинал:', os.path.basename(path))
    else:
        if rec and _stamp(path) == rec:
            sys.exit('СТОП: %s уже изменён патчером, а оригинал %s пропал.\nВ Steam: Свойства игры → Установленные файлы → «Проверить целостность», потом запустите снова.' % (os.path.basename(path), os.path.basename(o)))
        shutil.copy2(path, o)
    return o
def done(path): STATE['files'][_key(path)] = _stamp(path)

# ---------- архив CryoBF ----------
def _parse(d, pos):
    n = struct.unpack_from('<I', d, pos)[0]; pos += 4; items = []
    for _ in range(n):
        ln = struct.unpack_from('<I', d, pos)[0]; pos += 4
        name = d[pos:pos+ln]; pos += ln
        t = struct.unpack_from('<I', d, pos)[0]; pos += 4
        if t == 1:
            sub, pos = _parse(d, pos); items.append([name, 1, sub])
        else:
            size, unk, off = struct.unpack_from('<III', d, pos); pos += 12
            items.append([name, 2, (size, unk, off)])
    return items, pos

def register(bf_path, names):
    """Новые файлы игра видит, только если они есть в её списке datas\\CMN\\CMN\\INS\\Install.ins: AddFile("путь",номер cd с нуля,1)"""
    cd = os.path.dirname(bf_path); ins = os.path.join(os.path.dirname(cd), 'CMN', 'CMN', 'INS', 'Install.ins')
    orig_of(ins); b = open(ins, 'rb').read(); low = b.lower(); n = int(os.path.basename(cd)[2:]) - 1
    if not b.endswith(b'\n'): b += b'\n'
    for name in names:
        line = ('AddFile("%s",%d,1)' % (name, n)).encode('cp1251')
        if line.lower() not in low: b += line + b'\n'
    open(ins, 'wb').write(b); done(ins); print('  в список файлов игры:', len(names))

class Arch:
    def __init__(self, path):
        self.path = path; self.orig = orig_of(path)
        self.d = load(self.orig); _, diroff, self.data0, self.end = read_tree(self.d)
        self.root, _ = _parse(self.d, diroff); self.repl = {}; self.new = []
    def _find(self, inner):
        cur = self.root
        for p in inner.lower().split('\\')[:-1]:
            cur = [it for it in cur if it[1] == 1 and it[0].decode('cp1251').lower() == p][0][2]
        return cur
    def get(self, inner):
        if inner.lower() in self.repl: return self.repl[inner.lower()]
        name = inner.split('\\')[-1].lower()
        it = [it for it in self._find(inner) if it[1] == 2 and it[0].decode('cp1251').lower() == name][0]
        s, _, o = it[2]; return self.d[self.data0+o:self.data0+o+s]
    def put(self, inner, data):
        cur = self._find(inner); name = inner.split('\\')[-1]
        if not any(it[1] == 2 and it[0].decode('cp1251').lower() == name.lower() for it in cur):
            cur.append([name.encode('cp1251'), 2, None]); cur.sort(key=lambda it: it[0].lower()); self.new.append(inner)
        self.repl[inner.lower()] = data
    def save(self):
        if not self.repl: return
        body = bytearray(); d = self.d
        def ser(items, prefix):
            out = bytearray(struct.pack('<I', len(items)))
            for name, t, v in items:
                out += struct.pack('<I', len(name)) + name + struct.pack('<I', t)
                path = (prefix + name.decode('cp1251')).lower()
                if t == 1: out += ser(v, prefix + name.decode('cp1251') + '\\')
                else:
                    blob = self.repl[path] if path in self.repl else d[self.data0+v[2]:self.data0+v[2]+v[0]]
                    out += struct.pack('<III', len(blob), v[1] if v else 0, len(body)); body.extend(blob)
            return out
        dirb = ser(self.root, ''); hdr = bytearray(d[:self.data0]); struct.pack_into('<I', hdr, 0x18, self.data0 + len(body))
        tmp = self.path + '.new'
        with open(tmp, 'wb') as f: f.write(hdr); f.write(body); f.write(dirb); f.write(d[self.end:])
        os.replace(tmp, self.path); done(self.path); print('  записан', os.path.basename(self.path))
        if self.new: register(self.path, self.new)

# ---------- правка текста скрипта ----------
def edit(a, inner, pairs, regex=False):
    s = a.get(inner).decode('cp1252'); crlf = '\r\n' in s
    for old, new in pairs:
        if not crlf: old, new = old.replace('\r\n', '\n'), new.replace('\r\n', '\n')
        if regex:
            s, n = re.subn(old, new, s); assert n >= 1, (inner, old[:50])
        else:
            assert s.count(old) == 1, (inner, s.count(old), old[:50]); s = s.replace(old, new)
    a.put(inner, s.encode('cp1252'))
def after_line(a, inner, marker, ins):
    s = a.get(inner); i = s.find(marker.encode('cp1252')); assert i >= 0, (inner, marker)
    j = s.find(b'\n', i) + 1; nl = '\r\n' if s[j-2:j] == b'\r\n' else '\n'
    a.put(inner, s[:j] + ins.replace('\n', nl).encode('cp1252') + s[j:])
def addfile(a, inner, fn): a.put(inner, open(os.path.join(FILES, fn), 'rb').read())

from mods import MODS   # noqa: E402

def main():
    if len(sys.argv) < 3: print(__doc__ or 'rtmi_patcher "<папка игры>" модули|undo — см. README.txt'); return
    game = sys.argv[1].strip().strip('"').rstrip('\\/'); what = ','.join(sys.argv[2:]).replace(' ', '').strip(',')
    datas = os.path.join(game, 'datas'); GAME[0] = game
    if not os.path.isdir(datas): sys.exit('СТОП: в папке «%s» нет папки datas — это не папка игры.' % game)
    sp = os.path.join(game, 'rtmi_patches.json')
    if os.path.exists(sp): STATE.update(json.load(open(sp, encoding='utf-8')))
    import mods; mods.ORIG = orig_of; mods.DONE = done
    if what == 'undo':
        for r, _, fs in os.walk(datas):
            for f in fs:
                if f.endswith(('.bf.orig', '.ins.orig')):
                    os.replace(os.path.join(r, f), os.path.join(r, f[:-5])); print('  возвращён', f[:-5])
        for f in ('dgVoodoo.conf', 'config.ini', 'Game.exe', 'RtMI.exe', 'RTMI2.exe'):
            p = os.path.join(game, f)
            if os.path.exists(p + '.orig'): os.replace(p + '.orig', p); print('  возвращён', f)
        mods.compat_undo(game)
        if os.path.exists(sp): os.remove(sp)
        print('готово: игра как до патчей'); return
    want = set(STATE['mods'])
    for m in what.split(','):
        name = m.lstrip('-+')
        if name not in MODS: sys.exit('СТОП: нет модуля «%s». Есть: %s' % (name, ', '.join(ORDER)))
        if m.startswith('-'): want.discard(name)
        else: want.add(name)
    wrong = sorted(m for m in want if m[-1] in '12' and (m[-1] == '2') != bool(os.path.exists(os.path.join(game, 'RTMI2.exe'))))
    if wrong and any(os.path.exists(os.path.join(game, e)) for e in mods.EXES):
        sys.exit('СТОП: модули %s — для другой части игры.' % ', '.join(wrong))
    # сначала всё, что меняли раньше, вернуть к оригиналу: убранный модуль не должен остаться в файлах
    for k in list(STATE['files']):
        p = os.path.join(game, k)
        if k.lower() == 'config.ini' and want & {'compat', 'wide'}: continue      # настройки игрока (громкость и т. п.) не сбрасывать
        if os.path.exists(p): shutil.copy2(orig_of(p), p)       # orig_of остановит, если оригинал пропал
        del STATE['files'][k]
    if 'compat' not in want: mods.compat_undo(game)
    arch = {}
    def A(rel):
        if rel not in arch: arch[rel] = Arch(os.path.join(datas, *rel.split('/')))
        return arch[rel]
    A.game = game
    todo = [m for m in ORDER if m in want]
    print('ставлю:', ', '.join(todo) if todo else 'ничего (все модули убраны)')
    for m in todo:
        print('модуль', m); MODS[m](A, edit, after_line, addfile)
    for a in arch.values(): a.save()
    STATE['mods'] = todo
    json.dump(STATE, open(sp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('готово')

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); main()
