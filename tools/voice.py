"""Make the spoken lines of the story once, as small mp3 files. The game only plays the files; it never calls a voice service.

    python tools/voice.py --dry      count lines and characters, make nothing
    python tools/voice.py            make what is missing with VieNeu-TTS on this machine (Apache 2.0, no key; pip install vieneu; needs ffmpeg)
    SAYDI_KEY=sv_live_... python tools/voice.py --saydi     the same with the SaydiVoice API (plans with API access only)

Add --all to make everything again. The key is read from the environment and never written anywhere.
SaydiVoice API: https://voice.saydi.ai/docs/ (60 requests a minute). VieNeu-TTS: https://github.com/pnnbao97/VieNeu-TTS
"""
import collections, json, os, re, subprocess, sys, tempfile, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / 'web'
OUT = ROOT.parent / 'voices'  # one mp3 per line; pack() joins them into web/a/vo.mp3
S = r"'((?:\\.|[^'\\])*)'"
# speaker (as shown in the game, lower case; the longest match wins) -> VieNeu voice (all southern), pitch, tempo, SaydiVoice voice
V = {
    'dì út sen': ('Thục Đoan', .97, 1, 'vi-khanh-tu-storyteller-and-characters'), 'chị diễm': ('Mỹ Duyên', 1.03, 1.06, 'vi-sg-tuong-vy'), 'bà tám': ('Kim Thanh', .88, .95, 'vi-kim-storytelling-calm-real-voice'),
    'người dẫn chuyện': ('Đức Trí', .95, .94, 'vi-giong-ke-chuyen-thoi-su'), 'ông nội': ('Thái Sơn', .87, .88, 'vi-lam-ngo-natural-friendly-voice'),
    'ông tư canh đèn': ('Thái Sơn', .9, .86, 'vi-lam-ngo-natural-friendly-voice'), 'cô áo trắng': ('Thùy Dung', 1.0, .88, 'vi-sg-lan-trinh'),
    'cô thu': ('Thùy Dung', .98, 1, 'vi-sg-lan-trinh'), 'chị hường': ('Kim Thanh', 1.02, 1.06, 'vi-sg-tuong-vy'), 'chị lành': ('Mỹ Duyên', 1.1, 1.05, 'vi-sg-lan-trinh'), 'bác sĩ': ('Thùy Dung', 1.05, 1.04, 'vi-sg-thao-trinh-2'), 'khách': ('Thục Đoan', 1.07, 1.05, 'vi-sg-lan-trinh'),
    'bé na': ('Mỹ Duyên', 1.27, .98, 'vi-bao-ngoc-gentle-calm-genuine'), 'bé tí': ('Kim Thanh', 1.29, 1, 'vi-bao-ngoc-gentle-calm-genuine'), 'bé ngân': ('Thục Đoan', 1.3, 1, 'vi-bao-ngoc-gentle-calm-genuine'), 'cu bi': ('Thùy Dung', 1.24, 1.05, 'vi-bao-ngoc-gentle-calm-genuine'),
    'bạn': ('Minh Triết', 1.03, 1.04, 'vi-quyen-ru'), 'bạn nữ': ('Thục Đoan', 1.09, 1.06, 'vi-sg-lan-trinh'), 'khoa': ('Đức Trí', 1.05, 1.06, 'vi-truc-lam'), 'ba thế': ('Thái Sơn', .88, .96, 'vi-thien-tam-oc-truyen'), 'đàn em ba thế': ('Minh Triết', 1.09, 1.1, 'vi-sg-chi-at'),
    'chú bảy': ('Thái Sơn', 1.02, 1, 'vi-lam-ngo-natural-friendly-voice'), 'chú tư': ('Đức Trí', .9, .95, 'vi-lam-ngo-natural-friendly-voice'), 'ông sáu': ('Thái Sơn', .94, .88, 'vi-lam-ngo-natural-friendly-voice'), 'chú chín': ('Minh Triết', .89, .98, 'vi-lam-ngo-natural-friendly-voice'), 'chú hai': ('Thái Sơn', .97, 1.05, 'vi-lam-ngo-natural-friendly-voice'),
    'dũng': ('Minh Triết', .96, 1, 'vi-uc-huy'), 'bộ đàm': ('Minh Triết', .98, 1.08, 'vi-uc-huy'), 'tèo': ('Đức Trí', 1.17, 1.06, 'vi-sg-chi-at'), 'anh tư': ('Thái Sơn', 1.08, 1.04, 'vi-sg-chi-at'), 'anh năm': ('Đức Trí', .96, 1.03, 'vi-sg-chi-at'), 'thầy tâm': ('Thái Sơn', 1.04, .98, 'vi-uc-huy'), 'bà hai': ('Kim Thanh', .9, 1, 'vi-kim-storytelling-calm-real-voice'), 'dì bảy': ('Thục Đoan', .95, 1.05, 'vi-khanh-tu-storyteller-and-characters'), 'chị công nhân': ('Mỹ Duyên', 1.06, 1.08, 'vi-sg-tuong-vy'), 'chị nội trợ': ('Thùy Dung', 1.02, 1.05, 'vi-sg-tuong-vy'), 'anh nấu quán': ('Thái Sơn', 1.06, 1.08, 'vi-sg-chi-at'), 'người trên ghe lạ': ('Minh Triết', .9, 1, 'vi-sg-chi-at'), 'tài xế': ('Đức Trí', 1, 1.05, 'vi-sg-chi-at'),
}
MEN, WOMEN = V['anh tư'], V['cô thu']

