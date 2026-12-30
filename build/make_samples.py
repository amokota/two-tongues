"""Records site/samples with the open Turkish voice "Cem" (MIT): python build/make_samples.py voice.onnx
Azerbaijani, with the open Kokoro voice (Apache 2.0): python build/make_samples.py folder/kokoro.onnx"""
import json, subprocess, sys, pathlib, numpy as np
repo = pathlib.Path(__file__).parent.parent; sys.path.append(str(repo / "eval")); from find import run
T = ["Toplantıdan sonra feedback bekliyorum.", "Bu akşam Game of Thrones izleyeceğiz.", "Yeni laptopumun touchpad'i çalışmıyor.", "Deadline yarın, lütfen checklist'i doldurun."]
AZ = ["İclasdan sonra feedback gözləyirəm.", "Bu axşam Game of Thrones izləyəcəyik.", "Yeni laptopumun touchpad-i işləmir.", "Deadline sabahdır, checklist-i doldurun."]
az = "kokoro" in sys.argv[1]; T = AZ if az else T
if az:
    from voices_az import speak
    def voice(s): a, sr = speak(sys.argv[1], s); return (a / np.abs(a).max() * 29000).astype("int16"), sr
else:
    from piper import PiperVoice; V = PiperVoice.load(sys.argv[1])
    def voice(s): return np.concatenate([c.audio_int16_array for c in V.synthesize(s)]), V.config.sample_rate
out = repo / ("site/samples/az" if az else "site/samples"); out.mkdir(exist_ok=True); json.dump(T, open(out / "samples.json", "w", encoding="utf8"), ensure_ascii=False)
for i, (t, r) in enumerate(zip(T, run(T, "az" if az else "tr"))):
    for k, s in (("before", t), ("after", r["text"])):
        a, sr = voice(s); print(s)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(sr), "-ac", "1", "-i", "-", "-b:a", "64k", str(out / f"{i}-{k}.mp3")], input=a.tobytes(), check=True)
