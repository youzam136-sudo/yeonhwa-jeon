# 버드내 30일 여행(독립판)을 본편용으로 바꿔 trip/budnae.html 로 만든다
# 사용: python3 build_budnae.py <독립판 html> <출력 html>
import sys, re, io, base64, string
from fontTools import subset
from fontTools.ttLib import TTFont
src, out = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    c = s.count(a)
    assert c == n, (a[:70], c)
    s = s.replace(a, b)

# 1) 저장 키: 본편에서 열면 딸(uid)·여행(trip)마다 따로, 독립판은 예전 키 그대로
rep("const storage='assi38Meadow1'",
    "const Q38=new URLSearchParams(location.search),IN_GAME=!!Q38.get('trip')\nconst storage=IN_GAME?'assi38_'+Q38.get('uid')+'_'+Q38.get('trip'):'assi38Meadow1'")
rep("localStorage.removeItem('assi38Meadow1')", "localStorage.removeItem(storage)")
# 2) 여행 번호는 본편이 정한 것을 쓴다
rep("state.trip60??=Date.now().toString(36);", "state.trip60=IN_GAME?Q38.get('trip'):(state.trip60??Date.now().toString(36));")
# 3) 시작할 때 본편의 돈·장비를 가져온다 (이어하기면 돈만: 이전 귀환 때 이미 정산됐으므로)
rep("const resume=restoreTravel();",
    "const resume=restoreTravel();if(IN_GAME){const g=+Q38.get('gold');if(Number.isFinite(g)&&g>=0)gold=g;if(!localStorage.getItem(storage)){state.sword=state.sword||Q38.get('sword')==='1';state.shield=state.shield||Q38.get('shield')==='1';if(Q38.get('sickle')==='1')state.sickle61=true;herbs=0}}")
# 4) 귀환 기록 파일 이름에 여행 번호를 붙여 구분
rep("a.download='Yeonhwa_Return.json'", "a.download='Yeonhwa_Return_'+(state.trip60||'trip')+'_'+Math.min(day60(),30)+'day.json'")

# 5) 글꼴: 본편과 같은 부산단디체
code_only = re.sub(r'data:[a-z]+/[a-z0-9.+-]+;base64,[A-Za-z0-9+/=]{200,}', '', s)
fams = [('"Malgun Gothic"', '"Busan Dandi"'), ("'Malgun Gothic'", '"Busan Dandi"'), ('"Noto Sans CJK KR"', '"Busan Dandi"'), ("'Noto Sans CJK KR'", '"Busan Dandi"'),
        ('"Noto Serif CJK KR"', '"Busan Dandi"'), ("'Noto Serif CJK KR'", '"Busan Dandi"'), ('"Batang"', '"Busan Dandi"')]
for a, b in fams: s = s.replace(a, b)
s = re.sub(r'(?<![\w"\'-])Batang(?![\w"\'-])', '"Busan Dandi"', s)
chars = set(code_only) | set(string.printable) | set('·…“”‘’—−→←↑↓✦✕＋％')
F = '/home/claude/fonts/'
def font_uri(path):
    f = TTFont(path); o = subset.Options(); o.flavor = 'woff2'; o.layout_features = ['*']
    sb = subset.Subsetter(o); sb.populate(text=''.join(chars)); sb.subset(f)
    b = io.BytesIO(); f.flavor = 'woff2'; f.save(b); return 'data:font/woff2;base64,' + base64.b64encode(b.getvalue()).decode()
fontcss = ''.join(f"@font-face{{font-family:'Busan Dandi';src:url({font_uri(F + fn)}) format('woff2');font-weight:{w};font-display:block}}"
                  for fn, w in [('BusanDandi-M.ttf', '100 500'), ('BusanDandi-B.ttf', '600 900')])
rep('<style>', '<style>' + fontcss)
# 글꼴을 다 받은 뒤 시작 (캔버스 글자도 부산단디체로 그려지게)
rep("init().catch(e=>{", "Promise.all([document.fonts.load('16px \"Busan Dandi\"'),document.fonts.load('700 16px \"Busan Dandi\"')]).catch(()=>{}).then(()=>init()).catch(e=>{")

# 6) 배경 음악: 주제가 '연꽃처럼' (본편 소리 설정을 따름)
rep("function unlock(){if(!sound)return;try{ac??=new AudioContext();if(ac.state==='suspended')ac.resume()}catch{}}",
    "function unlock(){if(!sound)return;try{ac??=new AudioContext();if(ac.state==='suspended')ac.resume()}catch{}window.bgmOn&&bgmOn()}")
rep("$('sfx').onclick=()=>{sound=!sound;labels();if(sound){unlock();glint()}save()}",
    "$('sfx').onclick=()=>{sound=!sound;labels();if(sound){unlock();glint()}else{window.bgmOff&&bgmOff()}save()}")
