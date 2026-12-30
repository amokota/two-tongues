"""English sounds written with Turkish or Azerbaijani letters, using the spelling where Turkish readers do the same (laptop -> leptop)."""
TR = dict(aa="o", schwa="ı", iy="ii", uw="uu", ow="ov", er="ır", ah="a", ae="e", ng="ng", hh="h", w="v")
AZ = dict(TR, ae="ə", ow="ou", g="q", iy="i", uw="u")                       # Azerbaijani has a letter for the a in laptop, and q is a hard g
CONS = dict(B="b", CH="ç", D="d", DH="d", F="f", G="g", JH="c", K="k", L="l", M="m", N="n", P="p", R="r", S="s", SH="ş", T="t", TH="t", V="v", Y="y", Z="z", ZH="j")

def sound(x, letter, o=TR):
    p, stress = (x[:-1], x[-1]) if x[-1].isdigit() else (x, "")
    if p == "G" and "g" in o: return o["g"]
    if p in CONS: return CONS[p]
    if p == "HH": return o["hh"]
    if p == "W": return o["w"]
    if p == "NG": return "n" if letter == "n" and o["ng"] == "ng" else o["ng"]
    if p in ("AA", "AO"): return o["aa"] if letter == "o" else ("o" if p == "AO" else "a")
    if p == "AH":
        if stress == "0": return {"a": "ı", "e": "ı", "i": "i", "y": "i", "o": "o", "u": "ı"}.get(letter, "ı") if o["schwa"] == "spelled" else o["schwa"]
        return o["ah"]
    if p == "ER": return o["er"] if stress == "0" else "ör"
    return dict(AE=o["ae"], AW="au", AY="ay", EH="e", EY="ey", IH="i", IY=o["iy"] if stress != "0" else "i", OW=o["ow"], OY="oy", UH="u", UW=o["uw"] if stress != "0" else "u")[p]

def respell(word, cuts, o=TR):
    out = [""] * len(word)
    for i, (c, xs) in enumerate(zip(word, cuts)):
        s = ""
        for x in xs:
            t = sound(x, c, o)
            if x == "NG": t = "n" + o.get("g", "g") if c == "g" or word[i:i + 2] == "ng" else "n"   # sing, but bank: its k follows anyway
            s += t
        out[i] = s
    for i in range(1, len(out)):  # no doubled consonants
        if out[i] and out[i - 1] and out[i][0] == out[i - 1][-1] and out[i][0] not in "aeəıioöuü": out[i] = out[i][1:]
    return out
