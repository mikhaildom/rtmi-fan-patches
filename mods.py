# Модули патчера. Каждый: f(A, edit, after_line, addfile); A('cd1/cmn_cmn.bf') -> архив.
import struct, math, os
ORIG = lambda path: None; DONE = lambda path: None      # ставит rtmi_patcher: безопасная копия оригинала и отметка «изменено нами»
P1 = {}

# ================= 1-я часть =================
def fix1(A, edit, after_line, addfile):
    """Тупики и баги 1-й части: еда у костров, нож с рукояткой"""
    a = A('cd1/cmn_cmn.bf')
    edit(a, 'SCP\\GLOBAL.scp', [
        ('SendCommand("PlayComics","SCP\\\\Bds\\\\BDp_08.scp")', 'SendCommand("PlayComics","SCP\\\\Bds\\\\BDp_08.scp") if ( numFire ~= 0 ) then JV3AddPVMina(5) end  -- fix: heal at every fire'),
        ('SendCommand("PlayComics","SCP\\\\Bds\\\\BDp_09.scp")', 'SendCommand("PlayComics","SCP\\\\Bds\\\\BDp_09.scp") if ( numFire ~= 0 ) then JV3AddPVMina(2) end  -- fix'),
        ('SendCommand("PlayComics","SCP\\\\Bds\\\\BDp_10.scp")', 'SendCommand("PlayComics","SCP\\\\Bds\\\\BDp_10.scp") if ( numFire ~= 0 ) then JV3AddPVMina(5) end  -- fix'),
        ('SendCommand("PlayComics","SCP\\\\Bds\\\\BDp_11.scp")', 'SendCommand("PlayComics","SCP\\\\Bds\\\\BDp_11.scp") if ( numFire ~= 0 ) then JV3AddPVMina(1) end  -- fix'),
        ('SendCommand("PlayComics","SCP\\\\Bds\\\\BDp_12.scp")', 'SendCommand("PlayComics","SCP\\\\Bds\\\\BDp_12.scp") if ( numFire ~= 0 ) then JV3AddPVMina(1) TakeItemNoDisplay(WARP,"","Perle") end  -- fix: pearl at every fire'),
    ])
    b = A('cd2/cmn_cmn.bf')
    knife = [(r'IsDraggedItem\("Couteau"\) == 1(?! or IsDraggedItem\("CouteauEmmanche"\))',
              '( IsDraggedItem("Couteau") == 1 or IsDraggedItem("CouteauEmmanche") == 1 )')]
    for w in ['Plateau\\Warp_2.scp', 'Plateau\\Warp_3.scp', 'Plateau\\Warp_4.scp', 'Plateau\\Warp_8.scp',
              'Plateau\\Warp_10.scp', 'Plateau\\Warp_11.scp', 'Plage\\Warp_5.scp']:
        edit(b, 'SCP\\' + w, knife, regex=True)

def skip1(A, edit, after_line, addfile):
    """Пропуск реплик и комиксов (Esc) + подсветка кликабельного (кнопка в меню Esc)"""
    a = A('cd1/cmn_cmn.bf')
    for f in ('rtmi1_skip.scp', 'rtmi1_hotspots.scp', 'rtmi1_hotspot_data.scp'): addfile(a, 'SCP\\' + f, f)
    after_line(a, 'SCP\\GLOBAL.scp', 'SendCommand( "include", "scp\\\\nautilus\\\\nautilus.scp" )',
               '\tSendCommand( "include", "scp\\\\rtmi1_hotspot_data.scp" )\n\tSendCommand( "include", "scp\\\\rtmi1_hotspots.scp" )\n\tSendCommand( "include", "scp\\\\rtmi1_skip.scp" )\n')
    after_line(a, 'SCP\\interface.scp', 'Update = function ( Time )', '\t\tSkipUpdate()\n\t\tHLUpdate()\n')
    edit(a, 'SCP\\interface.scp', [('\t\tSendCommandInterface("ComicsEnd",ItemName)', '\t\tSkipComicsEnded( ItemName )\r\n\t\tSendCommandInterface("ComicsEnd",ItemName)')])
    after_line(a, 'SCP\\ComicsInterface.scp', 'Update = function ( Time )', '\t\tSkipUpdate()\n')
    edit(a, 'SCP\\MenusInterface.scp', [
        ('\t\tif(bStart==1) then\r\n', '\t\tif(bStart==1) then\r\n\t\t\tif ( nMenu == 2 and SkipOnMenuOpen() == 1 ) then bStart = 0 return end\r\n'),
        ('\t\t\t\tSendCommandInterface("AddBouton2","Save spr\\\\i_bt_menu2.spr 28 338 238 9 1 -1 0 -5")',
         '\t\t\t\tSendCommandInterface("AddBouton2","HLTour spr\\\\i_bt_menu1.spr " .. HL_MENU_TEXT .. " 338 150 9 1 -1 0 -7")\r\n\t\t\t\tSendCommandInterface("AddBouton2","Save spr\\\\i_bt_menu2.spr 28 338 238 9 1 -1 0 -5")'),
        ('\t\t\t\telseif( ItemName == "Retour" ) then \r\n',
         '\t\t\t\telseif( ItemName == "HLTour" ) then\r\n\t\t\t\t\tStopSnd( "MusiqueInterface" )\r\n\t\t\t\t\tStopPuzzle()\r\n\t\t\t\t\tResumePuzzle()\r\n\t\t\t\t\tbInGame = 2\r\n\t\t\t\t\tbJustSave = 0\r\n\t\t\t\t\tHLRequest()\r\n\t\t\t\telseif( ItemName == "Retour" ) then \r\n'),
    ])

