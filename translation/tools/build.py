"""Build Korean sharedassets0.assets + level0 for the Chinese edition (779640).

python -I -X utf8 tools/build.py  -> out/DeliverMe_Data/{sharedassets0.assets,level0}
Inputs: orig_cn/ (untouched copies), ko/*.tsv
"""
import os, re, struct, sys, csv
sys.path.insert(0, os.path.dirname(__file__))
import UnityPy
import book

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
OUT = 'out/DeliverMe_Data'
os.makedirs(OUT, exist_ok=True)


def tsv(path):
    with open(path, encoding='utf8') as f:
        rows = [l.rstrip('\n').split('\t') for l in f]
    return [dict(zip(rows[0], r)) for r in rows[1:] if r and r[0]]


def unesc(s):
    return s.replace('\\n', '\n')


# ---------- scenario book ----------
text = {}
for r in tsv('ko/main.tsv'):
    text[(r['sheet'], int(r['row']))] = (r['cn'], unesc(r['ko']))
for r in tsv('ko/dlc.tsv'):
    if r['ko']:
        text[(r['sheet'], int(r['row']))] = (r['cn'], unesc(r['ko']))

env = UnityPy.load('orig_cn/sharedassets0.assets')
objs = {o.path_id: o for o in env.objects}

o = objs[844]
bk = book.parse(o.get_raw_data())
n = 0
for g in bk['grids']:
    s = book.sheet(g['name'])
    ti = 8
    for idx, cells, a, b in g['rows']:
        if cells[:1] == ['Command']:
            ti = cells.index('Text')
            continue
        k = text.get((s, idx))
        if not k:
            continue
        cn, ko = k
        assert cells[ti].replace('\n', '\\n') == cn.replace('\n', '\\n') or cells[ti] == unesc(cn), (s, idx, cells[ti][:30], cn[:30])
        cells[ti] = ko
        n += 1
o.set_raw_data(book.build(bk))
print('scenario lines', n)

# ---------- Boot.chapter: Localize ----------
loc = {}
for p in ('ko/localize_names.tsv', 'ko/localize_ui.tsv'):
    for r in tsv(p):
        loc[r['key']] = r['ko']
o = objs[843]
ch = book.parse(o.get_raw_data())
G = {book.sheet(g['name']): g for g in ch['grids']}
L = G['Localize']
hdr = L['rows'][0][1]
ncol = len(hdr)
have = set()
for row in L['rows'][1:]:
    cells = row[1]
    if cells and cells[0] in loc:
        while len(cells) < ncol:
            cells.append('')
        for i in range(1, ncol):
            cells[i] = loc[cells[0]]
        have.add(cells[0])
nxt = max(r[0] for r in L['rows']) + 1
tmpl = L['rows'][-1]
for k, v in loc.items():
    if k in have:
        continue
    L['rows'].append([nxt, [k] + [v] * (ncol - 1), tmpl[2], tmpl[3]])
    nxt += 1
o.set_raw_data(book.build(ch))
print('localize keys', len(loc), 'added', len(loc) - len(have))


# ---------- textures ----------
import glob as _glob
from PIL import Image as _Image


def patch_textures(env, fname):
    n = 0
    want = {}
    for path in _glob.glob(f'tex/ko/{fname}__*.png'):
        want[int(path.rsplit('__', 1)[1][:-4])] = path
    for o in env.objects:
        if o.path_id in want:
            d = o.read()
            img = _Image.open(want[o.path_id])
            fmt = d.m_TextureFormat
            if fmt in (28, 29):           # crunch 는 다시 못 만들어서 DXT 로
                fmt = 12 if fmt == 29 else 10
            rgba = img.convert('RGBA')
            has_alpha = rgba.getextrema()[3][0] < 255
            if has_alpha and fmt in (3, 10):   # 알파가 필요한데 원래 형식에 알파가 없으면 DXT5/RGBA32 로
                fmt = 12 if fmt == 10 else 4
            d.set_image(rgba if fmt in (4, 12) else img.convert('RGB'), target_format=fmt)
            d.save()
            n += 1
    assert n == len(want), (fname, n, len(want))
    return n

print('sharedassets textures', patch_textures(env, 'sharedassets0.assets'))
with open(f'{OUT}/sharedassets0.assets', 'wb') as f:
    f.write(env.file.save())

# ---------- level0 UI texts ----------
ui = {unesc(r['cn']): unesc(r['ko']) for r in tsv('ko/ui.tsv')}


def lp(s):
    b = s.encode('utf8')
    return struct.pack('<i', len(b)) + b + b'\0' * ((-len(b)) % 4)


env0 = UnityPy.load('orig_cn/level0')
cnt = 0
for o in env0.objects:
    if o.type.name != 'MonoBehaviour':
        continue
    raw = o.get_raw_data()
    new = raw
    done = set()
    for cn, ko in ui.items():
        pat = lp(cn)
        i = new.find(pat)
        if i >= 0 and cn not in done:
            new = new[:i] + lp(ko) + new[i + len(pat):]
            done.add(cn)
    if new != raw:
        o.set_raw_data(new)
        cnt += 1
with open(f'{OUT}/level0', 'wb') as f:
    f.write(env0.file.save())
print('level0 objects patched', cnt)

envr = UnityPy.load('orig_cn/resources.assets')
print('resources textures', patch_textures(envr, 'resources.assets'))
with open(f'{OUT}/resources.assets', 'wb') as f:
    f.write(envr.file.save())
