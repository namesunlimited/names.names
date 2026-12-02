import random, re, unicodedata, sys, os
sys.path.insert(0, os.path.dirname(__file__))
import en, latin, europe, asia1, asia2, gen
def L(s): return s.split()
def sample(lst, n, seed):
    lst = list(dict.fromkeys(lst)); random.Random(seed).shuffle(lst); return lst[:n]
def clean(lst):
    out = []
    for x in lst:
        x = unicodedata.normalize("NFKD", x).encode("ascii", "ignore").decode().strip()
        if re.fullmatch(r"[A-Za-z][A-Za-z\- ]*", x): out.append(x)
    return out
EN = (L(en.EN_M), L(en.EN_F)); ES = (L(latin.ES_M), L(latin.ES_F)); PT = (L(latin.PT_M), L(latin.PT_F)); FR = (L(latin.FR_M), L(latin.FR_F))
DE = (L(europe.DE_M), L(europe.DE_F)); IT = (L(europe.IT_M), L(europe.IT_F)); NL = (L(europe.NL_M), L(europe.NL_F)); PL = (L(europe.PL_M), L(europe.PL_F))
CZ = (L(europe.CZ_M), L(europe.CZ_F)); SE = (L(europe.SE_M), L(europe.SE_F)); TR = (L(asia1.TR_M), L(asia1.TR_F)); FA = (L(asia1.FA_M), L(asia1.FA_F)); AR = (L(asia1.AR_M), L(asia1.AR_F))
IN = (L(asia2.IN_M), L(asia2.IN_F)); UZ = (L(asia2.UZ_M), L(asia2.UZ_F)); MY = (L(asia2.MY_M), L(asia2.MY_F))
def part(p, n, seed): return (sample(p[0], n, seed), sample(p[1], n, seed + 1))
def join(*ps): return ([x for p in ps for x in p[0]], [x for p in ps for x in p[1]])
def extra(c):
    if c in ("united-states", "united-kingdom", "australia"): return EN
    if c == "canada": return join(EN, part(FR, 180, 3))
    if c == "philippines": return join(part(EN, 350, 4), part(ES, 250, 5))
    if c == "singapore": return join(part(EN, 300, 6), (gen.singapore_cn(True), gen.singapore_cn(False)), part(MY, 80, 7), part(IN, 100, 8))
    if c == "mexico": return ES
    if c == "brazil": return PT
    if c == "france": return FR
    if c == "belgium": return join(NL, part(FR, 250, 9))
    if c == "germany": return DE
    if c == "italy": return IT
    if c == "poland": return PL
    if c == "czech-republic": return CZ
    if c == "sweden": return SE
    if c == "turkey": return TR
    if c == "iran": return FA
    if c in ("egypt", "saudi-arabia", "morocco"): return AR
    if c == "uzbekistan": return join(UZ, part(AR, 80, 10), part(FA, 40, 11))
    if c == "india": return IN
    if c == "malaysia": return join(MY, part(AR, 150, 12))
    if c == "thailand": return (gen.thailand(True), gen.thailand(False))
    if c == "taiwan": return (gen.taiwan(True), gen.taiwan(False))
    if c == "china": return (gen.china(True), gen.china(False))
    if c == "south-korea": return (gen.korea(True), gen.korea(False))
    if c == "vietnam": return (gen.vietnam(True), gen.vietnam(False))
    return ([], [])
FIX_M = {"Ece", "Zahra", "Bilge", "Dalkilic", "Hazar", "Gurpreet", "Harjot", "Jashan", "Manjot", "Navdeep", "Sukhdeep", "Parminder", "Nikola", "Nour"}
FIX_F = {"Dariush", "Atharva", "Raheem", "Mehul", "Amrit", "Gurpreet", "Manpreet", "Harmeet", "Navneet", "Simranjeet", "Kirandeep", "Mandeep", "Parminder", "Taranjeet", "Jasmeet", "Rajvinder", "Mani", "Nikola"}
