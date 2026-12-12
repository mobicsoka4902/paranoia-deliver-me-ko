"""CN 텍스처 중 영문판에 한국어/영어판이 있는 것을 골라 tex/ko/<file>__<pid>.png 로 만든다."""
import UnityPy, glob, json
import numpy as np
from PIL import Image, ImageFilter
CN = 'C:/paranoia_build/orig_cn/'
EN = glob.glob("D:/Program Files (x86)/Steam/steamapps/common/Paranoia Deliver Me/*_Data")[0] + '/'
# 모양으로 짝 찾는 것(장 제목 카드, 휴대폰 화면)
BYLOOK = ['第1章a','第1章b','第2章a','第2章b','第3章a','第3章b','第4章a','第4章b','第十重a','第十重b','五重','九重',
          '520_1','520_2','520_3','520_4','520_5','520_6','927-1','927-2','927-3','927-4','927-5','927-6','3','4','tool_tele01']
# 같은 이름으로 가져오는 것 (크기 다르면 원래 그림의 내용 영역에 맞춤)
BYNAME = ['reply01','reply02','tool_form01','tool_form02','highlight','输入框','琴键-八重 对话框- 确认','琴键-八重 对话框- 重置']

def texs(root, f):
    env = UnityPy.load(root + f)
    out = []
    for o in env.objects:
        if o.type.name == 'Texture2D':
            d = o.read()
            out.append((o.path_id, d.m_Name, d))
    return out

def key(im):
    return np.asarray(im.convert('RGB').resize((64, 36)).filter(ImageFilter.GaussianBlur(2)), dtype=float)

plan = []
for f in ('resources.assets', 'sharedassets0.assets'):
    c = texs(CN, f); e = texs(EN, f)
    eimg = {}
    for pid, n, d in e:
        if n in BYLOOK or n in BYNAME:
            eimg.setdefault(n, []).append(d.image)
    epool = [(n, im, key(im)) for n, ims in eimg.items() if n in BYLOOK for im in ims]
    for pid, n, d in c:
        if n in BYLOOK:
            ci = d.image
            ck = key(ci)
            cands = sorted(((np.abs(ck - k).mean(), en, im) for en, im, k in epool if im.size == ci.size), key=lambda x: x[0])
            same = [x for x in cands if x[1] == n]
            best = same[0] if same and (same[0][0] < 3 or n.startswith(('520_', '927-'))) else cands[0]
            if n.startswith(('520_', '927-')):
                best = (0,) + best[1:]
            if best[0] > 3:
                print('skip', n, best[:2]); continue
            best[2].save(f'tex/ko/{f}__{pid}.png'); plan.append([f, pid, n, best[1], round(best[0], 2)])
        elif n in BYNAME and n in eimg:
            ci = d.image.convert('RGBA'); ei = eimg[n][0].convert('RGBA')
            if ci.size != ei.size:
                bb = ci.getbbox() or (0, 0) + ci.size
                bw, bh = bb[2] - bb[0], bb[3] - bb[1]
                s = min(bw / ei.width, bh / ei.height)
                r = ei.resize((max(1, round(ei.width * s)), max(1, round(ei.height * s))), Image.LANCZOS)
                canvas = Image.new('RGBA', ci.size, (0, 0, 0, 0))
                canvas.paste(r, (bb[0] + (bw - r.width) // 2, bb[1] + (bh - r.height) // 2))
                ei = canvas
            ei.save(f'tex/ko/{f}__{pid}.png'); plan.append([f, pid, n, n, 'name'])
json.dump(plan, open('tex/plan_en.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)
for p in plan: print(p)

def fit(ei, ci):
    # 영문 그림의 내용 영역을 중국어 그림의 내용 영역 안에 비율 유지로 맞춤
    eb = ei.getbbox() or (0, 0) + ei.size
    ei = ei.crop(eb)
    bb = ci.getbbox() or (0, 0) + ci.size
    bw, bh = bb[2] - bb[0], bb[3] - bb[1]
    sc = min(bw / ei.width, bh / ei.height)
    r = ei.resize((max(1, round(ei.width * sc)), max(1, round(ei.height * sc))), Image.LANCZOS)
    canvas = Image.new('RGBA', ci.size, (0, 0, 0, 0))
    canvas.paste(r, (bb[0] + (bw - r.width) // 2, bb[1] + (bh - r.height) // 2))
    return canvas

# ---- 영문판 *_eng 그림 → 같은 이름(접미사 뺀) 중국어판 그림 ----
import re
plan2 = []
cnn = {}
for f in ('resources.assets', 'sharedassets0.assets'):
    for pid, n, d in texs('C:/paranoia_build/orig_cn/', f):
        cnn.setdefault(n, []).append((f, pid, d))
SKIP = {'gangster'}   # resources 의 gangster 는 캐릭터 그림
for f in ('resources.assets', 'sharedassets0.assets'):
    for pid, n, d in texs(EN, f):
        m = re.match(r'(.*?)_(eng|Eng)$', n)
        if not m or m.group(1) not in cnn:
            continue
        ei = d.image.convert('RGBA')
        for cf, cpid, cd in cnn[m.group(1)]:
            if cf == 'resources.assets' and m.group(1) in SKIP:
                continue
            ci = cd.image.convert('RGBA')
            out = ei
            if ci.size != ei.size:
                out = fit(ei, ci)
            out.save(f'tex/ko/{cf}__{cpid}.png')
            plan2.append([cf, cpid, m.group(1), n, ci.size == ei.size])
json.dump(plan2, open('tex/plan_eng.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)
print('eng', len(plan2), 'size differ', [p for p in plan2 if not p[4]])
