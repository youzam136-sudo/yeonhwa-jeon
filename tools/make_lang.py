# 번역표(TSV)의 "영어" 칸을 모아 lang/en.js 를 만든다. 변수문장의 {0},{1}은 화면에서 바뀐 글자와 맞추지 못하므로 지금은 건너뛴다.
# 사용: python3 tools/make_lang.py
import csv, json, os, glob
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = {}
for f in sorted(glob.glob(os.path.join(ROOT, 'docs', '번역표_*.tsv'))):
    for r in csv.DictReader(open(f, encoding='utf-8'), delimiter='\t'):
        ko, en = (r.get('한국어') or '').strip(), (r.get('영어') or '').strip()
        if ko and en and r.get('종류') != '변수문장': d[ko] = en
body = ',\n'.join(f'  {json.dumps(k, ensure_ascii=False)}: {json.dumps(v, ensure_ascii=False)}' for k, v in d.items())
open(os.path.join(ROOT, 'lang', 'en.js'), 'w', encoding='utf-8').write(
    "// 영어 번역표 — tools/make_lang.py 가 docs/번역표_*.tsv 에서 만든다. 직접 고치지 말 것.\nwindow.I18N = window.I18N || {};\nwindow.I18N.en = {\n" + body + "\n};\n")
print(len(d), '문장')
