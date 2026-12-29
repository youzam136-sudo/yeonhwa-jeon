import os
import base64, io, json
from PIL import Image
T = '/home/claude/out/Yeonhwa_투명'
H = '/home/claude/hd/Yeonhwa'

def uri(path, maxw, alpha=True, q=80, lossless=False, trim=True):
    im = Image.open(path).convert('RGBA' if alpha else 'RGB')
    if alpha and trim:
        bb = im.getchannel('A').point(lambda v: 255 if v > 24 else 0).getbbox()
        if bb: im = im.crop(bb)
    if im.width > maxw:
        im = im.resize((maxw, round(im.height * maxw / im.width)), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, 'WEBP', lossless=True, quality=90, method=6) if lossless else im.save(b, 'WEBP', quality=q)
    return 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()

imgs = {}
for n in ['연화방', '서당', '규방대청', '악공마당', '화실', '약방', '활터', '장터', '주막']:
    imgs['bg_' + n] = uri(f'{H}/05_배경/{n}.png', 1280, alpha=False, q=72)
for a in ['10', '14', '18']:
    imgs['yh_' + a] = uri(f'{T}/01_주인공/연화_{a}세.png', 2000, q=95)
imgs['kk_full'] = uri('/home/claude/proto2/kk_full.png', 2000, lossless=True)
import glob as _gr
for f in _gr.glob('/home/claude/proto2/sick/*.png'): imgs[os.path.basename(f)[:-4]] = uri(f, 900, q=86, alpha=not os.path.basename(f).startswith('bg_'))
for f in _gr.glob('/home/claude/proto2/fest/*.png'): imgs['fs_' + os.path.basename(f)[:-4]] = uri(f, 820, q=86)
for f in _gr.glob('/home/claude/proto2/mapcut/*.png'): imgs['mc_' + os.path.basename(f)[:-4]] = uri(f, 900, q=86, trim=False)
for f in _gr.glob('/home/claude/proto2/rivals_full/*.png'): imgs['rvf_' + os.path.basename(f)[:-4]] = uri(f, 820, q=86)
for f in _gr.glob('/home/claude/proto2/festcg/*.png'): imgs['fcg_' + os.path.basename(f)[:-4]] = uri(f, 1400, alpha=False, q=80)
for f in _gr.glob('/home/claude/proto2/young/*.png'): imgs['y_' + os.path.basename(f)[:-4]] = uri(f, 820, q=86)
for f in _gr.glob('/home/claude/proto2/endings/*.png'): imgs['end_' + os.path.basename(f)[:-4]] = uri(f, 1400, alpha=False, q=80)
for f in _gr.glob('/home/claude/proto2/lore/*.png'): imgs['lore_' + os.path.basename(f)[:-4]] = uri(f, 1400, alpha=False, q=80)
for f in _gr.glob('/home/claude/proto2/acc/*.png'): imgs['it_' + os.path.basename(f)[:-4]] = uri(f, 260, q=88)
for f in _gr.glob('/home/claude/proto2/magic/*.png'):
    n = os.path.basename(f)[:-4]; pre = {'item': 'mg_', 'char': 'ms_', 'bg': 'msb_'}.get(n.split('_')[0])
    if pre: imgs[pre + n.split('_', 1)[1]] = uri(f, 1400 if pre == 'msb_' else 820, alpha=pre != 'msb_', q=82)
for f in _gr.glob('/home/claude/proto2/bobu/*.png'): imgs['bb_' + os.path.basename(f)[:-4]] = uri(f, 400, q=86)
for f in _gr.glob('/home/claude/proto2/minigame/*.png'):
    n = os.path.basename(f)[:-4]; imgs['mgx_' + n] = uri(f, 1400 if n.endswith(('_bg', '_intro', '_paper', '_strings')) else 520, alpha=not n.endswith(('_bg', '_intro', '_paper')), q=82)
