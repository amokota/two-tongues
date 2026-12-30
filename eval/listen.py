"""A Turkish voice reads sentences, a speech recogniser that expects Turkish writes them down. Was the English word understood?"""
import glob, os, re, sys, pathlib
import numpy as np, scipy.signal as sg
FRAMES = ["Bugün {} hakkında konuştuk.", "Bence {} çok önemli.", "Dün akşam {} için bekledik.", "Bana {} lazım dedi.", "Yeni {} nerede diye sordu.", "Herkes {} istiyor artık.", "Bu hafta {} konusunu bitirdik.", "Ali {} ile ilgileniyor."]
FRAMES_AZ = ["Bu gün {} haqqında danışdıq.", "Məncə {} çox vacibdir.", "Dünən axşam {} üçün gözlədik.", "Mənə {} lazımdır dedi.", "Yeni {} haradadır deyə soruşdu.", "Hamı {} istəyir artıq.", "Bu həftə {} mövzusunu bitirdik.", "Əli {} ilə maraqlanır."]
def norm(x): return re.sub(r"[^a-zçğöşüə0-9]", "", x.replace("İ", "i").replace("I", "ı").lower().replace("ı", "i"))
def dist(a, b):
    p = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        q = [i]
        for j, y in enumerate(b, 1): q.append(min(p[j] + 1, q[-1] + 1, p[j - 1] + (x != y)))
        p = q
    return p[-1]
class Listener:
    def __init__(self, folder, voice, model="asr"):
        for d in glob.glob(sys.prefix + "/Lib/site-packages/nvidia/*/bin"): os.add_dll_directory(d); os.environ["PATH"] = d + os.pathsep + os.environ["PATH"]
        from faster_whisper import WhisperModel; from piper import PiperVoice
        self.v = voice and PiperVoice.load(f"{folder}/{voice}.onnx"); self.m = WhisperModel(f"{folder}/../{model}", device="cuda", compute_type="int8_float16"); self.cache = {}
    def speak(self, t):
        if t not in self.cache:
            from piper import SynthesisConfig
            np.random.seed(0); a = np.concatenate([c.audio_float_array for c in self.v.synthesize(t, syn_config=SynthesisConfig(noise_scale=.4, noise_w_scale=.4))]); self.cache[t] = sg.resample_poly(a, 16000, self.v.config.sample_rate).astype(np.float32)
        return self.cache[t]
    def hear(self, texts, lang="tr"):
        "texts are packed into half-minute windows"
        out, buf = [], []; gap = np.zeros(9600, np.float32)
        def flush():
            if not buf: return
            s, _ = self.m.transcribe(np.concatenate(buf), language=lang, beam_size=1, temperature=0, condition_on_previous_text=False, without_timestamps=True); h = " ".join(x.text for x in s); out.extend([h] * (len(buf) // 2)); buf.clear()
        for t in texts:
            a = self.speak(t)
            if sum(map(len, buf)) + len(a) + 9600 > 470000: flush()
            buf.extend([a, gap])
        flush(); return out
    def words(self, pairs, h=None):
        "pairs: (written word, how it is given to the voice) -> right?, letter error"
        ok, err = [], []
        if h is None: h = self.hear([FRAMES[i % len(FRAMES)].format(s) for i, (w, s) in enumerate(pairs)])
        for (w, s), t in zip(pairs, h):
            n, t = norm(w), norm(t); ok.append(n in t); err.append(min(dist(n, t[k:k + len(n) + d]) for d in (-1, 0, 1) for k in range(max(1, len(t) - len(n) + 1))) / len(n))
        return np.array(ok), np.array(err)
V = None
def say(jobs):
    "(voice file, texts) -> 16 kHz sounds; made for a pool of processes"
    global V
    import numpy as np, scipy.signal as sg
    if re.search(r"(kokoro|mms)\.onnx$", jobs[0]): import voices_az; return [(sg.resample_poly(a, 16000, sr) * 32767).clip(-32767, 32767).astype("int16") for a, sr in (voices_az.speak(jobs[0], t) for t in jobs[1])]
    from piper import PiperVoice, SynthesisConfig
    if V is None:
        import onnxruntime as ort; V = PiperVoice.load(jobs[0]); o = ort.SessionOptions(); o.intra_op_num_threads = 1; o.inter_op_num_threads = 1; V.session = ort.InferenceSession(jobs[0], sess_options=o, providers=["CPUExecutionProvider"])
    out = []
    for t in jobs[1]:
        a = np.concatenate([c.audio_float_array for c in V.synthesize(t, syn_config=SynthesisConfig(noise_scale=.4, noise_w_scale=.4))]); out.append((sg.resample_poly(a, 16000, V.config.sample_rate) * 32767).clip(-32767, 32767).astype("int16"))
    return out
