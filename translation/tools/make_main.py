"""main_align.tsv + ko/main_fix.tsv -> ko/main.tsv (sheet,row,cn,ko,src)."""
import json, re

H = re.compile('[가-힣]')
en = json.load(open('en_book.json', encoding='utf8'))
E = {g['name']: dict((i, c) for i, c in g['rows']) for g in en['grids']}
cn = json.load(open('cn_book.json', encoding='utf8'))
C = {g['name']: dict((i, c) for i, c in g['rows']) for g in cn['grids']}
DEV = {'Test', 'DateDemo', 'IMDemo', 'ActionDemo', 'MapDemo'}

rows = {}
for l in open('main_align.tsv', encoding='utf8'):
    s, a, b, t, k, sc = l.rstrip('\n').split('\t')
    rows[(s, int(a))] = [t, k if (k and k != t) else '', 'official' if k and k != t else '']

for l in list(open('ko/main_fix.tsv', encoding='utf8'))[1:]:
    s, a, k, note = l.rstrip('\n').split('\t')
    a = int(a)
    if k.startswith('@K'):
        k = E[s][int(k[2:])][8]
    t = C[s][a][8]
    rows[(s, a)] = [t, k, 'fix:' + note]

miss = []
with open('ko/main.tsv', 'w', encoding='utf8') as f:
    f.write('sheet\trow\tcn\tko\tsrc\n')
    for (s, a), (t, k, src) in rows.items():
        cmd = C[s][a][0]
        if not k:
            if s not in DEV and cmd in ('', 'Selection', 'AddIM'):
                miss.append((s, a, t))
            continue
        f.write('\t'.join([s, str(a), t.replace('\n', '\\n'), k.replace('\n', '\\n'), src]) + '\n')
print('missing displayed:', len(miss))
for m in miss:
    print(*m, sep='\t')