for f in _gr.glob('/home/claude/proto2/food/*.png'): imgs['food_' + os.path.basename(f)[:-4]] = uri(f, 400, q=86)
for f in _gr.glob('/home/claude/proto2/events/*.png'): imgs['ev_' + os.path.basename(f)[:-4]] = uri(f, 1400, alpha=False, q=80)
for f in _gr.glob('/home/claude/proto2/rivals/*.png'): imgs['rv_' + os.path.basename(f)[:-4]] = uri(f, 520, q=88)
imgs['kk_sleepy'] = uri('/home/claude/proto2/kk_sleepy.png', 640, q=90)
for f in ['기본', '걱정', '우쭐', '웃음', '잔소리']:
    imgs['kk_' + f] = uri(f'{T}/01_주인공/깨비_{f}.png', 220, q=92)
for n, k in [('한양','map_한양'), ('조선팔도','map_팔도')]:
    imgs[k] = uri(f'{H}/06_지도/{n}.png', 1400, alpha=False, q=74)
import os
for c in ['맵시', '검술', '서당', '예절', '가야금', '그림', '의술', '활쏘기', '실패', '심부름', '장사', '주막', '빨래', '필사', '포목', '대장간', '장부', '집휴식', '산책', '구경', '뱃놀이', '피서', '바다', '서예', '산학', '자수', '춤', '시짓기', '예법', '침술', '병법']:
    for n in range(1, 5):
        f = f'{T}/09_수업/{c}_{n}.png'
        if os.path.exists(f): imgs[f'c_{c}_{n}'] = uri(f, 820, q=84)
        for ag in (8, 14, 18):
            f2 = f'{T}/09_수업/{c}_{n}_{ag}세.png'
            if os.path.exists(f2): imgs[f'c_{c}_{n}_{ag}'] = uri(f2, 820, q=84)
for n in ['연못정자', '저잣거리', '한강뱃놀이', '계곡', '바닷가바위', '빨래터', '서책방', '포목점', '대장간', '장부방', '잔칫집마당', '사랑방', '자수방', '뒤뜰수련장', '연습마당', '상궁처소', '약재상', '궁궐정문', '궁궐안뜰', '공주정원', '중궁전']:
    imgs['bg_' + n] = uri(f'{H}/05_배경/{n}.png', 1280, alpha=False, q=72)

U = '/home/claude/ui_in/12_UI/'
UI = {'medal':('P01_프로필메달',300),'plate':('P02_프로필이름판',800),'pill':('P03_자원바틀',600),'coin':('P04_엽전아이콘',120),'hp':('P05_체력아이콘',120),'ul':('P06_울화아이콘',120),'set':('P07_설정버튼',140),
 'ring':('P08_메뉴버튼_보통',220),'ring_on':('P09_메뉴버튼_선택됨',220),'m_home':('P10_집',170),'m_hanyang':('P11_한양',170),'m_paldo':('P12_팔도유람',170),'m_stats':('P13_능력',170),'m_shop':('P14_상점',170),
 'strip':('P17_대사띠',1300),'face':('P18_깨비얼굴테',200),'go':('P19_이번달시작틀',800),'go_off':('P20_이번달시작틀_비활성',800),
 'slot_empty':('P21_일정칸_빈칸',900),'slot_full':('P22_일정칸_채워짐',900),'slot_sel':('P23_일정칸_선택테두리',900),'drawer':('P24_서랍판',1500),
 'tabbar':('P25_탭바',600),'tab_on':('P26_탭_선택됨',360),'card':('P27_할일목록칸',900),'card_on':('P28_할일목록칸_선택됨',900),
 'notice':('P29_알림창',1300),'ok':('P30_확인버튼',600),'no':('P31_취소버튼',600),'close':('P32_닫기버튼',160),'sec':('P33_능력치제목띠',1000),'gauge':('P34_능력치막대',900)}
USE_UI = False
if USE_UI:
    for k,(n,w) in UI.items(): imgs['ui_' + k] = uri(U + n + '.png', w, q=88)
