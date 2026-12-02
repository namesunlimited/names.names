"""Turns the country dataset (ds/<country>/<country>_names.txt, one 'Given Family' per line)
into data/<country>/random-names.txt (full names) and data/<country>/last-names.txt (unique surnames)."""
import os, glob
PREFIX = {"De", "Dela", "El", "Bin", "Van", "Den"}      # surname prefixes found in the dataset
NATIVE_ORDER = {"china", "taiwan", "south-korea", "vietnam"}  # family name first in these four
def split(line):
    t = line.split(); i = len(t) - 1
    while i - 1 >= 1 and t[i - 1] in PREFIX: i -= 1
    return " ".join(t[:i]), " ".join(t[i:])
for f in sorted(glob.glob("../ds/*/*_names.txt")):
    c = os.path.basename(os.path.dirname(f))
    rows = [l.strip() for l in open(f, encoding="utf-8") if l.strip()]
    full, last = [], set()
    for l in rows:
        g, s = split(l)
        last.add(s)
        full.append(f"{s} {g}" if c in NATIVE_ORDER else l)
    d = os.path.join("data", c); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "random-names.txt"), "w", encoding="utf-8").write("\n".join(full) + "\n")
    if c != "malaysia":   # Malaysia has no last-names page (Malay, Chinese and Indian pages instead)
        open(os.path.join(d, "last-names.txt"), "w", encoding="utf-8").write("\n".join(sorted(last)) + "\n")
    print(f"{c:15} random={len(full):5} surnames={len(last)}")
