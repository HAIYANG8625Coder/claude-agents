# Check that one character sounds like the same person in every clip.
# usage: python3 voice-check.py <name> clip1.wav clip2.wav ...
# Needs: pip install torch --index-url https://download.pytorch.org/whl/cpu && pip install resemblyzer
# Prints the speaker similarity of every pair. Same person, clean audio: about 0.85 or more.
# A clip that is below about 0.80 against the others is the one that sounds different.
import sys, itertools
import numpy as np
from resemblyzer import VoiceEncoder, preprocess_wav

name, files = sys.argv[1], sys.argv[2:]
enc = VoiceEncoder("cpu", verbose=False)
E = {f: enc.embed_utterance(preprocess_wav(f)) for f in files}
pairs = [(a, b, float(np.dot(E[a], E[b]))) for a, b in itertools.combinations(files, 2)]
for a, b, s in pairs:
    print(f"{name}  {a} ~ {b}: {s:.3f}")
worst = min(pairs, key=lambda p: p[2])
avg = {f: np.mean([s for a, b, s in pairs if f in (a, b)]) for f in files}
print(f"{name}  lowest pair {worst[2]:.3f} ({worst[0]} ~ {worst[1]}); least like the others: "
      f"{min(avg, key=avg.get)} ({min(avg.values()):.3f})")