def _cab_map(d):
    """копия места Warp_4 -> Warp_0 (кабинет), зона TasDObus -> на карту на столе"""
    s4 = d.find(b'\x00\x00\x00\x00\x06\x00\x00\x00Warp_4'); s5 = d.find(b'\x00\x00\x00\x00\x06\x00\x00\x00Warp_5')
    assert s4 > 0 and s5 > s4 and d.endswith(b'\x01\x00\x00\x00g')
    rec = d[s4:s5].replace(b'Warp_4', b'Warp_0').replace(b'gh0004.jp6', b'gh0000.jp6')
    j = rec.find(b'CZoneItem<\x00\x00\x00\x08\x00\x00\x00TasDObus') + 9 + 4 + 4 + 8
    fl = []
    for x, z in [(-.38, .42), (.38, .42), (.38, .92), (-.38, .92)]:
        v = (x, .55, z); n = math.sqrt(sum(c*c for c in v)); fl += [c/n*1040 for c in v]
    rec = rec[:j] + struct.pack('<12f', *fl) + rec[j+48:]
    out = bytearray(d[:-5] + rec + d[-5:]); n = struct.unpack_from('<I', out, 34)[0]
    struct.pack_into('<I', out, 34, n + 1); return bytes(out)

def cab1(A, edit, after_line, addfile):
    """Тайный кабинет в Гранитном дворце (вход: карта острова на стене у пушки)"""
    a = A('cd1/cmn_cmn.bf'); b = A('cd2/cmn_cmn.bf')
    for arch, pre in ((a, 'MAP'), (b, 'map')):
        for m in ('GranitHouse.map', 'GranitHouseEclaire.map'):
            arch.put(pre + '\\' + m, _cab_map(arch.get(pre + '\\' + m)))
    addfile(a, 'SCP\\GranitHouse\\Warp_0.SCP', 'cab_Warp_0.scp')
    edit(a, 'SCP\\GranitHouse\\Warp_4.scp', [('\t\treturn ZoneClicNotifyW3W4(WARP_4.this,Name,bFocus,bClic)',
        '\t\t-- mod: island map on the wall leads to the secret study\r\n\t\tif ( Name == "ZoomCarteIle" and bClic == 1 )\r\n\t\tthen\r\n\t\t\tSetStateLevel( "GranitHouse", "GranitHouse", "Warp_0", "" )\r\n\t\t\treturn 0\r\n\t\tend\r\n\t\treturn ZoneClicNotifyW3W4(WARP_4.this,Name,bFocus,bClic)')])
    import cab_render
    h = A('cd1/cmn_hig.bf')
    h.put('JP6\\gh0000.jp6', cab_render.make(h.get('JP6\\gh0004.jp6'), h.get('JP6\\gh0005.jp6'), h.get('JPG\\GH_carte_ile_w03.jpg')))

# ================= 2-я часть =================
def fix2(A, edit, after_line, addfile):
    """Тупики 2-й части: глина, гончарный круг, жетоны, гнездо Леонарда, краска, кузница, схема"""
    import fix2_data
    a = A('cd2/cmn_cmn.bf')
    for rel, pairs in fix2_data.FIX.items(): edit(a, 'SCP\\' + rel, pairs)

