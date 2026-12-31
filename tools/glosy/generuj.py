"""Generuje głosy postaci (VoxCPM2 w wersji MLX, lokalnie na Macu z Apple Silicon) i wkleja je do index.html (blok GLOSY). Opis w CZYTAJ.md.
Użycie: python generuj.py <index.html>
Gotowe nagrania leżą w katalogu nagrania; powstają tylko te, których tam nie ma, a z opcją --od-nowa wszystkie.
Opcja --popraw="Początek kwestii|Początek innej" nagrywa wybrane jeszcze raz, w większej liczbie podejść."""
import re, sys, json, base64, subprocess, os, time, difflib
import numpy as np
from rezyseria import OBSADA, GRA, KRZYK

TU = os.path.dirname(os.path.abspath(__file__)); NAGR = TU + '/nagrania'; WZ = TU + '/wzorce'; PODEJSCIA = 3; MAX = 9; POPRAW = [x for a in sys.argv if a.startswith('--popraw=') for x in a[9:].split('|')]
if POPRAW: PODEJSCIA = MAX
MODEL = 'mlx-community/VoxCPM2-8bit'; RADIO = ('radio', 'nagranie', 'Daron Vesk ·')
PROBKA = 'Dzień dobry. Pustynia jest dziś spokojna, ale wieczorem ma przyjść burza. Lepiej zostańmy tutaj i poczekajmy do rana.'
# wymowa nazw własnych
WYMOWA = [('Sephar', 'Sefar'), ('Ortheii', 'Ortei'), ('Ortheia', 'Orteja'), ('Nayrath', 'Najrat'), ('Qadaris', 'Kadaris'), ('Cassian', 'Kasjan'), ('Azhar', 'Azar'), ('Velkarat', 'Welkarat'), ('Arven', 'Arwen'), ('Vesk', 'Wesk'), ('El-Oran', 'El Oran'), ('?!', '?'), ('„', ''), ('”', '')]

def klucz(kto, tekst):            # ten sam skrót liczy gra (voiceKey)
    h = 0x811c9dc5
    for b in (kto + '|' + tekst).encode('utf-16-le'): h = ((h ^ b) * 0x01000193) & 0xffffffff
    return f'{h:08x}'

def aktor(kto): return kto if kto in OBSADA else next((k for k in OBSADA if k and re.match(re.escape(k) + r'(,| ·)', kto)), None)

def kwestie(kod):
    stale = {'K': 'Książę Kael', 'I': 'Cassian Arven', 'S': 'Samir El-Oran', 'N': 'Nehra'}; out = {}
    for m in re.finditer(r"(say\(|\[)(K|I|S|N|'[^'\n]*'), '([^'\n]+)'", kod):
        kto = stale.get(m[2]) or m[2].strip("'")
        if m[1] == '[' and (aktor(kto) is None or kto == ''): continue
        if aktor(kto) is None: sys.exit(f'Brak głosu w OBSADA dla: {kto!r}')
        out[klucz(kto, m[3])] = (kto, m[3])
    for m in re.finditer(r"say1\('([^'\n]+)'", kod): out[klucz('Cassian Arven', m[1])] = ('Cassian Arven', m[1])      # krótkie kwestie bohatera
    return out

def gra(tekst): return next((v for k, v in GRA.items() if tekst.lstrip('„').startswith(k)), None)
def wymow(t):
    for a, b in WYMOWA: t = t.replace(a, b)
    return t

def miara(w, sr):
    """Wysokość głosu (Hz), jej rozpiętość (półtony) i dźwięczność 0-1. Mała dźwięczność to charczenie albo szept."""
    import librosa
    w = librosa.resample(w, orig_sr=sr, target_sr=16000); f, v, _ = librosa.pyin(w, fmin=60, fmax=700, sr=16000, frame_length=1024, hop_length=256, resolution=.2)
    e = librosa.feature.rms(y=w, frame_length=1024, hop_length=256)[0]; n = min(len(e), len(v)); d = float(v[:n][e[:n] > np.percentile(e, 40)].mean()); f = f[v & ~np.isnan(f)]
    if len(f) < 8: return 0., 0., d
    p = 12 * np.log2(f / np.median(f)); return float(np.median(f)), float(np.percentile(p, 90) - np.percentile(p, 10)), d