def fnv(s):
    h = 2166136261
    for b in s.encode('utf-8'):
        h = (h ^ b) * 16777619 & 0xffffffff
    return f'{h:08x}'

def un(s): return re.sub(r'\\(.)', r'\1', s)

def block(t, i):  # the balanced (...) that starts at i
    d, q = 0, None
    j = i
    while j < len(t):
        c = t[j]
        if q:
            if c == '\\': j += 1
            elif c == q: q = None
        elif c in "'`\"": q = c
        elif c in '([{': d += 1
        elif c in ')]}':
            d -= 1
            if not d: return t[i:j + 1]
        j += 1
    return t[i:]

def narr():  # the storyteller and grandfather's writing: (speaker, text, where, how to say it)
    st, en = (ROOT / 'js' / 'story.js').read_text(), (ROOT / 'js' / 'endings.js').read_text(); T, G = 'người dẫn chuyện', 'ông nội'; out = []
    i = st.index('const SH = '); out += [(T, un(t), 'Mở đầu game', 'chậm, trầm, như mở đầu phim') for t in re.findall(r"\], " + S + r"\]", st[i:st.index('D1 =', i)])]
    out += [(T, f'{un(a)}. {un(b)}. {un(c)}', 'Thẻ mở chương', 'rõ, trang trọng, nghỉ giữa tên chương và câu sau') for a, b, c in re.findall(r'\[\d+, ' + S + ', ' + S + ', ' + S + r'\]', re.search(r'CHAP = .*', st)[0])]
    P = {'Hồ sơ dự án': 'đều, lạnh, như đọc giấy tờ', 'Nét ký này': 'chậm lại, nặng', 'Nửa đầu cuốn sổ': 'chậm, phát hiện ra sự thật'}
    for who, t in re.findall(r"\['(Ông nội|Người dẫn chuyện)', " + S + r'\]', st):
        w = 'Lá thư cuối truyện' if who == 'Ông nội' and not t.startswith('Nhà chú Bảy') else 'Hồ sơ dự án ở công an' if t.startswith(('Hồ sơ', 'Nét ký')) else 'Trang sổ gạo mùa lụt 2000'
        out.append((who.lower(), un(t), w, next((v for k, v in P.items() if t.startswith(k)), 'cười nhẹ, trêu dì Út' if t.startswith('Tái bút') else 'thong thả, vừa ghi vừa nhẩm' if t.startswith('Nhà chú') else 'hiền, chậm, thương con cháu')))
    parts = en.split('export const ENDINGS'); quiz = re.findall(r'\$\{q\(' + S, en)
    out += [(T, un(t), 'Đoạn kết (tuỳ lựa chọn của người chơi)', 'chậm, trầm, để người nghe tự ngẫm') for t in re.findall(S, parts[0]) if len(t) > 25]
    for n, b in re.findall(r"n: " + S + r"(.*)", parts[1]):
        out += [(T, un(t), f'Đoạn kết: {n}', 'câu hỏi cho người chơi, chậm, bỏ lửng' if t in quiz else 'chậm, trầm, để người nghe tự ngẫm') for t in re.findall(S, b) if len(t) > 25]
    seen = set(); return [r for r in out if not (r[:2] in seen or seen.add(r[:2]))]

def pairs_js(name):
    return [(un(a), un(b)) for a, b in re.findall(S + r'[:,] ' + S, (ROOT / 'js' / name).read_text())]

def her():  # original line -> what is said when the player is a woman
    return dict(pairs_js('her.js'))

