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
import html, time
entries = []
for tab in ("ad", "ej", "kn", "os", "tz"):
    start, total = 0, 1
    while start < total:
        page = get(f"{base}browse-all.php?tab={tab}&start={start}")
        found = re.search(r"Showing \d+ - \d+ of (\d+)", page)
        total = int(found[1]) if found else 0
        for name, how in re.findall(r"<td><strong>(.*?)</td>\s*<td>(.*?)</td>", page, re.S):
            clean = lambda x: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", x)).replace("\xa0", " ")).strip()
            entries.append((clean(name), clean(how)))
        start += 100
        time.sleep(0.5)
print("VOA entries", len(entries))
matched = set()
for name, how in entries:
    last, _, first = name.partition(",")
    for w in names:
        if last.strip().lower() == w.lower() or (not first and w.lower() in name.lower().split()):
            same = not first or any(f.lower() in first.lower().split() for f in firsts[w])
            matched.add(w)
            print(f"V|{'same' if same else 'surname'}|{count[w]}|{w}|{says[w]}|{name}|{how}|{source[w]}|{example[w]}")
print("=== NEITHER")
for w in names:
    if w.lower() not in cmu and w not in matched and source[w] != "list":
        print(f"N|{count[w]}|{w}|{says[w]}|{source[w]}|{example[w]}")
