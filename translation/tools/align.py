"""Align CN scenario rows with EN(Korean) rows per sheet (banded DP using
command keys + text features) and write main_align.tsv.

columns: sheet, cn_row, en_row, cn_text, ko_text, score
"""
import json, re, math, sys

H = re.compile('[\uac00-\ud7a3]')
Z = re.compile('[\u4e00-\u9fff]')
cn = json.load(open('cn_book.json', encoding='utf8'))
en = json.load(open('en_book.json', encoding='utf8'))
EN = {g['name']: g for g in en['grids']}
SKIP = {'DLC1', 'DLC2', 'DLC3'}
BAND = 80
GAP = -1.5
NEG = -1e9


def norm(c):
    c = list(c)
    while c and c[-1] == '':
        c.pop()
    return c


def textcol(rows):
    for _, c in rows:
        if c[:1] == ['Command']:
            return c.index('Text')
    return 8


def feats(t):
    t = re.sub(r'<[^>]*>', '', t)
    return dict(
        ell=len(re.findall(r'…+|\.{2,}', t)),
        q=len(re.findall(r'[？?]+', t)),
        ex=len(re.findall(r'[！!]+', t)),
        dash=len(re.findall(r'[—－-]{2,}|——', t)),
        n=len(re.sub(r'[\s\W_]', '', t)),
        names=frozenset(k for k, v in NAMES.items() if re.search(v, t, re.I)),
    )


NAMES = {'ll': '泠珞|ling ?luo|luo ?luo|珞珞|링뤄', 'ly': '零羽|ling ?yu', 'yy': '颜语|yan ?yu',
         'lgy': '龙吟|long ?yin', 'mm': '墨默|mo ?mo', 'ck': '辰柯|chen ?ke'}


def sim(a, b):
    if not a['n'] and not b['n']:
        return 1.0
    s = 1.5
    s -= 0.6 * abs(a['ell'] - b['ell'])
    s -= 0.6 * abs(a['q'] - b['q'])
    s -= 0.4 * abs(a['ex'] - b['ex'])
    s -= 0.3 * abs(a['dash'] - b['dash'])
    s += 0.8 * len(a['names'] & b['names']) - 0.8 * len(a['names'] ^ b['names'])
    if a['n'] and b['n']:
        s -= 1.2 * abs(math.log(b['n'] / (a['n'] * 1.25)))
    else:
        s -= 1.5
    return s


def prep(rows):
    ti = textcol(rows)
    out = []
    for idx, c in rows:
        c2 = norm(c)
        t = c2[ti] if ti < len(c2) else ''
        k = tuple(norm([x for i, x in enumerate(c2) if i != ti]))
        istext = (c2[:1] in ([''], []) or c2[0] in ('Selection', 'AddIM') or bool(H.search(t))) and bool(t)
        out.append((idx, c2, t, k, istext, feats(t)))
    return out


def align(A, B, content=False):
    n, m = len(A), len(B)
    scale = m / max(n, 1)
    S = {}
    P = {}
    S[(0, 0)] = 0.0
    for i in range(n + 1):
        c = int(i * scale)
        for j in range(max(0, c - BAND), min(m, c + BAND) + 1):
            if i == 0 and j == 0:
                continue
            best, bp = NEG, None
            if i > 0 and (i - 1, j) in S:
                v = S[(i - 1, j)] + GAP
                if v > best: best, bp = v, (i - 1, j, 'a')
            if j > 0 and (i, j - 1) in S:
                v = S[(i, j - 1)] + GAP
                if v > best: best, bp = v, (i, j - 1, 'b')
            if i > 0 and j > 0 and (i - 1, j - 1) in S:
                a, b = A[i - 1], B[j - 1]
                if content:
                    sc = sim(a[5], b[5]) + (1.0 if a[3] == b[3] else 0.0) - 0.3
                elif a[3] == b[3]:
                    sc = 2.0 if not a[4] else 0.5 + sim(a[5], b[5])
                elif a[4] and b[4] and a[1][:1] == b[1][:1]:
                    sc = -1.0 + sim(a[5], b[5])
                else:
                    sc = NEG
                if sc > NEG / 2:
                    v = S[(i - 1, j - 1)] + sc
                    if v > best: best, bp = v, (i - 1, j - 1, 'm')
            if bp:
                S[(i, j)] = best
                P[(i, j)] = bp
    i, j = n, m
    pairs = {}
    while (i, j) != (0, 0):
        pi, pj, op = P[(i, j)]
        if op == 'm':
            pairs[i - 1] = j - 1
        i, j = pi, pj
    return pairs


res = []
for g in cn['grids']:
    name = g['name']
    if name in SKIP or name not in EN:
        continue
    A, B = prep(g['rows']), prep(EN[name]['rows'])
    ta = [i for i, a in enumerate(A) if a[4]]
    tb = [j for j, b in enumerate(B) if b[4]]
    p2 = align([A[i] for i in ta], [B[j] for j in tb], content=True)
    pairs = {ta[i]: tb[j] for i, j in p2.items()}
    for ai, a in enumerate(A):
        if not a[4] or not Z.search(a[2]):
            continue
        if ai in pairs:
            b = B[pairs[ai]]
            res.append((name, a[0], b[0], a[2], b[2], round(sim(a[5], b[5]), 2)))
        else:
            res.append((name, a[0], '', a[2], '', ''))
    print(name, len(A), len(B), file=sys.stderr)

with open('main_align.tsv', 'w', encoding='utf8') as f:
    for r in res:
        f.write('\t'.join(str(x).replace('\t', '\\t').replace('\n', '\\n') for x in r) + '\n')
