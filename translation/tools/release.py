"""out/ 빌드 결과로 xdelta → MD5를 bat에 넣기 → 검증 폴더에서 bat 적용 시험 → zip.
python -I -X utf8 repo/translation/tools/release.py  (C:\\paranoia_build 에서)"""
import hashlib, shutil, subprocess, zipfile, pathlib
B = pathlib.Path(r'C:\paranoia_build'); REPO = B / 'repo'; ORIG = B / 'orig_cn'; OUT = B / 'out/DeliverMe_Data'
WORK = B / 'xd'; VER = B / 'verify'; XD = REPO / 'korean_patch/xdelta3.exe'
VERSION = '1.0.1'
FILES = {'level0': 'level0', 'sharedassets0': 'sharedassets0.assets', 'resources': 'resources.assets'}
ORIG_MD5 = {'level0': 'b63ef30d39c41e8d2b6582079474536b', 'sharedassets0': 'd58ced83bbcd7edce6d725fc7c60b9fd', 'resources': '6ec2544814cff85bf83ae6d4cb8744ef'}
def md5(p):
    h = hashlib.md5()
    with open(p, 'rb') as f:
        for c in iter(lambda: f.read(1 << 20), b''): h.update(c)
    return h.hexdigest()
WORK.mkdir(exist_ok=True)
new = {}
for k, fn in FILES.items():
    assert md5(ORIG / fn) == ORIG_MD5[k], k
    x = WORK / f'{k}.xdelta'
    subprocess.run([str(XD), '-e', '-9', '-f', '-B', '1073741824', '-s', str(ORIG / fn), str(OUT / fn), str(x)], check=True)
    new[k] = md5(OUT / fn)
    subprocess.run([str(XD), '-d', '-f', '-B', '1073741824', '-s', str(ORIG / fn), str(x), str(WORK / 'rt.bin')], check=True)
    assert md5(WORK / 'rt.bin') == new[k], k
    shutil.copyfile(x, REPO / 'korean_patch' / f'{k}.xdelta')
    print(k, new[k], x.stat().st_size, flush=True)
(WORK / 'rt.bin').unlink()
s = (REPO / 'translation/tools/apply_template.bat').read_bytes().decode('utf8')
assert '\r\n' in s
for k in FILES:
    s = s.replace(f'@O_{k}@', ORIG_MD5[k]).replace(f'@N_{k}@', new[k])
assert '@' not in s.replace('@echo', '')
bat = REPO / '한글패치_적용.bat'
bat.write_bytes(s.encode('utf8'))
# 검증 폴더에서 bat 실제 적용
if VER.exists(): shutil.rmtree(VER)
(VER / 'DeliverMe_Data').mkdir(parents=True)
for k, fn in FILES.items(): shutil.copyfile(ORIG / fn, VER / 'DeliverMe_Data' / fn)
shutil.copytree(REPO / 'korean_patch', VER / 'korean_patch')
shutil.copyfile(bat, VER / 'apply.bat')
r = subprocess.run(['cmd', '/c', str(VER / 'apply.bat')], cwd=VER, input=b'\r\n', capture_output=True)
print(r.stdout.decode('utf8', 'replace'))
ok = all(md5(VER / 'DeliverMe_Data' / fn) == new[k] for k, fn in FILES.items())
print('BAT VERIFY', 'OK' if ok else 'FAIL')
z = REPO / f'release/DeliverMe_ko_v{VERSION}.zip'
with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as f:
    f.write(bat, '한글패치_적용.bat')
    for n in [f'{k}.xdelta' for k in FILES] + ['xdelta3.exe', 'xdelta3_COPYING.txt', 'xdelta3_README.txt']:
        f.write(REPO / 'korean_patch' / n, f'korean_patch/{n}')
print('zip', z, z.stat().st_size)
