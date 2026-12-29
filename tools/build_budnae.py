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
open(out, 'w', encoding='utf-8').write(s)
print(out, len(s) // 2**20, 'MB')
