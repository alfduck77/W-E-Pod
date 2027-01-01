"""Compare how the voice says the names in past scripts with two pronunciation lists. Changes nothing."""
import collections, re, sys, urllib.request
sys.path.insert(0, "toolkit")
from podcast import script, show, spoken

WORD = r"[A-Z][A-Za-zÀ-ÿ]*(?:[-’'][A-Za-zÀ-ÿ]+)*"
words = spoken.load_words("toolkit/pronunciation.json")
count, example, firsts, mid, everything = collections.Counter(), {}, collections.defaultdict(set), set(), []
for folder in ("brief", "wepod"):
    s = show.load(folder)
    for name in script.names(s):
        for _, text in script.read(s, name).spoken:
            everything.append(text)
            for m in re.finditer(WORD, text):
                w = re.sub(r"['’]s$", "", m[0])
                before = text[:m.start()].rstrip()
                inside = bool(before) and before[-1] not in ".!?:\"“”"
                count[w] += 1
                if inside:
                    mid.add(w)
                if inside or w not in example:
                    example[w] = text[max(0, m.start() - 30):m.end() + 25].replace("\n", " ")
                prior = re.search(r"([A-Z][\w'’-]+)\s+$", text[:m.start()])
                if prior:
                    firsts[w].add(prior[1])
lower = set(re.findall(r"\b[a-z]{2,}\b", " ".join(everything)))
names = sorted(w for w in count if w in mid and len(w) > 2 and not w.isupper() and w.lower() not in lower)
print("NAMES", len(names))

from misaki import en, espeak
g2p = en.G2P(trf=False, british=False, fallback=espeak.EspeakFallback(british=False))
says, source = {}, {}
for w in names:
    text = spoken.pronounce(w, words)
    ps, tokens = g2p(text)
    says[w] = ps
    source[w] = "list" if "](" in text else min((t._.rating or 0) for t in tokens)

ARPA = dict(AA="ɑ", AE="æ", AH="ʌ", AO="ɔ", AW="W", AY="I", B="b", CH="ʧ", D="d", DH="ð", EH="ɛ", ER="əɹ", EY="A", F="f", G="ɡ", HH="h",
            IH="ɪ", IY="i", JH="ʤ", K="k", L="l", M="m", N="n", NG="ŋ", OW="O", OY="Y", P="p", R="ɹ", S="s", SH="ʃ", T="t", TH="θ", UH="ʊ",
            UW="u", V="v", W="w", Y="j", Z="z", ZH="ʒ")
import cmudict
cmu = cmudict.dict()

def plain(ps):
    """Level out differences nobody would notice."""
    ps = re.sub("[ˈˌː ]", "", ps)
    for a, b in (("ᵊ", "ə"), ("ɾ", "t"), ("T", "t"), ("ʔ", "t"), ("ᵻ", "ə"), ("ɐ", "ə"), ("ʌ", "ə"), ("ɪ", "ə"), ("ɜ", "ə"), ("ɔ", "ɑ"),
                 ("ɒ", "ɑ"), ("nɡ", "ŋɡ"), ("nk", "ŋk"), ("ɛɹ", "æɹ"), ("ɡ", "g")):
        ps = ps.replace(a, b)
    return ps

def arpa(p):
    return "".join(ARPA[re.sub(r"\d", "", x)] for x in p)

def distance(a, b):
    row = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        prev, row[0] = row[0], i
        for j, y in enumerate(b, 1):
            prev, row[j] = row[j], min(row[j] + 1, row[j - 1] + 1, prev + (x != y))
    return row[-1]

print("=== CMU")
checked = 0
for w in names:
    options = cmu.get(w.lower())
    if not options or source[w] == "list":
        continue
    checked += 1
    gap, best = min((distance(plain(says[w]), plain(arpa(p))), " ".join(p)) for p in options)
    if gap:
        print(f"C|{gap}|{count[w]}|{w}|{says[w]}|{best}|{source[w]}|{example[w]}")
print("CMU checked", checked)

print("=== VOA")
base = "https://pronounce.voanews.com/"
def get(url):
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (personal pronunciation check)"})
    with urllib.request.urlopen(request, timeout=40) as r:
        return r.read().decode("utf-8", "replace")
first = get(base + "browse-all.php")
i = first.find("phrasedetail")
print(first[max(0, i - 800):i + 1200])
print(sorted(set(re.findall(r'browse-all\.php[^"\']*', first))))
