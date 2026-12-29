"""Records site/samples with the open Turkish voice "Cem" (MIT): python build/make_samples.py voice.onnx"""
import json, subprocess, sys, pathlib, numpy as np
from piper import PiperVoice
repo = pathlib.Path(__file__).parent.parent; sys.path.append(str(repo / "eval")); from find import run
T = ["Toplantıdan sonra feedback bekliyorum.", "Bu akşam Game of Thrones izleyeceğiz.", "Yeni laptopumun touchpad'i çalışmıyor.", "Deadline yarın, lütfen checklist'i doldurun."]
V = PiperVoice.load(sys.argv[1]); out = repo / "site/samples"; out.mkdir(exist_ok=True); json.dump(T, open(out / "samples.json", "w", encoding="utf8"), ensure_ascii=False)
for i, (t, r) in enumerate(zip(T, run(T))):
    for k, s in (("before", t), ("after", r["text"])):
        a = np.concatenate([c.audio_int16_array for c in V.synthesize(s)]); print(s)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(V.config.sample_rate), "-ac", "1", "-i", "-", "-b:a", "64k", str(out / f"{i}-{k}.mp3")], input=a.tobytes(), check=True)
