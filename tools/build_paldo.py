# 팔도 유람 6길 + 대사 판정 모듈을 본편 저장소에 넣는다.
# 사용: python3 tools/build_paldo.py <압축 푼 통합판 폴더>
import sys, os, re, shutil, io, string
from fontTools import subset
from fontTools.ttLib import TTFont

SRC = sys.argv[1]
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TRIP, JUDGE = os.path.join(ROOT, 'trip'), os.path.join(ROOT, 'judge')
ROUTES = ['dwitsan', 'goeul', 'jiri', 'geumgang', 'pogu', 'baekdu']

# 1) 유람 화면과 그림 (버드내 그림과 이름이 겹치지 않는지 확인)
os.makedirs(os.path.join(TRIP, 'img'), exist_ok=True)
for fn in os.listdir(os.path.join(SRC, 'trip', 'img')):
    dst = os.path.join(TRIP, 'img', fn)
    shutil.copy2(os.path.join(SRC, 'trip', 'img', fn), dst)
for fn in ['encounters.js', 'relationships.js']:
    shutil.copy2(os.path.join(SRC, 'trip', fn), os.path.join(TRIP, fn))

# 2) 부산단디체: 여섯 길과 공용 스크립트에 쓰인 글자만 모아 woff2 두 개로
texts = []
for r in ROUTES: texts.append(open(os.path.join(SRC, 'trip', r + '.html'), encoding='utf-8').read())
for fn in ['encounters.js', 'relationships.js']: texts.append(open(os.path.join(SRC, 'trip', fn), encoding='utf-8').read())
chars = set(''.join(texts)) | set(string.printable) | set('·…“”‘’—−→←↑↓✦✕＋％')
os.makedirs(os.path.join(TRIP, 'fonts'), exist_ok=True)
for src, out in [('BusanDandi-M.ttf', 'busan-m.woff2'), ('BusanDandi-B.ttf', 'busan-b.woff2')]:
    f = TTFont('/home/claude/fonts/' + src); o = subset.Options(); o.flavor = 'woff2'; o.layout_features = ['*']
    sb = subset.Subsetter(o); sb.populate(text=''.join(chars)); sb.subset(f); f.flavor = 'woff2'; f.save(os.path.join(TRIP, 'fonts', out))
FONTCSS = ("<style>@font-face{font-family:'Busan Dandi';src:url(fonts/busan-m.woff2) format('woff2');font-weight:100 500;font-display:block}"
           "@font-face{font-family:'Busan Dandi';src:url(fonts/busan-b.woff2) format('woff2');font-weight:600 900;font-display:block}</style>\n")
for r in ROUTES:
    s = open(os.path.join(SRC, 'trip', r + '.html'), encoding='utf-8').read()
    i = s.index('<style')
    s = s[:i] + FONTCSS + s[i:]
    open(os.path.join(TRIP, r + '.html'), 'w', encoding='utf-8').write(s)

# 3) 대사 판정: 깃허브 한 파일 100MB 제한 때문에 모델을 두 조각으로 나누고, 불러올 때 이어 붙인다
if os.path.exists(JUDGE): shutil.rmtree(JUDGE)
skip = {'node_modules', 'test.js', 'package.json', 'build-vectors.mjs', 'cases.json'}
def ign(d, names): return [n for n in names if n in skip or n.endswith('MODEL-CARD.md')]
shutil.copytree(os.path.join(SRC, 'judge'), JUDGE, ignore=ign)
onnx = os.path.join(JUDGE, 'models', 'Xenova', 'multilingual-e5-small', 'onnx', 'model_quantized.onnx')
b = open(onnx, 'rb').read(); half = (len(b) + 1) // 2
open(onnx + '.part1', 'wb').write(b[:half]); open(onnx + '.part2', 'wb').write(b[half:]); os.remove(onnx)
js = open(os.path.join(JUDGE, 'assi-judge.js'), encoding='utf-8').read()
def rep(a, c):
    global js; assert js.count(a) == 1, a; js = js.replace(a, c)
# 조각난 모델을 하나로 이어서 돌려주는 fetch
rep("(() => {\n 'use strict';", """(() => {
 'use strict';
 const nativeFetch=window.fetch.bind(window);
 window.fetch=async function(input,init){
  const url=String(input&&input.url||input);
  if(/model_quantized\\.onnx(\\?|$)/.test(url)){
   const parts=await Promise.all([1,2].map(i=>nativeFetch(url.replace('model_quantized.onnx','model_quantized.onnx.part'+i),init)));
   if(parts.every(r=>r.ok)){const blob=new Blob(await Promise.all(parts.map(r=>r.arrayBuffer())));
    return new Response(blob,{status:200,headers:{'Content-Type':'application/octet-stream','Content-Length':String(blob.size)}});}
  }
  return nativeFetch(input,init);
 };""")
# 폰은 기본으로 낱말 판정 (약 150MB), 설정에서 켜면 AI. 본편 설정과 같은 저장 값을 쓴다
rep("  if(location.protocol==='file:')throw new Error('파일로 연 화면은 낱말 판정으로 실행돼요.');",
    "  if(location.protocol==='file:')throw new Error('파일로 연 화면은 낱말 판정으로 실행돼요.');\n"
    "  let pref=null;try{pref=localStorage.getItem('yh_ai_judge');}catch{}\n"
    "  if(pref==='0'||(pref==null&&matchMedia('(pointer:coarse)').matches))throw new Error('설정에 따라 낱말 판정으로 실행해요.');")
rep("env.useBrowserCache=false;", "env.useBrowserCache=true;")
open(os.path.join(JUDGE, 'assi-judge.js'), 'w', encoding='utf-8').write(js)
print('done', len(chars), 'chars')
