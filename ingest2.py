"""Fills data/ from the dataset: random names, last names, boy and girl first names, Malaysia/Singapore community lists."""
import os, glob, sys
sys.path.insert(0, ".")
from gender import G, parse
PREFIX = {"De", "Dela", "El", "Bin", "Van", "Den"}
NATIVE_ORDER = {"china", "taiwan", "south-korea", "vietnam"}
def split(line):
    t = line.split(); i = len(t) - 1
    while i - 1 >= 1 and t[i - 1] in PREFIX: i -= 1
    return " ".join(t[:i]), " ".join(t[i:])
def put(c, cat, lines, keep_existing=False):
    d = os.path.join("data", c); os.makedirs(d, exist_ok=True); p = os.path.join(d, cat + ".txt")
    old = []
    if keep_existing and os.path.exists(p):
        old = [l.rstrip("\n") for l in open(p, encoding="utf-8") if l.strip() and not l.startswith("#")]
    have = {l.split("|")[0].strip().lower() for l in old}
    out = old + [l for l in lines if l.split("|")[0].strip().lower() not in have]
    open(p, "w", encoding="utf-8").write("\n".join(out) + "\n")
    return len(out)
# community word lists (Malaysia and Singapore)
MY_CN_F = set("Hui Min|Jia Hao|Jia Yi|Jun Jie|Kah Wai|Mei Ling|Shu Hui|Wei Ming|Xin Yi|Zhi Qiang".split("|"))
MY_IN_F = set("Arjun Deepa Kavitha Nanthini Pavithra Priya Rajesh Suresh Thinesh Vignes".split())
CN_L = set("Ang Chan Cheah Chin Chua Goh Ho Koh Lau Lee Liew Lim Low Ng Ong Tan Tay Teo Wong Yeo Cheong Chew Chia Chong Foo Gan Heng Kwek Lew Loh Mok Pang Peh Phua Quek Seah Sim Soh Teng Toh Yap Yip".split())
IN_L = set("Krishnan Kumaran Menon Murugan Nair Pillai Raman Rao Selvam Subramaniam Kaur Kumar Singh".split())
SG_CN_F = set("En Qi|Hui Min|Jia Hao|Jia Yi|Jing Yi|Jun Jie|Kai Jie|Ke Xin|Le Xuan|Ming Hui|Shu Ting|Si Qi|Wei Jie|Xin Yi|Yi Xuan|Yu Ting|Yu Xuan|Zhi Wei|Zi Qi|Zi Xuan".split("|"))
def comm_my(first, last):
    f = "cn" if first in MY_CN_F else "in" if first in MY_IN_F else "ml"
    l = "cn" if last in CN_L else "in" if last in IN_L else "ml"
    return f, l
for f in sorted(glob.glob("../ds/*/*_names.txt")):
    c = os.path.basename(os.path.dirname(f))
    rows = [l.strip() for l in open(f, encoding="utf-8") if l.strip()]
    pairs = [split(l) for l in rows]
    full = [(g, s) for g, s in pairs]
    if c == "malaysia":
        full = [(g, s) for g, s in pairs if comm_my(g, s)[0] == comm_my(g, s)[1]]
        for tag, name in (("ml", "malay-names"), ("cn", "chinese-names"), ("in", "indian-names")):
            put(c, name, [f"{g} {s}" for g, s in full if comm_my(g, s)[0] == tag])
    if c == "singapore":
        full = [(g, s) for g, s in pairs if not (g in SG_CN_F and s not in CN_L)]
        put(c, "chinese-names", [f"{g} {s}" for g, s in full if s in CN_L])
    put(c, "random-names", [f"{s} {g}" if c in NATIVE_ORDER else f"{g} {s}" for g, s in full])
    if c != "malaysia":
        put(c, "last-names", sorted({s for g, s in pairs}))
    m, fe = G[c]
    put(c, "boy-names", sorted(parse(m)), keep_existing=True)
    put(c, "girl-names", sorted(parse(fe)), keep_existing=True)
    print(c, "ok")
