"""Builds data/ from the latest datasets: ../v2 (28 countries + category files) and ../ex (expanded China, Vietnam, South Korea, Malaysia)."""
import os, glob, sys, shutil
sys.path.insert(0, ".")
from gender import G, parse
PREFIX = {"De", "Dela", "El", "Bin", "Van", "Den"}
NATIVE_ORDER = {"china", "taiwan", "south-korea", "vietnam"}
EXPANDED = {"china", "vietnam", "south-korea", "malaysia"}
def split(line):
    t = line.split(); i = len(t) - 1
    while i - 1 >= 1 and t[i - 1] in PREFIX: i -= 1
    return " ".join(t[:i]), " ".join(t[i:])
def rd(path):
    return [l.strip() for l in open(path, encoding="utf-8") if l.strip() and not l.startswith("#")]
def put(c, cat, lines):
    d = os.path.join("data", c); os.makedirs(d, exist_ok=True)
    seen, out = set(), []
    for l in lines:
        k = l.split("|")[0].strip().lower()
        if k and k not in seen: seen.add(k); out.append(l)
    open(os.path.join(d, cat + ".txt"), "w", encoding="utf-8").write("\n".join(out) + "\n")
    return len(out)
shutil.rmtree("data", ignore_errors=True)
MY_CN_F = set("Hui Min|Jia Hao|Jia Yi|Jun Jie|Kah Wai|Mei Ling|Shu Hui|Wei Ming|Xin Yi|Zhi Qiang".split("|"))
MY_IN_F = set("Arjun Deepa Kavitha Nanthini Pavithra Priya Rajesh Suresh Thinesh Vignes".split())
CN_L = set("Ang Chan Cheah Chin Chua Goh Ho Koh Lau Lee Liew Lim Low Ng Ong Tan Tay Teo Wong Yeo Cheong Chew Chia Chong Foo Gan Heng Kwek Lew Loh Mok Pang Peh Phua Quek Seah Sim Soh Teng Toh Yap Yip".split())
IN_L = set("Krishnan Kumaran Menon Murugan Nair Pillai Raman Rao Selvam Subramaniam Kaur Kumar Singh".split())
SG_CN_F = set("En Qi|Hui Min|Jia Hao|Jia Yi|Jing Yi|Jun Jie|Kai Jie|Ke Xin|Le Xuan|Ming Hui|Shu Ting|Si Qi|Wei Jie|Xin Yi|Yi Xuan|Yu Ting|Yu Xuan|Zhi Wei|Zi Qi|Zi Xuan".split("|"))
def comm_my(g, s):
    return ("cn" if g in MY_CN_F else "in" if g in MY_IN_F else "ml", "cn" if s in CN_L else "in" if s in IN_L else "ml")
CATFILES = {  # v2 category files -> site category
    "philippines_nicknames": ("philippines", "nicknames"), "australia_nicknames": ("australia", "nicknames"),
    "brazil_nicknames": ("brazil", "nicknames"), "thailand_nicknames": ("thailand", "nicknames"),
    "india_hindu_names": ("india", "hindu-names"), "india_muslim_names": ("india", "muslim-names"), "india_sikh_names": ("india", "sikh-names"),
    "singapore_malay_names": ("singapore", "malay-names"), "singapore_indian_names": ("singapore", "indian-names"),
    "united-states_unisex_names": ("united-states", "unisex-names")}
for c in sorted(G):
    main = rd(f"../ex/{c}/{c}_names.txt") if c in EXPANDED else rd(f"../v2/{c}/{c}_names.txt")
    pairs = [split(l) for l in main]
    if c == "malaysia":
        old = [split(l) for l in rd(f"../v2/malaysia/malaysia_names.txt")]
        old = [(g, s) for g, s in old if comm_my(g, s)[0] == comm_my(g, s)[1]]
        pairs = pairs + old
        for tag, name in (("ml", "malay-names"), ("cn", "chinese-names"), ("in", "indian-names")):
            put(c, name, [f"{g} {s}" for g, s in pairs if comm_my(g, s)[0] == tag and comm_my(g, s)[1] == tag])
    if c == "singapore":
        pairs = [(g, s) for g, s in pairs if not (g in SG_CN_F and s not in CN_L)]
        put(c, "chinese-names", [f"{g} {s}" for g, s in pairs if s in CN_L])
    put(c, "random-names", [f"{s} {g}" if c in NATIVE_ORDER else f"{g} {s}" for g, s in pairs])
    if c != "malaysia": put(c, "last-names", sorted({s for g, s in pairs}))
    if c in EXPANDED:
        boys = rd(f"../ex/{c}/{c}_boy_first_names_120.txt"); girls = rd(f"../ex/{c}/{c}_girl_first_names_120.txt")
        if c == "malaysia":
            boys += [x for x in parse(G[c][0]) if x in MY_IN_F]; girls += [x for x in parse(G[c][1]) if x in MY_IN_F]
            girls = [x for x in girls if x != "Ilham"]
        if c == "south-korea": girls = [x for x in girls if x != "Ji-ho"]
    else:
        from gender_extra import X
        boys = parse(G[c][0]) + parse(X[c][0]); girls = parse(G[c][1]) + parse(X[c][1])
        clash = {b.lower() for b in boys} & {g.lower() for g in girls}   # names listed for both genders are left out of both
        boys = [b for b in boys if b.lower() not in clash]; girls = [g for g in girls if g.lower() not in clash]
        if clash: print(c, "left out (both genders):", sorted(clash))
    if c == "united-states":
        boys = rd("/tmp/seed/us_boy.txt") + boys; girls = rd("/tmp/seed/us_girl.txt") + girls
    from pools import mix
    xm, xf = mix.extra(c)
    boys = list(boys) + mix.clean(xm); girls = list(girls) + mix.clean(xf)
    boys = [b for b in boys if b not in mix.FIX_M]; girls = [g for g in girls if g not in mix.FIX_F]
    clash = {b.lower() for b in boys if "|" not in b} & {g.lower() for g in girls if "|" not in g}
    boys = [b for b in boys if b.lower() not in clash]; girls = [g for g in girls if g.lower() not in clash]
    put(c, "boy-names", boys if c == "united-states" else sorted(boys, key=str.lower)); put(c, "girl-names", girls if c == "united-states" else sorted(girls, key=str.lower))
for key, (c, cat) in CATFILES.items():
    n = put(c, cat, rd(f"../v2/{c}/{key}.txt")); print(f"{c}/{cat}: {n}")
