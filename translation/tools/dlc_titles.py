"""DLC 제목 그림 3장의 한자를 지우고 한국어 제목을 넣어 tex/ko/resources.assets__<pid>.png 로 저장."""
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SERIF = 'C:/Windows/Fonts/NotoSerifKR-VF.ttf'
def font(size, w='Medium'):
    f = ImageFont.truetype(SERIF, size)
    try: f.set_variation_by_name(w)
    except Exception: pass
    return f
def inpaint(img, mask, r=9):
    a = cv2.cvtColor(np.asarray(img.convert('RGB')), cv2.COLOR_RGB2BGR)
    out = cv2.inpaint(a, mask, r, cv2.INPAINT_TELEA)
    return Image.fromarray(cv2.cvtColor(out, cv2.COLOR_BGR2RGB))
def glowtext(base, xy, text, f, fill, glow, grad=6, anchor='la'):
    layer = Image.new('RGBA', base.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).text(xy, text, font=f, fill=glow, anchor=anchor)
    g = layer.filter(ImageFilter.GaussianBlur(grad))
    base.alpha_composite(g); base.alpha_composite(g)
    ImageDraw.Draw(base).text(xy, text, font=f, fill=fill, anchor=anchor)

# ---- DLC1: 与你闪耀之日 ----
im = Image.open('tex/cn/DLC1_0.png').convert('RGB')
a = np.asarray(im).astype(int)
gray = a.mean(2)
bg = cv2.medianBlur(gray.astype(np.uint8), 61).astype(int)
m = ((gray - bg) > 12).astype(np.uint8) * 255
box = np.zeros_like(m); box[462:605, 752:1200] = 1     # 한자 줄 + 영어 부제
m = m * box
m = cv2.dilate(m, np.ones((9, 9), np.uint8))
im = inpaint(im, m, 15).convert('RGBA')
glowtext(im, (768, 540), '너와 빛나는 날', font(66, 'Regular'), (255, 255, 255, 255), (255, 255, 255, 220), 5, 'ls')
glowtext(im, (768, 590), '「Shinning With You」', font(36, 'Regular'), (255, 255, 255, 255), (255, 255, 255, 200), 4, 'ls')
im.convert('RGB').save('tex/ko/resources.assets__967.png')
im.convert('RGB').crop((560, 360, 1360, 680)).save('tex/preview_dlc1.png')

# ---- DLC2: 不落的流星 ----
im = Image.open('tex/cn/DLC2_0.png').convert('RGB')
a = np.asarray(im).astype(int)
gray = a.mean(2)
m = np.zeros(gray.shape, np.uint8)
reg = (slice(370, 720), slice(60, 590))
sub = a[reg]
lb = cv2.medianBlur(gray.astype(np.uint8), 81).astype(int)[reg]
white = (gray[reg] - lb) > 9
pink = (sub[..., 0] - sub[..., 2] > 25)
m[reg] = ((white | pink) * 255).astype(np.uint8)
cv2.circle(m, (536, 426), 34, 255, -1)
m = cv2.dilate(m, np.ones((13, 13), np.uint8))
im = inpaint(im, m, 15).convert('RGBA')
d = ImageDraw.Draw(im)
f1 = font(78, 'Medium'); f2 = font(190, 'Medium')
# 지지(분홍 상자) 않는 / 유성 ✦
x, y = 80, 470
w1 = d.textlength('지지', font=f1)
d.rectangle((x - 6, y - 70, x + w1 + 6, y + 14), fill=(236, 64, 122, 255))
glowtext(im, (x, y), '지지', f1, (255, 255, 255, 255), (255, 120, 170, 160), 4, 'ls')
glowtext(im, (x + w1 + 22, y), '않는', f1, (255, 255, 255, 255), (180, 200, 255, 140), 4, 'ls')
glowtext(im, (x + 70, y + 210), '유성', f2, (255, 255, 255, 255), (180, 200, 255, 150), 6, 'ls')
# 반짝이 (원본 ✦ 위치 근처를 살림)
sx, sy = int(x + 70 + d.textlength('유성', font=f2) + 6), y + 30
star = [(sx, sy - 26), (sx + 7, sy - 7), (sx + 26, sy), (sx + 7, sy + 7), (sx, sy + 26), (sx - 7, sy + 7), (sx - 26, sy), (sx - 7, sy - 7)]
d.polygon(star, fill=(255, 255, 255, 255))
im.convert('RGB').save('tex/ko/resources.assets__293.png')
im.convert('RGB').resize((960, 540)).save('tex/preview_dlc2.png')