def replies():  # what the player answers in talks and choices, in the order of the story: (text, what was said before)
    out, seen = [], set()
    def add(t, q):
        t, q = un(t).strip(), un(q or '')
        if '${' not in t and re.search(r'\w{2}', t) and t not in seen and t != 'Tiếp': seen.add(t); out.append((t, q))
    two = r'\[' + S + r', ' + S + r'\]'
    for n in ('story.js', 'trades.js', 'ghost.js'):
        t = (ROOT / 'js' / n).read_text(); found = []
        def put(i, b, q, pat, asked=None):
            for m in re.finditer(pat, b): g = m.groups(); found.append((i + m.start(), g[1] if asked is None else g[0], g[0] if asked is None else asked))
        for m in re.finditer(r"\b(talk|talk2|choose|choice2|ask|line)\((?=['\w])", t):
            i = m.end() - 1; b = block(t, i); k = m[1]; q = re.match(r"\([\w.]+, ?" + S + r"|\('\w+', " + S, b); q = next((x for x in q.groups() if x), '') if q else ''
            if k == 'talk' and not re.match(r"\('\w+', '\w+'", b): put(i, b, q, two)
            elif k == 'talk2': put(i, b, q, two)
            elif k == 'choose': put(i, b, q, r'\[' + S + r", '\w+'\]", q)
            elif k == 'choice2': pass
            elif k == 'ask': put(i, b, q, r'\[' + S + r"(?:, '(?:\\.|[^'\\])*')?\]", q)
            elif k == 'line' and "'bic'" not in b: put(i, b, q, r'\[' + S + r', (?:\(\) =>|say\]|f\])', q)
        for m in re.finditer(r"\w+: \['[^']+', " + S + r", (?=\[\[)", t): put(m.end(), block(t, m.end()), '', r'\[' + S + r', ' + S + r'\]', un(m[1]))
        m = t.find('const HI = ')
        if m >= 0: put(m + 11, block(t, m + 11), '', two)
        for _, a, q in sorted(found): add(a, q)
    return out

HOW = [r'(\?!|!$)~Bật ra, nhanh', r'^…~Ngập ngừng, nhỏ', r'…~Ngập ngừng', r'xin lỗi~Thật lòng, chậm', r'[Cc]ảm ơn~Cảm động', r'\?$~Hỏi, tò mò']
def how(t): return next((h.split('~')[1] for h in HOW if re.search(h.split('~')[0], t)), 'Tự nhiên, lễ phép')

def ghost():  # every line of the ghost story, in the order it is heard: (speaker, text, scene, how)
    t = (ROOT / 'js/ghost.js').read_text(); tr = (ROOT / 'js/trades.js').read_text(); W = {'den': 'ông tư canh đèn', 'lua': 'cô áo trắng', 'bay': 'chú bảy đò', 'TELL': 'người dẫn chuyện', 'SHE': 'cô áo trắng', 'Bạn': 'bạn', 'Khoa': 'khoa', 'Con vịt': 'con vịt'}; F = []
    for m in re.finditer(r"yield (talk|choose)\('(\w+)', ", t):
        i = m.start() + 6 + len(m[1]); b = block(t, i)
        if m[1] == 'choose': F.append((i, W[m[2]], re.match(r"\('\w+', " + S, b)[1]))
        else: F += [(i + q.start(), W[m[2]], q[1]) for q in re.finditer(r'\[' + S + r', ' + S + r'\]', b)]
    F += [(m.start(), W[m[1] or m[2]], m[3]) for m in re.finditer(r"\[(?:(TELL|SHE)|'(Bạn|Khoa|Con vịt)'), " + S + r'\]', t)]
    i = t.index("yield page('note'"); F += [(i + m.start(), W['TELL'], m[1]) for m in re.finditer(r'<p>(.*?)</p>', t[i:])]
    m = tr.index("yield talk('lua', "); F.append((10 ** 7, W['lua'], re.search(r'\[\[' + S, tr[m:])[1]))
    return [(n, un(x), i) for i, n, x in sorted(F)]

