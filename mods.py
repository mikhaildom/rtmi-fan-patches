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

def _strings(l, inner, new):
    """добавить строки с новыми номерами в таблицу текстов"""
    import strtab
    ents, tail = strtab.parse(l.get(inner)); have = {e[0] for e in ents}
    for i, t in new.items():
        if i not in have: ents.append([i, b'\0', strtab.enc(t), 0])
    l.put(inner, strtab.build(ents, tail))

def skip1(A, edit, after_line, addfile):
    """Пропуск реплик и комиксов + подсветка кликабельного (одна кнопка в меню Esc)"""
    _strings(A('cd1/loc_RU_cmn.bf'), 'txt\\JV3.bin', {3901: 'Подсветка', 3902: 'Пропустить'})
    a = A('cd1/cmn_cmn.bf')
    for f in ('rtmi1_skip.scp', 'rtmi1_hotspots.scp', 'rtmi1_hotspot_data.scp'): addfile(a, 'SCP\\' + f, f)
    after_line(a, 'SCP\\GLOBAL.scp', 'SendCommand( "include", "scp\\\\nautilus\\\\nautilus.scp" )',
               '\tSendCommand( "include", "scp\\\\rtmi1_hotspot_data.scp" )\n\tSendCommand( "include", "scp\\\\rtmi1_hotspots.scp" )\n\tSendCommand( "include", "scp\\\\rtmi1_skip.scp" )\n')
    after_line(a, 'SCP\\interface.scp', 'Update = function ( Time )', '\t\tSkipUpdate()\n\t\tHLUpdate()\n')
    edit(a, 'SCP\\interface.scp', [('\t\tSendCommandInterface("ComicsEnd",ItemName)', '\t\tSkipComicsEnded( ItemName )\r\n\t\tSendCommandInterface("ComicsEnd",ItemName)')])
    after_line(a, 'SCP\\ComicsInterface.scp', 'Update = function ( Time )', '\t\tSkipUpdate()\n')
    edit(a, 'SCP\\MenusInterface.scp', [
        ('\t\t\t\tSendCommandInterface("AddBouton2","Save spr\\\\i_bt_menu2.spr 28 338 238 9 1 -1 0 -5")',
         '\t\t\t\tSendCommandInterface("AddBouton2","HLTour spr\\\\i_bt_menu1.spr " .. SkipMenuText() .. " 338 150 9 1 -1 0 -7")\r\n\t\t\t\tSendCommandInterface("AddBouton2","Save spr\\\\i_bt_menu2.spr 28 338 238 9 1 -1 0 -5")'),
        ('\t\t\t\telseif( ItemName == "Retour" ) then \r\n',
         '\t\t\t\telseif( ItemName == "HLTour" ) then\r\n\t\t\t\t\tStopSnd( "MusiqueInterface" )\r\n\t\t\t\t\tStopPuzzle()\r\n\t\t\t\t\tResumePuzzle()\r\n\t\t\t\t\tbInGame = 2\r\n\t\t\t\t\tbJustSave = 0\r\n\t\t\t\t\tif ( bIsColorFilterEnabled == 1 ) then bIsColorFilterEnabled = 0 SendCommand("EnableColorFilter","") end\r\n\t\t\t\t\tSkipMenuClick()\r\n\t\t\t\telseif( ItemName == "Retour" ) then \r\n'),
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
    after_line(a, 'SCP\\Interface\\ComicsInterface.scp', 'ActionNotify = function ( ItemName, Action, pUser, Arg )', '\t\tif ( Action == "ComicsEnd" ) then sSkipBD = nil end\n')
    after_line(a, 'SCP\\dialmanager.scp', 'DialUpdate = function ( WARP, Time )', '\tSkipUpdate()\n')

def cheats2(A, edit, after_line, addfile):
    """Читы: «Полная энергия» в меню Esc"""
    import strtab, fix2_data
    l = A('cd2/loc_RU_cmn.bf'); ents, tail = strtab.parse(l.get('TXT\\RTMI2-RU.bin'))
    if all(e[0] != 3901 for e in ents): ents.append([3901, b'\0', strtab.enc('Полная энергия'), 0])
    l.put('TXT\\RTMI2-RU.bin', strtab.build(ents, tail))
    edit(A('cd2/cmn_cmn.bf'), 'SCP\\Interface\\MenusInterface.scp', fix2_data.CHEATS)

def stages1(A, edit, after_line, addfile):
    """Отдельный сейв на каждый этап сюжета (после каждого комикса), слот «Этап 5, Плато»"""
    a = A('cd1/cmn_cmn.bf')
    addfile(a, 'SCP\\rtmi1_stages.scp', 'rtmi1_stages.scp')
    after_line(a, 'SCP\\GLOBAL.scp', 'SendCommand( "include", "scp\\\\nautilus\\\\nautilus.scp" )',
               '\tSendCommand( "include", "scp\\\\rtmi1_stages.scp" )\n')
    after_line(a, 'SCP\\interface.scp', 'Update = function ( Time )', '\t\tStageUpdate()\n')
    edit(a, 'SCP\\MenusInterface.scp', [(r'AddLstLine\( "LST_Liste", nom \)', 'AddLstLine( "LST_Liste", StageShort( nom ) )')], regex=True)
    # главное меню строится раньше GLOBAL.scp: без копии функции здесь список сохранений до начала игры пуст
    import re
    from rtmi_patcher import FILES
    f = re.search(rb'(?ms)^STAGE_SHOW = .*?^StageShort = function.*?^end', open(os.path.join(FILES, 'rtmi1_stages.scp'), 'rb').read()).group()
    m = 'SCP\\MenusInterface.scp'; a.put(m, f.replace(b'\r\n', b'\n').replace(b'\n', b'\r\n') + b'\r\n\r\n' + a.get(m))
    edit(a, 'SCP\\interface.scp', [('\t\tSendCommandInterface("ComicsEnd",ItemName)', '\t\tStageComicsEnded( ItemName )\r\n\t\tSendCommandInterface("ComicsEnd",ItemName)')])

def stages2(A, edit, after_line, addfile):
    """Отдельный сейв на каждый этап сюжета (после каждого комикса), слот «Этап 5, Плато»"""
    a = A('cd2/cmn_cmn.bf')
    addfile(a, 'SCP\\rtmi2_stages.scp', 'rtmi2_stages.scp')
    after_line(a, 'SCP\\GLOBAL.scp', 'SendCommand( "include", "SCP\\\\iphone.scp")',
               '\tSendCommand( "include", "SCP\\\\rtmi2_stages.scp")\n')
    after_line(a, 'SCP\\GLOBAL.scp', 'GameUpdate = function ( WARP, Time )', '\tStageUpdate()\n')
    after_line(a, 'SCP\\Interface\\ComicsInterface.scp', 'ActionNotify = function ( ItemName, Action, pUser, Arg )', '\t\tif ( Action == "ComicsEnd" ) then StageComicsEnded( ItemName ) end\n')
    edit(a, 'SCP\\INTERFACE.scp', [('\t\t\tSendCommandInterface("ComicsEnd",ItemName)', '\t\t\tStageComicsEnded( ItemName )\r\n\t\t\tSendCommandInterface("ComicsEnd",ItemName)')])

def menu2(A, edit, after_line, addfile):
    """Стрелки в списке сохранений двигают выбор; «Авторы» листаются щелчком и не зациклены"""
    a = A('cd2/cmn_cmn.bf')
    _strings(A('cd2/loc_RU_cmn.bf'), 'TXT\\RTMI2-RU.bin', {3904: 'Щелчок - дальше, Esc - выход'})
    m = 'SCP\\Interface\\MenusInterface.scp'; pairs = []
    for l in ('Load', 'Save'):
        pairs += [('SendCommandInterface("AddListSlider","NAME=%sList X=412 Y=189 W=30 H=72 UP=SPR\\\\Menus\\\\I_fleche_up.SPR SLIDER=- DOWN=SPR\\\\Menus\\\\I_fleche_down.SPR")' % l, 'MenuAddArrows()'),
                  ('\t\t\tMENUSINTERFACE.WidgetNotifyMenu%s(WidgetName, ActionName, ItemName, Argument)' % l,
                   '\t\t\tif ( MenuArrow("%sList", WidgetName, ActionName, Argument) == 0 ) then MENUSINTERFACE.WidgetNotifyMenu%s(WidgetName, ActionName, ItemName, Argument) end' % (l, l))]
        pairs += [('NAME=%sList X=75 Y=100 W=385 H=432' % l, 'NAME=%sList X=75 Y=100 W=330 H=432' % l)]   # стрелки вне списка, иначе щелчок достаётся и строке
    edit(a, m, pairs)
    c = 'SCP\\Interface\\CreditsInterface.scp'
    # меню и «Авторы» загружаются раньше GLOBAL.scp, и include там не работает: код вставляется в начало самих файлов
    from rtmi_patcher import FILES
    code = open(os.path.join(FILES, 'rtmi2_menu.scp'), 'rb').read().replace(b'\r\n', b'\n').replace(b'\n', b'\r\n')
    for f in (m, c): a.put(f, code + b'\r\n' + a.get(f))
    edit(a, c, [(r'TIME=7000"\)', 'TIME=3600000")'), (r'NEXT=1 ', 'NEXT=-1 '),
                (r'(ID=(?:120|28[5-9]|29[0-3]) "\.\.PANEL_WH\[\d\]\.\." F=8"\))', r'\1\r\n\t\tCreditsHint()')], regex=True)
    edit(a, c, [('SendCommandInterface("DisplayPage","1")', 'SendCommandInterface("DisplayPage","1")\r\n\t\tCreditsStart()')])
    after_line(a, c, 'Update = function ( Time )', '\t\tCreditsUpdate()\n')

def monkeys2(A, edit, after_line, addfile):
    """Бой с обезьянами в ущелье: враги стреляют реже, лежат дольше, без жульничества; мало союзников — Мина скажет"""
    w = 'SCP\\Crique\\Warp_12.scp'; a = A('cd2/cmn_cmn.bf')
    edit(a, w, [
        (r'tInfos\.timer = clock\(\) \+ (?:\(12 \+ random\(22\)\)/10|1|\(10 \+ random\(20\)\)/10)(?=[ \r\n])', 'tInfos.timer = clock() + (40 + random(20))/10'),
        (r'(tTirAuxSinges\[sSingeTouche\]\.timer = )(?:-1 |clock\(\) \+ \(5 \+ random\(20\)\)/10)', r'\1clock() + (80 + random(20))/10 '),
        (r'if \( nSingeAmber ~= 2 or nSingeMamanSinge ~= 2 or nSingeLeonard ~= 2 \)(\s+then\s+if \( Name == "ZSingeCognedur" \))', r'if ( nil )   -- mod: no cheating\1'),
        (r'(\t\t\tif \( bTirAuxSingesFini == 1 \))',
         r"""\t\t\t-- mod: both enemies are down but not all friends are here: say why the way stays closed\r\n"""
         r"""\t\t\tif ( bTirAuxSingesFini == 0 and WARP_12.bNeedAllies == nil and GameIsMina() == 1 and GameIsInDialog() == 0\r\n"""
         r"""\t\t\t\tand WARP_12.tTirAuxSinges["ZSingeCognedur"].state == 1 and WARP_12.tTirAuxSinges["ZSingeSentinelle"].state == 1 )\r\n"""
         r"""\t\t\tthen\r\n\t\t\t\tWARP_12.bNeedAllies = 1\r\n\t\t\t\tStartVoixOff(2459)\r\n\t\t\tend\r\n\1"""),
    ], regex=True)

# ---------- совместимость с Windows 10/11 (файлы в корне игры, не архивы) ----------
DGV = {'FullScreenMode': 'true', 'ScalingMode': 'stretched_ar', 'KeepWindowAspectRatio': 'true',
       'CaptureMouse': 'true', 'CenterAppWindow': 'true', 'Filtering': '16', 'Antialiasing': '8x',
       'VRAM': '256', 'FPSLimit': '60', 'dgVoodooWatermark': 'false', 'OutputAPI': 'bestavailable',
       'FullscreenAttributes': 'fake'}   # fake: полный экран окном — скриншот и Alt+Tab не сворачивают игру
INI = {'bFullScreen': '1', 'bUse32BitsScreen': '1', 'bUse32BitsSprites': '1', 'bScreenResolution': '2', 'bCenterMouse': '1'}
EXES = ('Game.exe', 'RtMI.exe', 'RTMI2.exe')
LAYERS = r'Software\Microsoft\Windows NT\CurrentVersion\AppCompatFlags\Layers'

def _keys(path, vals, sep):
    import re, shutil, os
    if not os.path.exists(path): return False
    ORIG(path)
    src = path if path.lower().endswith('config.ini') else path + '.orig'
    s = open(src, 'rb').read().decode('cp1252')
    for k, v in vals.items():
        s, n = re.subn(r'(?m)^(%s[ \t]*=[ \t]*)[^\r\n]*' % re.escape(k), lambda m: m.group(1) + v, s)
        if n == 0 and sep: s = s.replace('[OPTION]', '[OPTION]\r\n%s=%s' % (k, v), 1)
    open(path, 'wb').write(s.encode('cp1252')); DONE(path); print('  записан', os.path.basename(path)); return True

def _focus_exe(path):
    """Зависание при потере фокуса (в том числе при запуске): игра бесконечно просит клавиатуру и мышь у Windows,
    пока её окно не впереди. После отказа доступа выходим из петли; в следующем кадре игра спросит снова."""
    import re, struct
    if not os.path.exists(path): return False
    ORIG(path); b = bytearray(open(path, 'rb').read()); n = 0
    def quiet(p):
        """на выходе из петли стоит «ошибка < 0 -> сообщение и закрытие игры»: убрать сообщение, просто вернуться"""
        if b[p+2:p+4] == b'\x0f\x8c': q = p + 8 + struct.unpack_from('<i', b, p + 4)[0]      # jl near
        elif b[p+2] == 0x7c: q = p + 4 + b[p+3]                                          # jl short
        else: return 0
        if b[q] != 0x50 or b[q+1] != 0x68 or b[q+6] != 0xe8 or b[q+11:q+14] != b'\x83\xc4\x08': return 0
        b[q:q+14] = b'\x90' * 14; return 1
    for m in re.finditer(rb'\x3d\x05\x00\x07\x80\x74(.)', bytes(b), re.S):            # cmp eax, E_ACCESSDENIED ; je повтор
        t = m.end() + m.group(1)[0]                                                    # повтор: mov eax, 0x8007001e ; jmp short петля
        if b[t:t+6] == b'\xb8\x1e\x00\x07\x80\xeb' and m.group(1)[0] + 7 < 128: b[m.end()-1] += 7; n += quiet(t + 7)
    # 1-я часть вообще не смотрит на ответ: call Acquire ; mov eax, 0x8007001e ; jmp петля  ->  test eax,eax ; jge начало петли
    for m in re.finditer(rb'\xff\x51\x1c(\xb8\x1e\x00\x07\x80\xeb.)', bytes(b), re.S):
        i = m.start(1); t = b.rfind(b'\xb8\x1e\x00\x07\x80', i - 0x70, i)
        if b[t-2:t] == b'\x33\xdb': t -= 2                                              # вместе с xor ebx,ebx
        if t > 0 and i + 4 - t <= 128: b[i:i+7] = bytes([0x85, 0xc0, 0x7d, (t - i - 4) & 255, 0x90, 0x90, 0x90]); n += quiet(i + 7)
    if n != 2: print('  ', os.path.basename(path), ': место зависания не найдено (%d), exe не тронут' % n); return False
    open(path, 'wb').write(b); DONE(path); print('   %s: не зависает без фокуса' % os.path.basename(path)); return True

def _list_exe(path):
    """1-я часть: поля списка сохранений 110+100 точек -> 60+70, чтобы длинное имя не переносилось и не наезжало на соседнее"""
    import struct
    if not os.path.exists(path): return False
    b = open(path, 'rb').read(); f = lambda l, r: b'\x68\x8a\x9c\xd5\x3c\x68' + struct.pack('<f', r/1024) + b'\x68\xf8\xe8\xba\x3d\x68' + struct.pack('<f', l/1024)
    if b.count(f(110, 100)) != 1: return False           # 2-я часть: там список другой
    open(path, 'wb').write(b.replace(f(110, 100), f(60, 70))); DONE(path); print('   %s: имена сохранений в одну строку' % os.path.basename(path)); return True

def compat(A, edit, after_line, addfile):
    """Windows 10/11: dgVoodoo (не зависает при запуске и потере фокуса; полный экран без растягивания, сглаживание, 60 к/с, без значка), лучшее разрешение, чёткость при масштабе экрана"""
    import os
    g = A.game
    if not _keys(os.path.join(g, 'dgVoodoo.conf'), DGV, False):
        print('  dgVoodoo.conf нет: это не Steam-версия, положите dgVoodoo2 (DDraw.dll, D3DImm.dll, D3D8.dll, D3D9.dll) рядом с exe')
    _keys(os.path.join(g, 'config.ini'), INI, True)
    for e in EXES:
        if _focus_exe(os.path.join(g, e)): _list_exe(os.path.join(g, e))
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
    b = bytearray(open(path, 'rb').read())      # к этому моменту там оригинал или оригинал с правкой compat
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

MODS = {'fix1': fix1, 'skip1': skip1, 'cab1': cab1, 'fix2': fix2, 'skip2': skip2, 'cheats2': cheats2, 'stages1': stages1, 'stages2': stages2, 'menu2': menu2, 'monkeys2': monkeys2, 'compat': compat, 'wide': wide}