def skip2(A, edit, after_line, addfile):
    """Пропуск реплик и комиксов (пробел) + подсветка кликабельного"""
    a = A('cd2/cmn_cmn.bf')
    for f in ('rtmi2_skip.scp', 'rtmi2_hotspots.scp', 'rtmi2_hotspot_data.scp'): addfile(a, 'SCP\\' + f, f)
    after_line(a, 'SCP\\GLOBAL.scp', 'SendCommand( "include", "SCP\\\\iphone.scp")',
               '\tSendCommand( "include", "SCP\\\\rtmi2_hotspot_data.scp")\n\tSendCommand( "include", "SCP\\\\rtmi2_hotspots.scp")\n\tSendCommand( "include", "SCP\\\\rtmi2_skip.scp")\n')
    after_line(a, 'SCP\\GLOBAL.scp', 'GameUpdate = function ( WARP, Time )', '\tSkipUpdate()\n\tHLUpdate( WARP, Time )\n')
    after_line(a, 'SCP\\INTERFACE.scp', 'Update = function ( Time )', '\t\tSkipUpdate()\n')
    after_line(a, 'SCP\\Interface\\ComicsInterface.scp', 'Update = function ( Time )', '\t\tSkipUpdate()\n')
    after_line(a, 'SCP\\dialmanager.scp', 'DialUpdate = function ( WARP, Time )', '\tSkipUpdate()\n')

def cheats2(A, edit, after_line, addfile):
    """Читы: «Полная энергия» в меню Esc"""
    import strtab, fix2_data
    l = A('cd2/loc_RU_cmn.bf'); ents, tail = strtab.parse(l.get('TXT\\RTMI2-RU.bin'))
    if all(e[0] != 3901 for e in ents): ents.append([3901, b'\0', strtab.enc('Полная энергия'), 0])
    l.put('TXT\\RTMI2-RU.bin', strtab.build(ents, tail))
    edit(A('cd2/cmn_cmn.bf'), 'SCP\\Interface\\MenusInterface.scp', fix2_data.CHEATS)

def stages1(A, edit, after_line, addfile):
    """Отдельный сейв на каждый этап сюжета (после каждого комикса), слот «Этап NN»"""
    a = A('cd1/cmn_cmn.bf')
    addfile(a, 'SCP\\rtmi1_stages.scp', 'rtmi1_stages.scp')
    after_line(a, 'SCP\\GLOBAL.scp', 'SendCommand( "include", "scp\\\\nautilus\\\\nautilus.scp" )',
               '\tSendCommand( "include", "scp\\\\rtmi1_stages.scp" )\n')
    after_line(a, 'SCP\\interface.scp', 'Update = function ( Time )', '\t\tStageUpdate()\n')
    edit(a, 'SCP\\interface.scp', [('\t\tSendCommandInterface("ComicsEnd",ItemName)', '\t\tStageComicsEnded( ItemName )\r\n\t\tSendCommandInterface("ComicsEnd",ItemName)')])

def stages2(A, edit, after_line, addfile):
    """Отдельный сейв на каждый этап сюжета (после каждого комикса), слот «Этап NN»"""
    a = A('cd2/cmn_cmn.bf')
    addfile(a, 'SCP\\rtmi2_stages.scp', 'rtmi2_stages.scp')
    after_line(a, 'SCP\\GLOBAL.scp', 'SendCommand( "include", "SCP\\\\iphone.scp")',
               '\tSendCommand( "include", "SCP\\\\rtmi2_stages.scp")\n')
    after_line(a, 'SCP\\GLOBAL.scp', 'GameUpdate = function ( WARP, Time )', '\tStageUpdate()\n')
    edit(a, 'SCP\\INTERFACE.scp', [('\t\t\tSendCommandInterface("ComicsEnd",ItemName)', '\t\t\tStageComicsEnded( ItemName )\r\n\t\t\tSendCommandInterface("ComicsEnd",ItemName)')])

# ---------- совместимость с Windows 10/11 (файлы в корне игры, не архивы) ----------
DGV = {'FullScreenMode': 'true', 'ScalingMode': 'stretched_ar', 'KeepWindowAspectRatio': 'true',
       'CaptureMouse': 'true', 'CenterAppWindow': 'true', 'Filtering': '16', 'Antialiasing': '8x',
       'VRAM': '256', 'FPSLimit': '60', 'dgVoodooWatermark': 'false', 'OutputAPI': 'bestavailable'}