# ---- DLC3: 一线阳光 (네 모서리) ----
im = Image.open('tex/cn/DLC3_0.png').convert('RGB')
a = np.asarray(im).astype(int)
gray = a.mean(2)
m = np.zeros(gray.shape, np.uint8)
for (y0, y1, x0, x1) in [(404, 442, 760, 852), (336, 434, 1012, 1104), (596, 694, 1070, 1164), (656, 744, 806, 908)]:
    big = cv2.medianBlur(gray.astype(np.uint8), 45).astype(int)
    s = gray[y0:y1, x0:x1]
    m[y0:y1, x0:x1] = ((big[y0:y1, x0:x1] - s) > 18) * 255
m = cv2.dilate(m.astype(np.uint8), np.ones((7, 7), np.uint8))
im = inpaint(im, m, 9).convert('RGBA')
d = ImageDraw.Draw(im)
f = font(84, 'Regular')
col = (25, 20, 18, 255)
d.text((790, 418), '한', font=font(62, 'Regular'), fill=col, anchor='mm')
d.text((1060, 395), '햇', font=f, fill=col, anchor='mm')
d.text((1115, 640), '살', font=f, fill=col, anchor='mm')
d.text((860, 700), '줄기', font=font(64, 'Regular'), fill=col, anchor='mm')
im.convert('RGB').save('tex/ko/resources.assets__373.png')
im.convert('RGB').resize((960, 540)).save('tex/preview_dlc3.png')

# ---- 시작 경고 화면 (영문판 그림에서 본문만 지우고 한국어로) ----
im = Image.open('tex/ko/sharedassets0.assets__48.png').convert('RGB') if False else None
import UnityPy as _U, glob as _g
_EN = _g.glob('D:/Program Files (x86)/Steam/steamapps/common/Paranoia Deliver Me/*_Data')[0] + '/'
for _o in _U.load(_EN + 'sharedassets0.assets').objects:
    if _o.type.name == 'Texture2D' and _o.peek_name() == '免责声明_Eng':
        im = _o.read().image.convert('RGB')
a = np.asarray(im).astype(int)
gray = a.mean(2)
lb = cv2.medianBlur(gray.astype(np.uint8), 41).astype(int)
m = (((gray - lb) > 25) * 255).astype(np.uint8)
mm = np.zeros_like(m); mm[470:720, 180:1740] = m[470:720, 180:1740]
mm = cv2.dilate(mm, np.ones((7, 7), np.uint8))
im = inpaint(im, mm, 9).convert('RGBA')
d = ImageDraw.Draw(im)
f = font(34, 'Regular')
lines = ['본 작품에는 다소 잔혹한 폭력·공포 장면과 범죄 행위가 포함되어 있습니다.',
         '이를 실제로 따라 하면 범죄가 되어 처벌받을 수 있으니, 절대 모방하지 마십시오.',
         '본 작품은 허구이며, 등장하는 모든 인물과 단체의 이름은 지어낸 것으로',
         '실제 인물·단체와는 아무런 관련이 없습니다.']
for i, t in enumerate(lines):
    d.text((960, 500 + i * 64), t, font=f, fill=(235, 230, 222, 255), anchor='mm')
im.convert('RGB').save('tex/ko/sharedassets0.assets__48.png')
im.convert('RGB').resize((960, 540)).save('tex/caution_prev.png')