def lines(told=True):
    src = {n: (ROOT / 'js' / n).read_text() for n in ('story.js', 'trades.js')}
    cast = {}
    for t in src.values():
        for k, name, sex in re.findall(r"\b([a-z]\w*): \['([^']+)', '([mfk])', '#", t): cast[k] = (name.lower(), sex)
    out, seen = [], set()
    def add(name, text, sex=None):
        name, text = name.lower().strip(), un(text).strip()
        if '${' in text or len(re.sub(r'\W', '', text)) < 2 or (name, text) in seen: return
        seen.add((name, text)); out.append((name, text, sex))
    sexes = {n: s for n, s in cast.values()}; known = set(sexes) | {'bạn', 'khoa', 'anh dũng', 'khách', 'người gởi hàng', 'bộ đàm công an', 'đàn em ba thế', 'tài xế xe tải'}
    for t in src.values():
        spans = []
        for m in re.finditer(r"\b(talk|choose|ask)\('(\w+)', ", t):
            b = block(t, m.start() + len(m[1])); spans.append((m.start(), m.start() + len(m[1]) + len(b)))
            if m[2] not in cast or m[2] in ('den', 'lua'): continue  # those are in ghost()
            n, s = cast[m[2]]
            if m[1] == 'talk':
                for a, _ in re.findall(r'\[' + S + r', ' + S, b): add(n, a, s)
            else:
                q = re.match(r"\('\w+', " + S, b)
                if q: add(n, q[1], s)
        for m in re.finditer(r'\[' + S + r', ' + S + r'\]', t):
            if any(a <= m.start() < b for a, b in spans) or not re.match(r'[A-ZĐÁÀẢÔ]', m[1]) or len(m[1]) > 26 or m[1].endswith(('.', '?', '!')): continue
            if m[1].lower() in known and ' ' in m[2]: add(m[1], m[2], sexes.get(m[1].lower()))
    # lines whose speaker is worked out while the game runs
    st, tr = src['story.js'], src['trades.js']; who = lambda k: cast[k]
    pairs = lambda b: re.findall(r'\[' + S + r', ' + S, b)
    for m in re.finditer(r"\btalk\(name, ", tr):
        for a, _ in pairs(block(tr, m.start() + 4)): add(who('chin')[0], a, 'm')
    m = tr.index('function* rider'); r = tr[m:tr.index('// ----------', m)]
    for i, k in enumerate(('khach', 'bau')):
        j = r.index(f"if (L === {i}) yield talk(k, ") + len('if (L === 0) yield talk')
        for a, _ in pairs(block(r, j)): add(who(k)[0], a, 'f')
    hi = block(tr, tr.index('const HI = ') + 11)
    for k in re.findall(r'(\w+): \[\[', hi):
        for a, _ in pairs(block(hi, hi.index(k + ': [[') + len(k) + 2)): add(who(k)[0], a, who(k)[1])
    for a in ('Lại tới hả? Bữa nay cực hơn bữa trước đó nghen.', 'Có việc nữa đây. Mà bữa nay hổng đơn giản đâu.'):
        assert a in tr
        for k in ('chin', 'luoi', 'tam2', 'hai'): add(who(k)[0], a, 'm')
    for k, q, i in re.findall(r"(\w+): \['[^']+', " + S + r", (?=(\[\[))", st): 
        add(who(k)[0], q, who(k)[1]); b = block(st, st.index(q) + len(q) + 3)
        for _, a in pairs(b):
            if a: add(who(k)[0], a, who(k)[1])
    m = re.search(r"o\.line\(npc\.dung, " + S, st); add(who('dung')[0], m[1], 'm')
    m = re.search(r"talk2\('dan', '[^']+', \[\[" + S, tr); add('người trên ghe lạ', m[1], 'm')
    NM = ['chị công nhân', 'chị nội trợ', 'dì bảy đi chợ', 'bà hai khó tánh', 'anh nấu quán']; cust = block(tr, tr.index('const cust = ') + 13)
    slip = [un(a) for a in re.findall(S, re.search(r"o\.line\(ghost, (\[[^\]]+\])\[wi % 3\]", tr)[1])]
    for i, q in enumerate(re.findall(r"\[" + S + r", '[\d.]+đ'", cust)): add(NM[i], q + ' Em thối nhiêu?', 'm' if i == 4 else 'f'); add(NM[i], slip[i % 3], 'm' if i == 4 else 'f')
    for n, t in pairs_js('calls.js'): add(n, t, {'số lạ': 'f', 'dì ba bán bún': 'f'}.get(n.lower(), sexes.get(n.lower(), 'm')))  # what is said on the phone
    if not told: return out
    out += [(n, t, 'm') for n, t, *_ in narr()] + [(n, t, 'f' if n == 'cô áo trắng' else 'm') for n, t, _ in ghost()] + [('bạn', t, None) for t, _ in replies()]
    return list({(n, t): (n, t, s) for n, t, s in out}.values())

def everything():  # with the lines of the female player and the ones that change for her
    L = lines(); H = her(); out = L + [('bạn nữ', H.get(t, t), 'f') for n, t, _ in L if n == 'bạn'] + [(n, H[t], s) for n, t, s in L if n != 'bạn' and t in H]
    return list({(n, t): (n, t, s) for n, t, s in out}.values())

