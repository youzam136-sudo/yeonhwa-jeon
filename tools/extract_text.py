# 게임 속 한글 문장을 모두 뽑아 번역표(TSV)로 만든다.
# 사용: python3 tools/extract_text.py  →  docs/번역표_본편.tsv, docs/번역표_유람.tsv
# 열: 번호 / 파일 / 종류 / 한국어 / 영어(비워 둠)
# 종류: 화면글자(HTML), 문자열(JS "..."), 변수문장(JS `...${}...` → {0},{1}로 바꿈)
import re, os, sys, csv, glob

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HAN = re.compile(r'[가-힣]')

def strip_data(s):
    return re.sub(r'data:[^"\')\s]{200,}', 'DATA', s)

def js_strings(code):
    out = []
    i, n = 0, len(code)
    while i < n:
        c = code[i]
        if c == '/' and i + 1 < n and code[i + 1] == '/':
            j = code.find('\n', i); i = n if j < 0 else j; continue
        if c == '/' and i + 1 < n and code[i + 1] == '*':
            j = code.find('*/', i + 2); i = n if j < 0 else j + 2; continue
        if c in '"\'':
            j = i + 1; buf = []
            while j < n and code[j] != c:
                if code[j] == '\\' and j + 1 < n: buf.append(code[j:j + 2]); j += 2; continue
                if code[j] == '\n': break
                buf.append(code[j]); j += 1
            out.append(('문자열', ''.join(buf))); i = j + 1; continue
        if c == '`':
            j = i + 1; buf = []; k = 0; depth = 0
            while j < n:
                if code[j] == '\\': buf.append(code[j:j + 2]); j += 2; continue
                if code[j] == '`' and depth == 0: break
                if code.startswith('${', j) and depth == 0:
                    depth = 1; buf.append('{%d}' % k); k += 1; j += 2; continue
                if depth:
                    if code[j] == '{': depth += 1
                    elif code[j] == '}': depth -= 1
                    j += 1; continue
                buf.append(code[j]); j += 1
            out.append(('변수문장' if k else '문자열', ''.join(buf))); i = j + 1; continue
        i += 1
    return out

def html_texts(html):
    html = re.sub(r'<script[\s\S]*?</script>|<style[\s\S]*?</style>', ' ', html)
    return [('화면글자', t.strip()) for t in re.split(r'<[^>]+>', html) if HAN.search(t)]

def pieces(s):
    # 문자열 안의 HTML 태그로 문장을 나눈다 (<b>, <br> 등)
    for p in re.split(r'<[^>]+>', s):
        p = re.sub(r'\s+', ' ', p).strip()
        if HAN.search(p): yield p

def extract(path):
    s = strip_data(open(path, encoding='utf-8').read())
    rows = []
    scripts = re.findall(r'<script[^>]*>([\s\S]*?)</script>', s) if path.endswith('.html') else [s]
    if path.endswith('.html'): rows += html_texts(s)
    for code in scripts:
        for kind, t in js_strings(code):
            for p in pieces(t): rows.append((kind, p))
    return rows

def write(name, files):
    seen, out = set(), []
    for f in files:
        for kind, t in extract(f):
            if t in seen: continue
            seen.add(t); out.append((os.path.basename(f), kind, t))
    os.makedirs(os.path.join(ROOT, 'docs'), exist_ok=True)
    p = os.path.join(ROOT, 'docs', name)
    with open(p, 'w', encoding='utf-8', newline='') as fp:
        w = csv.writer(fp, delimiter='\t')
        w.writerow(['번호', '파일', '종류', '한국어', '영어'])
        for i, (f, k, t) in enumerate(out, 1): w.writerow([i, f, k, t, ''])
    print(name, len(out), '줄', sum(len(t) for _, _, t in out), '자')

write('번역표_본편.tsv', ['/home/claude/proto2/template.html'])
write('번역표_유람.tsv', sorted(glob.glob(os.path.join(ROOT, 'trip', '*.html')) + glob.glob(os.path.join(ROOT, 'trip', '*.js'))))
