"""Two open Azerbaijani voices. speak(file, text) -> (sound, samples per second)"""
import re, os, json, pathlib, numpy as np
M = {}
def session(p):
    import onnxruntime as ort; o = ort.SessionOptions(); o.intra_op_num_threads = o.inter_op_num_threads = 1; return ort.InferenceSession(p, sess_options=o, providers=["CPUExecutionProvider"])
def load(p):
    d = pathlib.Path(p).parent
    if "mms" in p: return session(p), {l.rsplit(" ", 1)[0]: int(l.rsplit(" ", 1)[1]) for l in open(d / "mms.txt", encoding="utf8").read().split("\n") if l.strip()}
    from piper.phonemize_espeak import EspeakPhonemizer
    return session(p), json.load(open(d / "kokoro.json", encoding="utf8"))["vocab"], np.fromfile(d / "aoede.bin", np.float32).reshape(-1, 256), EspeakPhonemizer()
def speak(p, text):
    if p not in M: M[p] = load(p)
    m = M[p]
    if "mms" in p:                                                      # reads letters
        ids = [m[1][c] for c in text.replace("İ", "i").replace("I", "ı").lower() if c in m[1]]; x = [0] * (2 * len(ids) + 1); x[1::2] = ids; one = lambda v: np.array([v], np.float32)
        return m[0].run(None, dict(x=np.array([x]), x_length=np.array([len(x)]), noise_scale=one(.4), length_scale=one(1), noise_scale_w=one(.4)))[0].ravel(), 16000
    ph = "".join("".join(s) for s in m[3].phonemize("az", text)).replace("ɫ", "l").replace("̧", "̧"); ids = [m[1][c] for c in ph if c in m[1]]     # reads sounds given by espeak
    return m[0].run(None, dict(input_ids=np.array([[0, *ids, 0]]), style=m[2][min(max(len(ph) - 1, 25), len(m[2]) - 1)][None], speed=np.array([1], np.int32)))[0].ravel(), 24000