def voice(n, s):
    if n in V: return V[n]
    k = [k for k in V if n.startswith(k + ' ') or n == 'anh ' + k or n.startswith('anh ' + k + ' ')]
    if k: return V[max(k, key=len)]
    return V['cu bi'] if s == 'k' else WOMEN if s == 'f' else MEN

def spoken(t):  # stage directions in brackets are read by the eye only
    t = re.sub(r'\([^)]*\)', '', t).replace('…', ',' if not t.rstrip().endswith('…') else '...').strip()
    return t if re.search(r'\w', t) else ''

def pack():
    b, ix = bytearray(), {}
    for f in sorted(OUT.glob('*.mp3')): d = f.read_bytes(); ix[f.stem] = [len(b), len(d)]; b += d
    (ROOT / 'a' / 'vo.mp3').write_bytes(b); (ROOT / 'js' / 'voices.js').write_text('// written by tools/voice.py: where each spoken line sits in a/vo.mp3\nexport const LINES = ' + json.dumps(ix, separators=(',', ':')).replace('],', '],\n') + ';\n')

def encode(src, dst, pitch, tempo, radio=False):
    f = ['aresample=48000', f'asetrate=48000*{pitch}', 'aresample=48000', f'atempo={tempo / pitch:.4f}', 'silenceremove=start_periods=1:start_threshold=-48dB:start_silence=0.04', 'loudnorm=I=-17:TP=-1.5']
    if radio: f.insert(4, 'highpass=f=450,lowpass=f=2700,acrusher=bits=9:mix=0.35')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(src), '-af', ','.join(f), '-ac', '1', '-ar', '24000', '-b:a', '40k', str(dst)], check=True)

def saydi(text, v, out, tmp, key):
    body, head = Path(tmp) / 'q.json', Path(tmp) / 'h'
    body.write_text(json.dumps({'model': 'tts-1', 'voice': v, 'input': text, 'response_format': 'mp3'})); head.touch(0o600); head.write_text(f'Content-Type: application/json\nAuthorization: Bearer {key}\n')
    for _ in range(6):
        r = subprocess.run(['curl', '-sS', '-m', '90', '-X', 'POST', '-H', f'@{head}', '--data-binary', f'@{body}', '-o', str(out), '-w', '%{http_code}', 'https://voice.saydi.ai/api/v1/audio/speech'], capture_output=True, text=True).stdout
        if r == '200': time.sleep(1.05); return
        if r in ('400', '401', '402', '403'): sys.exit(f'{r}: {out.read_text(errors="replace")[:300]}')
        time.sleep(20)
    sys.exit(f'gave up: {r}')

def main():
    L = [q for q in everything() if spoken(q[1])]
    by = collections.Counter()
    for n, t, _ in L: by[n] += len(t)
    print(len(L), 'lines,', sum(by.values()), 'characters'); print(', '.join(f'{n} {c}' for n, c in by.most_common()))
    if '--dry' in sys.argv: return
    OUT.mkdir(parents=True, exist_ok=True); paid, key = '--saydi' in sys.argv, os.environ.get('SAYDI_KEY', '')
    if paid and not key.startswith('sv_live_'): sys.exit('SAYDI_KEY must be an API key (sv_live_...)')
    tts = None
    if not paid:
        from vieneu import Vieneu
        tts = Vieneu()
    q = Path(__file__).parent / 'voice_mine.json'; mine = json.loads(q.read_text()) if q.exists() else []  # recorded by a person: never replaced
    with tempfile.TemporaryDirectory() as tmp:
        for i, (n, t, s) in enumerate(L):
            f = OUT / (fnv(n + '|' + t) + '.mp3')
            if f.exists() and ('--all' not in sys.argv or f.stem in mine): continue
            v, pitch, tempo, sv = voice(n, s); raw = Path(tmp) / ('a.mp3' if paid else 'a.wav')
            if paid: saydi(spoken(t), sv, raw, tmp, key); pitch = tempo = 1
            else: tts.save(tts.infer(spoken(t), voice=v), str(raw))
            encode(raw, f, pitch, tempo, n.startswith('bộ đàm')); print(f'{i + 1}/{len(L)}', n, t[:50], flush=True)
    want = {fnv(n + '|' + t) for n, t, _ in L} | set(mine)
    for p in OUT.glob('*.mp3'):
        if p.stem not in want: p.unlink()
    pack()

if __name__ == '__main__': main()
