"""Put recordings made by a person into the game: python tools/voice_import.py folder-or-zip

Files are matched by the number their name starts with (001-di-ut-sen.mp3), as listed in loi-thoai.xlsx. Needs ffmpeg.
"""
import json, re, sys, tempfile, zipfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import voice as v
HERE = Path(__file__).parent

def main():
    src = Path(sys.argv[1]); ids = json.loads((HERE / 'voice_ids.json').read_text()); mine = HERE / 'voice_mine.json'; have = set(json.loads(mine.read_text())) if mine.exists() else set()
    radio = {v.fnv(n + '|' + t) for n, t, _ in v.lines() if n.startswith('bộ đàm')}; v.OUT.mkdir(parents=True, exist_ok=True); ok, bad = 0, []
    with tempfile.TemporaryDirectory() as tmp:
        if src.suffix.lower() == '.zip':
            with zipfile.ZipFile(src) as z:  # flat copies under our own names, so nothing in the archive decides where a file lands
                for i, q in enumerate(z.infolist()):
                    n = Path(q.filename).name
                    if re.match(r'\d{3}.*\.(mp3|wav|m4a|ogg|aac|flac)$', n, re.I) and q.file_size < 30e6: (Path(tmp) / f'{n[:3]}_{i}{Path(n).suffix.lower()}').write_bytes(z.read(q))
            src = Path(tmp)
        for f in sorted(src.rglob('*')):
            m = re.match(r'(\d{3})', f.name)
            if not f.is_file() or f.suffix.lower() not in ('.mp3', '.wav', '.m4a', '.ogg', '.aac', '.flac'): continue
            h = m and ids.get(m[1])
            if not h: bad.append(f.name); continue
            try: v.encode(f, v.OUT / f'{h}.mp3', 1, 1, h in radio); have.add(h); ok += 1
            except Exception: bad.append(f.name)
    mine.write_text(json.dumps(sorted(have))); v.pack()
    print(ok, 'recordings in,', len(set(ids.values()) - have), 'lines still use the machine voice'); print('not matched:', ', '.join(bad) or 'none')

if __name__ == '__main__': main()