class Mowca:
    """Odcisk głosu (koder mówcy z Chatterboxa, MIT): podobieństwo 1 to ta sama osoba, różne postacie mają zwykle ok. 0.73."""
    def __init__(s): s.w = {k: v.astype('f4') for k, v in np.load(TU + '/mowca.npz').items()}
    def odcisk(s, w, sr):
        import librosa
        w = librosa.effects.trim(librosa.resample(w, orig_sr=sr, target_sr=16000), top_db=25)[0]; m = (librosa.filters.mel(sr=16000, n_fft=400, n_mels=40, fmin=0, fmax=8000) @ np.abs(librosa.stft(w, n_fft=400, hop_length=160, win_length=400)) ** 2).T.astype('f4')
        if len(m) < 160: m = np.tile(m, (160 // len(m) + 1, 1))
        x = np.stack([m[i:i + 160] for i in range(0, len(m) - 159, 40)]); sg = lambda v: 1 / (1 + np.exp(-np.clip(v, -60, 60)))
        for l in range(3):      # trzy warstwy LSTM
            a, b, c = s.w[f'lstm.weight_ih_l{l}'], s.w[f'lstm.weight_hh_l{l}'], s.w[f'lstm.bias_ih_l{l}'] + s.w[f'lstm.bias_hh_l{l}']; h = np.zeros((len(x), 256), 'f4'); k = h.copy(); o = []
            for t in range(160): i, f, g, u = np.split(x[:, t] @ a.T + h @ b.T + c, 4, 1); k = sg(f) * k + sg(i) * np.tanh(g); h = sg(u) * np.tanh(k); o.append(h)
            x = np.stack(o, 1)
        e = np.maximum(h @ s.w['proj.weight'].T + s.w['proj.bias'], 0); e /= np.linalg.norm(e, axis=1, keepdims=True); e = e.mean(0); return e / np.linalg.norm(e)

class Studio:
    def __init__(s):
        import mlx.core as mx
        from mlx_audio.tts.utils import load_model
        from faster_whisper import WhisperModel
        mx.set_cache_limit(int(1e9)); s.mx = mx; s.m = load_model(MODEL); s.asr = WhisperModel('small', compute_type='int8', cpu_threads=4)
    def mow(s, tekst, jak, wzorzec=None, ziarno=0, cfg=2.0):
        s.mx.random.seed(ziarno); r = list(s.m.generate(text=tekst, instruct=jak, ref_audio=wzorzec, cfg_value=cfg, inference_timesteps=12, max_tokens=int(18 + len(tekst) * .75))); s.sr = r[0].sample_rate
        w = np.concatenate([np.array(x.audio).ravel() for x in r]).astype('f4'); s.mx.clear_cache(); return w
    def ocen(s, w, tekst):
        """Rozpoznaje nagranie, zwraca zgodność z tekstem i dźwięk przycięty do mowy."""
        import librosa
        sl = [x for g in s.asr.transcribe(librosa.resample(w, orig_sr=s.sr, target_sr=16000), language='pl', beam_size=1, word_timestamps=True, condition_on_previous_text=False)[0] for x in g.words]
        if not sl: return 0, w, ''
        N = lambda t: re.sub(r'[^\w]', '', t.lower()).replace('v', 'w').replace('ph', 'f').replace('ó', 'u').replace('rz', 'ż'); txt = ''.join(x.word for x in sl); r = difflib.SequenceMatcher(None, N(tekst), N(txt), autojunk=False).ratio()
        if N(tekst)[-3:] != N(txt)[-3:]: r -= .08
        if N(tekst)[:3] != N(txt)[:3]: r -= .05
        h = s.sr // 50; e = np.array([np.sqrt((w[i:i + h] ** 2).mean()) for i in range(0, len(w) - h, h)]); prog = np.percentile(e, 95) * .03; z = np.where(e > prog)[0]; a, k = max(z[0] - 3, 0), min(z[-1] + 6, len(e))
        o = w[a * h:k * h].copy(); f = min(s.sr // 20, len(o)); o[-f:] *= np.linspace(1, 0, f); return r, o, txt

def zapisz(k, kto, w, sr):
    import soundfile as sf
    radio = any(x in kto for x in RADIO); f = 'highpass=f=130,lowpass=f=5200' if 'nagranie' in kto else 'highpass=f=350,lowpass=f=3300,acrusher=bits=10:mix=0.2,volume=1.3' if radio else 'highpass=f=60'      # nagranie: łagodny filtr, żeby głos został rozpoznawalny
    sf.write(f'{NAGR}/{k}.wav', w, sr); subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', f'{NAGR}/{k}.wav', '-af', f + ',loudnorm=I=-17:TP=-1.5,aresample=' + ('24000' if radio else '44100'), '-ac', '1', '-c:a', 'libmp3lame', '-b:a', '48k' if radio else '80k', f'{NAGR}/{k}.mp3'], check=True); os.remove(f'{NAGR}/{k}.wav')

def main():
    plik = sys.argv[1]; wklej = '--bez-wklejania' not in sys.argv; html = open(plik, encoding='utf-8').read(); kod = re.sub(r'<!--GLOSY-->.*?<!--/GLOSY-->\n', '', html[html.index('<!--/MODELE-->'):], flags=re.S); lista = kwestie(kod); os.makedirs(NAGR, exist_ok=True); os.makedirs(WZ, exist_ok=True)
    for k, t in lista.values():
        if gra(t) is None: print('Brak wskazówki aktorskiej:', k, '|', t)
    brak = {k: v for k, v in lista.items() if '--od-nowa' in sys.argv or any(v[1].startswith(p) for p in POPRAW) or not os.path.exists(f'{NAGR}/{k}.mp3')}; print(len(lista), 'kwestii, do nagrania', len(brak), flush=True)
    if brak:
        import soundfile as sf
        s = Studio(); mowca = Mowca(); odc = {}
        import librosa
        wys = {}
        for a in dict.fromkeys(aktor(v[0]) for v in brak.values()):      # wzorce głosów: najlepsze z kilku podejść, charczące odpadają
            f = f'{WZ}/{a or "Narrator"}.flac'
            if os.path.exists(f):
                hz, _, d = miara(*librosa.load(f, sr=None))
                if d > .7: wys[a] = hz; continue
            naj = None
            for i in range(8):
                r, w, _ = s.ocen(s.mow(PROBKA, OBSADA[a], ziarno=11 + i), PROBKA); hz, _, d = miara(w, s.sr); oc = min(r, .98) * 10 + min(d, .85) * 5
                if not naj or oc > naj[0]: naj = (oc, w, r, hz, d)
                if r > .95 and d > .78: break
            _, w, r, hz, d = naj; sf.write(f, w, s.sr); wys[a] = hz; print(f'WZORZEC {a or "Narrator"}: zgodność {r:.2f}, dźwięczność {d:.2f}, {hz:.0f} Hz, podejść {i + 1}', flush=True)
        for a in wys: odc[a] = mowca.odcisk(*librosa.load(f'{WZ}/{a or "Narrator"}.flac', sr=None))
        t0 = time.time()
        for n, (k, (kto, tekst)) in enumerate(brak.items()):
            jak = gra(tekst) or 'natural, conversational, expressive'; krzyk = jak.startswith(KRZYK); wz = f'{WZ}/{aktor(kto) or "Narrator"}.flac'; pr = []; prog = .45 if krzyk else .6; ten = .85 if krzyk else .9
            for i in range(MAX):
                if i >= PODEJSCIA and any(p[0] >= .9 and p[6] >= prog and p[7] >= ten for p in pr): break
                w = s.mow(wymow(tekst), jak, wz, 100 * n + i + (5000 if POPRAW else 0), 2.0 if i % 2 == 0 else 2.5); r, w, txt = s.ocen(w, wymow(tekst)); hz, pt, d = miara(w, s.sr); ta = float(odc[aktor(kto)] @ mowca.odcisk(w, s.sr)); wyzej = 12 * np.log2(max(hz, 40) / max(wys[aktor(kto)], 40))
                # głos ma pozostać głosem tej postaci (ta), także w krzyku i szepcie
                # najpierw zrozumiałość i czysty głos, potem ekspresja: krzyk ma być wyższy od zwykłego głosu postaci, rozmowa ma mieć żywą melodię
                pr.append((r, min(r, .99) * 14 + min(d, prog + .15) * 5 + min(ta, ten + .05) * 25 + (np.clip(wyzej, -2, 10) * .15 - max(wyzej - 13, 0) * .4 if krzyk else min(pt, 10) * .12), w, txt, wyzej, pt, d, ta))
            b = max(pr, key=lambda p: p[1]); zapisz(k, kto, b[2], s.sr)
            print(f'{n + 1}/{len(brak)} {time.time() - t0:.0f}s {"SPRAWDŹ " if b[0] < .88 or b[6] < prog - .15 else ""}{b[0]:.2f} z {len(pr)}, wyżej o {b[4]:.1f}, melodia {b[5]:.1f}, dźwięczność {b[6]:.2f}, głos {b[7]:.2f} {"KRZYK " if krzyk else ""}| {kto}: {b[3].strip()}', flush=True)
    if not wklej: return
    dane = {}
    for k in lista:
        f = f'{NAGR}/{k}.mp3'; d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True, check=True).stdout); dane[k] = [round(d, 2), base64.b64encode(open(f, 'rb').read()).decode()]
    blok = '<!--GLOSY-->\n<script type="application/json" id="voices">' + json.dumps(dane) + '</script>\n<!--/GLOSY-->\n'
    html = open(plik, encoding='utf-8').read(); html = re.sub(r'<!--GLOSY-->.*?<!--/GLOSY-->\n', '', html, flags=re.S).replace('<!--/MODELE-->\n', '<!--/MODELE-->\n' + blok, 1)
    open(plik, 'w', encoding='utf-8').write(html); print(f'{len(dane)} kwestii, {sum(v[0] for v in dane.values()):.0f} s, {len(blok) / 1e6:.1f} MB')

if __name__ == '__main__': main()
