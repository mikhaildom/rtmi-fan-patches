# Тайный кабинет: стол с картой острова в панораме gh0004 -> gh0000 (2048). Всё из файлов игры пользователя.
import numpy as np, io, os, subprocess, tempfile
from PIL import Image, ImageEnhance
import jp6, sys
W = 2048
HERE = os.path.dirname(os.path.abspath(sys.executable if getattr(sys, 'frozen', False) else __file__))
ESR = os.path.join(HERE, 'realesrgan', 'realesrgan-ncnn-vulkan.exe')
def up4(im):
    """x4 Real-ESRGAN (если нет - LANCZOS)"""
    if not os.path.exists(ESR): return im.resize((im.width*4, im.height*4), Image.LANCZOS)
    with tempfile.TemporaryDirectory() as t:
        a, b = os.path.join(t, 'a.png'), os.path.join(t, 'b.png'); im.save(a)
        subprocess.run([ESR, '-i', a, '-o', b, '-n', 'realesrgan-x4plus'], cwd=os.path.dirname(ESR), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        return Image.open(b).convert('RGB')
rng = np.random.default_rng(3)
def planks(w, h, n=6):
    y = np.arange(h)[:, None]; img = np.zeros((h, w, 3)); pw = w / n
    for k in range(n):
        x0, x1 = int(k*pw), int((k+1)*pw); xx = np.arange(x0, x1)[None, :]
        base = np.array([92, 60, 36]) * rng.uniform(.8, 1.1)
        grain = np.sin((xx*0.8 + 14*np.sin(y/110 + k)) / 3.2 + rng.uniform(0, 6))*.5 + .5
        v = (0.72 + 0.22*grain + rng.normal(0, .05, (h, x1-x0)))[..., None]
        img[:, x0:x1] = base*v; img[:, x0:x0+5] *= .35
    return np.clip(img, 0, 255)
def real_planks(src, n=6):
    src = src.convert('RGB')
    src = ImageEnhance.Brightness(src).enhance(1.45)
    pw, L = src.width, 2048
    out = Image.new('RGB', (pw*n, L))
    for k in range(n):
        b = src.transpose(Image.FLIP_TOP_BOTTOM) if k % 2 else src
        off = (k*311) % (src.height - L)
        b = ImageEnhance.Brightness(b.crop((0, off, pw, off+L))).enhance(rng.uniform(.9, 1.0))
        out.paste(b, (k*pw, 0))
    a = np.asarray(out, float) * np.array([0.95, 0.78, 0.6])
    for k in range(n): a[:, k*pw:k*pw+4] *= .3
    return np.clip(a, 0, 255)
H = 0.55                      # стол ниже глаза
TX, TZ = (-0.75, 0.75), (0.12, 0.98)
MX, MZ = (-0.38, 0.38), (0.42, 0.92)
def sample(tex, s, t):
    h, w = tex.shape[:2]
    x = np.clip(s*(w-1), 0, w-1.001); y = np.clip(t*(h-1), 0, h-1.001)
    x0 = x.astype(int); y0 = y.astype(int); fx = (x-x0)[..., None]; fy = (y-y0)[..., None]
    return (tex[y0, x0]*(1-fx)*(1-fy) + tex[y0, x0+1]*fx*(1-fy) + tex[y0+1, x0]*(1-fx)*fy + tex[y0+1, x0+1]*fx*fy)
DIRS = {2: lambda u, v: (u, -v, np.ones_like(u)), 1: lambda u, v: (u, -np.ones_like(u), -v),
        4: lambda u, v: (np.ones_like(u), -v, -u), 3: lambda u, v: (-np.ones_like(u), -v, u)}
def make(gh4, gh5, mapjpg):
    global WOOD, MAP
    h, f, g, t = jp6.parse(gh4)
    F = [Image.open(io.BytesIO(x[2])).convert('RGB') for x in f]
    F = [im if im.width >= W else up4(im).resize((W, W), Image.LANCZOS) for im in F]
    f5 = Image.open(io.BytesIO(jp6.parse(gh5)[1][2][2])).convert('RGB'); k = f5.width / W
    stand = f5.crop((int(222*k), int(340*k), int(268*k), int(1000*k)))
    WOOD = real_planks(up4(stand).resize((184, 2640), Image.LANCZOS))
    m = Image.open(io.BytesIO(mapjpg)).convert('RGB').crop((195, 82, 830, 505))
    m = ImageEnhance.Contrast(ImageEnhance.Brightness(m).enhance(1.9)).enhance(1.2)
    MAP = np.asarray(m.resize((m.width*2, m.height*2), Image.LANCZOS), float)
    OUT = {}
    v, u = np.mgrid[-1:1:W*1j, -1:1:W*1j]
    for fi, fn in DIRS.items():
        img = np.asarray(ImageEnhance.Brightness(F[fi]).enhance(1.35), float).copy()
        dx, dy, dz = fn(u, v)
        with np.errstate(divide='ignore', invalid='ignore'):
            tt = -H / dy
        x, z = dx*tt, dz*tt
        hit = (dy < 0) & (x > TX[0]) & (x < TX[1]) & (z > TZ[0]) & (z < TZ[1])
        if hit.any():
            col = sample(WOOD, (x - TX[0])/(TX[1]-TX[0]), (z - TZ[0])/(TZ[1]-TZ[0]))
            m = hit & (x > MX[0]) & (x < MX[1]) & (z > MZ[0]) & (z < MZ[1])
            mc = sample(MAP, (x - MX[0])/(MX[1]-MX[0]), 1 - (z - MZ[0])/(MZ[1]-MZ[0]))
            col = np.where(m[..., None], mc, col)
            sh = hit & ~m & (x > MX[0]+.02) & (x < MX[1]+.03) & (z > MZ[0]-.03) & (z < MZ[1]-.02)
            col = np.where(sh[..., None], col*.55, col)
            light = np.clip(1.5 - 1.1*np.hypot(x, z - 0.65), .55, 1.5)[..., None]
            img = np.where(hit[..., None], np.clip(col*light, 0, 255), img)
        # передний торец стола
        with np.errstate(divide='ignore', invalid='ignore'):
            t2 = TZ[0] / dz
        y2, x2 = dy*t2, dx*t2
        edge = (dz > 0) & (y2 < -H) & (y2 > -H-0.05) & (x2 > TX[0]) & (x2 < TX[1])
        img[edge] = sample(WOOD, (x2[edge]-TX[0])/(TX[1]-TX[0]), (y2[edge]+H+0.05)/0.05*0.05) * 0.6
        with np.errstate(divide='ignore', invalid='ignore'):
            t4 = (TZ[0]+0.04) / dz
        y4, x4 = dy*t4, dx*t4
        for lx in (TX[0]+0.03, TX[1]-0.09):
            leg = (dz > 0) & (y4 < -H-0.05) & (y4 > -1.0) & (x4 > lx) & (x4 < lx+0.06) & ~hit
            img[leg] = sample(WOOD, (x4[leg]-lx)/0.06*0.16, (y4[leg]+1)/0.5) * 0.55
        # тень под столом
        t3 = np.where(dy < 0, -(H+0.05)/np.where(dy < 0, dy, -1), 0)
        under = (dy < 0) & ~hit & ~edge & (dx*t3 > TX[0]) & (dx*t3 < TX[1]) & (dz*t3 > TZ[0]) & (dz*t3 < TZ[1])
        img[under] *= .35
        OUT[fi] = Image.fromarray(img.astype('uint8'))

    for fi in (0, 5): OUT[fi] = ImageEnhance.Brightness(F[fi]).enhance(1.35)
    new = []
    for i, (x, flag, jpg, extra) in enumerate(f):
        b = io.BytesIO(); OUT[i].save(b, 'JPEG', quality=92); new.append((x, flag, b.getvalue(), extra))
    h = list(h); h[2], h[3] = W, W
    return jp6.build(h, new, g, t)