import glob as _g

import glob as _g2
for f in sorted(set(_g2.glob(f'{H}/05_배경/*_저녁.png') + _g2.glob(f'{H}/05_배경/*_밤.png') + _g2.glob(f'{H}/05_배경/*_여름*.png') + _g2.glob(f'{H}/05_배경/*_가을*.png') + _g2.glob(f'{H}/05_배경/*_겨울*.png'))):
    imgs['bg_' + os.path.basename(f)[:-4]] = uri(f, 1280, alpha=False, q=72)
for n, k in [('한양_저녁','map_한양_저녁'), ('조선팔도_저녁','map_팔도_저녁')]:
    if os.path.exists(f'{H}/06_지도/{n}.png'): imgs[k] = uri(f'{H}/06_지도/{n}.png', 1400, alpha=False, q=74)

for f in _g.glob('/home/claude/proto2/ui4/*.png'):
    n=os.path.basename(f)[:-4]; mw = 1500 if n.startswith('B08') else 700 if n[0] in 'AE' else 120
    imgs['u_' + n] = uri(f, mw, q=86)

for f in _g.glob('/home/claude/proto2/ui3d/*.png'):
    imgs['u3_' + os.path.basename(f)[3:-4]] = uri(f, 300, q=88)

for f in _g.glob('/home/claude/proto2/uimod/*.png'):
    imgs['u_m_' + os.path.basename(f)[:-4]] = uri(f, 700, q=90)
for f in _g.glob('/home/claude/proto2/ui/ic_*.png'): imgs[os.path.basename(f)[:-4]] = uri(f, 260, alpha=False, q=84)
R = '/home/claude/res_in/15_결과/'
for k, n in [('great','대성공'),('ok','성공'),('fail','실패'),('rest','휴식'),('sick','병')]: imgs['res_' + k] = uri(R + '결과_' + n + '.png', 320, q=88)
for k, n in [('great','대성공'),('ok','성공'),('fail','실패'),('rest','휴식'),('sick','앓아누움')]: imgs['sym_' + k] = uri('/home/claude/proto2/sym/상징_' + n + '.png', 720, q=86)
for k, n in [('wait','대기'),('cur','진행중'),('done','완료')]: imgs['bead_' + k] = uri(R + '진행구슬_' + n + '.png', 170, q=88)
for se in ['봄','여름','가을','겨울','무명','산호한복','남장도포','철릭','춤옷','비단당의','원삼','색동2','삼베','도롱이','추석빔','털배자','설빔','단오빔']:
    for ag in [10, 14, 18]: imgs[f'o_{se}_{ag}'] = uri(f'{T}/07_의상/{se}_{ag}세.png', 760, q=80)
    if os.path.exists(f'{T}/07_의상/{se}_8세.png'): imgs[f'o_{se}_8'] = uri(f'{T}/07_의상/{se}_8세.png', 760, q=80)
for se in ['꽃구름한복', '선녀날개옷']:   # 버드내 선물 옷: 그림이 들어오면 자동으로 씀
    for ag in [10, 14, 18]:
        if os.path.exists(f'{T}/07_의상/{se}_{ag}세.png'): imgs[f'o_{se}_{ag}'] = uri(f'{T}/07_의상/{se}_{ag}세.png', 760, q=80)