tail = '''
<audio id="bgm71" loop preload="auto" src="../audio/bgm_title.mp3"></audio>
<script>
(function(){const a=document.getElementById('bgm71');let lv=1,mute=false;try{mute=localStorage.getItem('yh_mute')==='1';lv=+localStorage.getItem('yh_vol')||1}catch(e){}
  const VOL=.45*({1:.35,2:.65,3:1}[lv]||.35);a.volume=0;let fade=null;
  function to(v,ms,then){clearInterval(fade);const s=a.volume,t0=performance.now();fade=setInterval(()=>{const k=Math.min(1,(performance.now()-t0)/ms);a.volume=s+(v-s)*k;if(k>=1){clearInterval(fade);then&&then()}},40)}
  window.bgmOn=function(){if(mute||!a.paused)return;a.play().then(()=>to(VOL,1500)).catch(()=>{})};
  window.bgmOff=function(){to(0,500,()=>a.pause())};
  document.addEventListener('visibilitychange',()=>{if(document.hidden)a.pause();else if(!mute&&(typeof sound==='undefined'||sound))a.play().catch(()=>{})});
})();
</script>'''
i = s.rindex('</html>'); s = s[:i] + tail + s[i:]
# 6-2) 부산단디체가 조금 넓어서 글자가 상자를 넘치지 않게: 글자 길이에 맞춰 상자 넓히기
rep("function panelBox(x,y,w,h){", "function wBox(cx,y,minW,h,text,size,extra=0){g.font='bold '+size+'px \"Busan Dandi\"';const w=Math.max(minW,Math.ceil(g.measureText(text).width)+24+extra);panelBox(cx-w/2,y,w,h);return cx-w/2}\nfunction panelBox(x,y,w,h){")
rep("panelBox(270,yy,260,21);txt(toast,400,yy+14,10)", "wBox(400,yy,260,21,toast,10);txt(toast,400,yy+14,10)")
rep("panelBox(265,yy,270,23);sprite(4,282,yy+21,23);txt(hint,407,yy+16,11,'#fff3ba')", "{const bx=wBox(400,yy,270,23,hint,11,30);sprite(4,bx+17,yy+21,23)};txt(hint,407,yy+16,11,'#fff3ba')")
rep("if(escort){panelBox(265,59,270,24);txt(escort.phase==='join'?'콩쥐가 합류하는 중':'콩쥐와 함께 버들 농가로',400,76,12)}", "if(escort){const s71=escort.phase==='join'?'콩쥐가 합류하는 중':'콩쥐와 함께 버들 농가로';wBox(400,59,270,24,s71,12);txt(s71,400,76,12)}")
rep("if(fairyTrip){panelBox(265,59,270,24);txt(fairyTrip.mode==='join'?'선녀와 나무꾼이 합류하는 중':'선녀와 나무꾼과 함께 걷는 중',400,76,12)}", "if(fairyTrip){const s72=fairyTrip.mode==='join'?'선녀와 나무꾼이 합류하는 중':'선녀와 나무꾼과 함께 걷는 중';wBox(400,59,270,24,s72,12);txt(s72,400,76,12)}")
s = re.sub(r"panelBox\(195,398,410,30\)(\s*)txt\(line,400,418,13,'#fff9df'\)", r"wBox(400,398,410,30,line,13)\1txt(line,400,418,13,'#fff9df')", s)
# 6-3) 새 인트로(버드내의 사계절): 기존 로딩 글자 대신, 지도·HUD 준비가 끝나면 0.4초 페이드
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
intro_style = open(_T + '/intro_style.html', encoding='utf-8').read()
intro_body = open(_T + '/intro_body.html', encoding='utf-8').read()
i_ = s.index('</style>') + 8; s = s[:i_] + '\n' + intro_style + '\n<style>#loading{display:none!important}section#assi-intro{width:auto!important;min-height:0!important;margin:0!important;padding:0!important;border:0!important;border-radius:0!important;box-shadow:none!important;font:inherit!important;line-height:normal!important;background:#171822!important;color:#fff1d5!important;display:grid!important;place-items:center!important;flex-direction:initial!important;position:fixed!important}section#assi-intro[hidden]{display:none!important}</style>\n' + s[i_:]
i_ = s.index('<main'); s = s[:i_] + intro_body + '\n' + s[i_:]
rep("$('loading').style.display='none'", "$('loading').style.display='none';window.AssiDiaryIntro&&AssiDiaryIntro.ready()")
rep("$('loading').textContent='불러오지 못했어요. '+e", "$('loading').textContent='불러오지 못했어요. '+e;window.AssiDiaryIntro&&AssiDiaryIntro.fail()")
# 7) 큰 그림 묶음(DATA)을 파일로 떼어 내기: 여행 화면이 필요할 때만 받아 오게
import hashlib, os
odir = os.path.join(os.path.dirname(out), 'img'); os.makedirs(odir, exist_ok=True)
i0 = s.index('const DATA=['); j0 = s.index(']', s.index('"', i0 + 12) )
# DATA 배열 끝 찾기: 문자열 안에는 ] 가 없으므로 첫 ] 가 끝
seg = s[i0:j0 + 1]; n = 0
def cut(m):
    global n
    head, b64 = m.group(1), m.group(2); ext = head.split('/')[1]
    data = base64.b64decode(b64); fn = hashlib.md5(data).hexdigest()[:12] + '.' + ext
    open(os.path.join(odir, fn), 'wb').write(data); n += 1
    return '"img/' + fn + '"'
seg2 = re.sub(r'"data:(image/[a-z0-9.+-]+);base64,([A-Za-z0-9+/=]+)"', cut, seg)
s = s[:i0] + seg2 + s[j0 + 1:]
print('DATA 그림', n, '개를 파일로')
open(out, 'w', encoding='utf-8').write(s)
print(out, len(s) // 2**20, 'MB')