INI = {'bFullScreen': '1', 'bUse32BitsScreen': '1', 'bUse32BitsSprites': '1', 'bScreenResolution': '2', 'bCenterMouse': '1'}
EXES = ('Game.exe', 'RtMI.exe', 'RTMI2.exe')
LAYERS = r'Software\Microsoft\Windows NT\CurrentVersion\AppCompatFlags\Layers'

def _keys(path, vals, sep):
    import re, shutil, os
    if not os.path.exists(path): return False
    ORIG(path)
    s = open(path + '.orig', 'rb').read().decode('cp1252')
    for k, v in vals.items():
        s, n = re.subn(r'(?m)^(%s[ \t]*=[ \t]*)[^\r\n]*' % re.escape(k), lambda m: m.group(1) + v, s)
        if n == 0 and sep: s = s.replace('[OPTION]', '[OPTION]\r\n%s=%s' % (k, v), 1)
    open(path, 'wb').write(s.encode('cp1252')); DONE(path); print('  записан', os.path.basename(path)); return True

def compat(A, edit, after_line, addfile):
    """Windows 10/11: dgVoodoo (полный экран без растягивания, сглаживание, 60 к/с, без значка), лучшее разрешение, чёткость при масштабе экрана"""
    import os
    g = A.game
    if not _keys(os.path.join(g, 'dgVoodoo.conf'), DGV, False):
        print('  dgVoodoo.conf нет: это не Steam-версия, положите dgVoodoo2 (DDraw.dll, D3DImm.dll, D3D8.dll, D3D9.dll) рядом с exe')
    _keys(os.path.join(g, 'config.ini'), INI, True)
    try:
        import winreg
        k = winreg.CreateKey(winreg.HKEY_CURRENT_USER, LAYERS)
        for e in EXES:
            p = os.path.abspath(os.path.join(g, e))
            if os.path.exists(p): winreg.SetValueEx(k, p, 0, winreg.REG_SZ, '~ HIGHDPIAWARE'); print('  чёткость при масштабе:', e)
    except ImportError:
        pass

def compat_undo(game):
    import os
    try:
        import winreg
        k = winreg.OpenKey(winreg.HKEY_CURRENT_USER, LAYERS, 0, winreg.KEY_ALL_ACCESS)
        for e in EXES:
            try: winreg.DeleteValue(k, os.path.abspath(os.path.join(game, e)))
            except OSError: pass
    except (ImportError, OSError):
        pass

# ---------- широкий экран 16:9 ----------
WIDE = (1360, 768)   # вместо режима 1280×1024 (1-я часть) / 1280×960 (2-я часть), bScreenResolution=3

def _wide_exe(path):
    """В exe режим 3 «1280×1024» превращается в 1360×768. Ищется по коду, а не по адресу."""
    import os, re, shutil, struct
    if not os.path.exists(path): return False
    ORIG(path)
    b = bytearray(open(path + '.orig', 'rb').read())
    # mov word ptr [r+W], 0x0500 ; mov word ptr [r+W+2], 0x0400 | 0x03C0
    hits = []
    for m in re.finditer(rb'\x66\xc7([\x80-\x87])(....)\x00\x05\x66\xc7\1(....)(\x00\x04|\xc0\x03)', bytes(b), re.S):
        if struct.unpack('<I', m.group(3))[0] == struct.unpack('<I', m.group(2))[0] + 2: hits.append(m)
    if len(hits) != 1:
        print('  ', os.path.basename(path), ': место режима не найдено (%d), exe не тронут' % len(hits)); return False
    m = hits[0]
    struct.pack_into('<H', b, m.start() + 7, WIDE[0]); struct.pack_into('<H', b, m.start() + 16, WIDE[1])
    open(path, 'wb').write(b); DONE(path); print('   %s: режим 3 = %d×%d' % (os.path.basename(path), *WIDE)); return True

def wide(A, edit, after_line, addfile):
    """Широкий экран 16:9 (1360×768, проба): exe и config.ini; полный экран без растягивания — через compat"""
    import os
    g = A.game
    n = sum(_wide_exe(os.path.join(g, e)) for e in EXES)
    if n:
        _keys(os.path.join(g, 'config.ini'), dict(INI, bScreenResolution='3'), True)

MODS = {'fix1': fix1, 'skip1': skip1, 'cab1': cab1, 'fix2': fix2, 'skip2': skip2, 'cheats2': cheats2, 'stages1': stages1, 'stages2': stages2, 'compat': compat, 'wide': wide}