for n in ['목검','각궁','환도','가죽조끼','두정갑','보따리']: imgs['it_' + n] = uri(f'{T}/10_아이콘/{n}.png' if n != '각궁' else '/home/claude/proto2/ui/각궁_fix.png', 260, q=88)
for n in ['도깨비불','장난꾸러기도깨비','두꺼비','샘물선녀']: imgs['m_' + n] = uri(f'{T}/04_설화/{n}.png', 800, q=88)
for n in ['포목점','대장간','뒷산오솔길','옹달샘','연화집','추석대회장','백일장','대비전','편전','무당집']: imgs['bg_' + n] = uri(f'{H}/05_배경/{n}.png', 1280, alpha=False, q=72)
tpl = open('/home/claude/proto2/template.html', encoding='utf-8').read()
# 글꼴: 화면에 쓰인 글자만 골라 작게 만들어 넣기
import base64, io, string
from fontTools import subset
from fontTools.ttLib import TTFont
chars = set(tpl) | set(string.printable) | set('·…“”‘’—−→←↑↓✦✕年月日錢力火藥市酒休事蓮成大失') | set(chr(c) for c in range(0xAC00, 0xAC00 + 0))
def font_uri(path):
    f = TTFont(path); o = subset.Options(); o.flavor = 'woff2'; o.layout_features = ['*']
    sb = subset.Subsetter(o); sb.populate(text=''.join(chars)); sb.subset(f)
    b = io.BytesIO(); f.flavor = 'woff2'; f.save(b); return 'data:font/woff2;base64,' + base64.b64encode(b.getvalue()).decode()
F = '/home/claude/fonts/'
fontcss = ''.join(f"@font-face{{font-family:'{fam}';src:url({font_uri(F + fn)}) format('woff2');font-weight:{w};font-display:block}}"
    for fam, fn, w in [('Busan Dandi', 'BusanDandi-L.ttf', 300), ('Busan Dandi', 'BusanDandi-M.ttf', 400), ('Busan Dandi', 'BusanDandi-B.ttf', 700), ('Busan Dandi', 'BusanDandi-B.ttf', 800)])
for n in ['대비','임금','사기꾼보부상','김훈장','윤마님','박악사','송화원','허의원','강교관','방물장수','주모','빨래터아낙들','서책방주인','포목점주인','대장장이','황객주','기방예인','운정선생','최사범','김상궁','수문장','내관','공주','중전','떠돌이화원','상단행수아들','내금위무관','세자_잠행','의적두령','암행어사','보부상','약재상주인','곱단할멈','무당','아전','깨비도령']:
    if os.path.exists(f'{T}/02_등장인물/{n}.png'): imgs['t_' + n] = uri(f'{T}/02_등장인물/{n}.png', 900, q=92)
import hashlib, shutil
D = '/home/claude/yeonhwa-jeon'; shutil.rmtree(D + '/img', ignore_errors=True); os.makedirs(D + '/img', exist_ok=True)
paths = {}
for k, v in imgs.items():
    head, b64 = v.split(',', 1); ext = head.split('/')[1].split(';')[0]
    data = base64.b64decode(b64); fn = 'img/' + hashlib.md5(data).hexdigest()[:12] + '.' + ext
    open(D + '/' + fn, 'wb').write(data); paths[k] = fn

# 주 카드용: 활동·나이별로 가장 세로로 긴(서 있는) 동작 번호
import base64 as _b64, io as _io
TALL = {}
for _k, _v in imgs.items():
    if not _k.startswith('c_'): continue
    _p = _k.split('_')
    if len(_p) < 3 or not _p[2].isdigit(): continue
    _ag = _p[3] if len(_p) > 3 else '10'
    _im = Image.open(_io.BytesIO(_b64.b64decode(_v.split(',', 1)[1]))); _r = _im.height / _im.width
    _key = _p[1] + '_' + _ag
    if _key not in TALL or _r > TALL[_key][1]: TALL[_key] = (int(_p[2]), _r)
TALL = {k: v[0] for k, v in TALL.items()}
tpl = tpl.replace('__TALL__', json.dumps(TALL, ensure_ascii=False))
open(D + '/index.html', 'w', encoding='utf-8').write(tpl.replace('__IMAGES__', json.dumps(paths, ensure_ascii=False)).replace('<style>', '<style>' + fontcss, 1))
html = tpl.replace('__IMAGES__', json.dumps(imgs)).replace('<style>', '<style>' + fontcss, 1)
open('/home/claude/proto2/index.html', 'w', encoding='utf-8').write(html)
print(len(html) // 1024, 'KB')
