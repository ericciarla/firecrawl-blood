# usage: mktables.py cmap-resources mapping-resources-pdf agl-aglfn > tables.blood
# The three folders are checkouts of the repositories of the same names at
# https://github.com/adobe-type-tools (BSD 3-Clause). The widths and encodings of the 14 standard
# fonts are read through reportlab, which carries Adobe's AFM files, and the names every CFF font
# may use without listing them through fontTools.
import unicodedata
import re
import sys
from pathlib import Path

from fontTools.cffLib import cffStandardStrings
from fontTools.ttLib.standardGlyphOrder import standardGlyphOrder
from reportlab.pdfbase import _fontdata as afm

cmaps, mappings, agl = map(Path, sys.argv[1:4])
MASK = (1 << 64) - 1


def key_of(name):
    """The same as `key_of` in base.blood."""
    b = name.encode()
    if len(b) <= 8:
        return int.from_bytes(b, "little")
    k = 0xCBF29CE484222325
    for x in b:
        k = ((k ^ x) * 0x100000001B3) & MASK
    return k | 1 << 63


def name_hash(name):
    """The same as `name_hash` in glyphs.blood."""
    return ((key_of(name) * 0x9E3779B97F4A7C15) & MASK) >> 32


# Glyph names TeX's and other math fonts use, which Adobe's list lacks. Parts that only make a
# bracket or a root longer count as spaces. Each was checked against Adobe's list, Unicode's data,
# or the glyphs drawn in public PDFs and the maps in those files.
EXTRA = """
epsilon1=03F5 rho1=03F1 pi1=03D6 lscript=2113 flat=266D natural=266E sharp=266F star=22C6 tie=2040
arrowlefttophalf=21BC arrowleftbothalf=21BD arrowrighttophalf=21C0 arrowrightbothalf=21C1
arrowhookleft=21AA arrowhookright=21A9 triangleright=25B7 triangleleft=25C1 slurbelow=2323 slurabove=2322
vector=20D7 diamondmath=22C4 minusplus=2213 circleminus=2296 circledivide=2298 circledot=2299
circlecopyrt=20DD openbullet=25E6 equivasymptotic=224D reflexsubset=2286 reflexsuperset=2287
lessequal=2264 greaterequal=2265 precedesequal=2AAF followsequal=2AB0 precedes=227A follows=227B
lessmuch=226A greatermuch=226B arrownortheast=2197 arrowsoutheast=2198 arrownorthwest=2196
arrowsouthwest=2199 similarequal=2243 owner=220B triangle=25B3 triangleinv=25BD negationslash=0338
mapsto=21A6 latticetop=22A4 perpendicular=22A5 unionmulti=228E turnstileleft=22A2 turnstileright=22A3
floorleft=230A floorright=230B ceilingleft=2308 ceilingright=2309 angbracketleft=27E8
angbracketright=27E9 bardbl=2016 arrowbothv=2195 arrowdblbothv=21D5 wreathproduct=2240 coproduct=2210
nabla=2207 unionsq=2294 intersectionsq=2293 subsetsqequal=2291 supersetsqequal=2292 squaredot=22A1
squareplus=229E squaremultiply=22A0 squaresolid=25A0 squaresmallsolid=25AA diamondsolid=2666
clockwise=21BB anticlockwise=21BA harpoonleftright=21CC harpoonrightleft=21CB squareminus=229F
forces=22A9 forcesbar=22AA satisfies=22A8 dblarrowheadright=21A0 dblarrowheadleft=219E
dblarrowleft=21C7 dblarrowright=21C9 dblarrowup=21C8 dblarrowdwn=21CA harpoonupright=21BE
harpoondownright=21C2 harpoonupleft=21BF harpoondownleft=21C3 arrowtailright=21A3 arrowtailleft=21A2
arrowparrleftright=21C6 arrowparrrightleft=21C4 shiftleft=21B0 shiftright=21B1 squiggleright=21DD
squiggleleftright=21AD curlyleft=21AB curlyright=21AC circleequal=2257 followsorequal=227F
greaterorsimilar=2273 greaterorapproxeql=2A86 multimap=22B8 therefore=2234 because=2235
equalsdots=2251 defines=225C precedesorequal=227E lessorsimilar=2272 lessorapproxeql=2A85
equalorless=2A95 equalorgreater=2A96 equalorprecedes=22DE equalorfollows=22DF precedesorcurly=227C
lessdblequal=2266 lessorgreater=2276 lessequalgreater=22DA lessorequalslant=2A7D
equaldotrightleft=2253 equaldotleftright=2252 followsorcurly=227D greaterdblequal=2267
greaterorless=2277 greaterlessequal=22DB greaterorequalslant=2A7E square=25A1 squareimage=228F
squareoriginal=2290 triangleleftequal=22B4 trianglerightequal=22B5 blacktriangleright=25B6
triangledownsld=25BC blacktriangleleft=25C0 trianglesolid=25B2
subsetdblequal=2AC5 supersetdblequal=2AC6 subsetdbl=22D0 supersetdbl=22D1 uprise=22CF downfall=22CE
planckover2pi=210F planckover2pi1=210F maltesecross=2720 Finv=2132 beth=2136
gimel=2137 daleth=2138 lessdot=22D6 greaterdot=22D7 multicloseleft=22C9 multicloseright=22CA
bardblex=2016 notbar=2224 notparallel=2226 notlessequal=2270 notgreaterequal=2271
notless=226E notgreater=226F notprecedes=2280 notfollows=2281 emptyset=2205 emptysetstress=2205
equalorsimilar=2242 digamma=03DD
visiblespace=2423 cwm=200C perthousandzero=2080 ffi=FB03 ffl=FB04 ff=FB00
dotlessj=0237 dbar=0111 Dbar=0110 Zdotaccent=017B zdotaccent=017C
Scommaaccent=0218 scommaaccent=0219 Tcommaaccent=021A tcommaaccent=021B nbspace=00A0
hyphenminus=002D bitcoin=20BF interrobang=203D numero=2116 copyleft=1F12F
summationtext=2211 summationdisplay=2211 producttext=220F productdisplay=220F integraltext=222B
integraldisplay=222B contintegraltext=222E contintegraldisplay=222E uniontext=22C3 uniondisplay=22C3
intersectiontext=22C2 intersectiondisplay=22C2 unionmultitext=2A04 unionmultidisplay=2A04
logicalandtext=22C0 logicalanddisplay=22C0 logicalortext=22C1 logicalordisplay=22C1
coproducttext=2210 coproductdisplay=2210 circleplustext=2A01 circleplusdisplay=2A01
circlemultiplytext=2A02 circlemultiplydisplay=2A02 circledottext=2A00 circledotdisplay=2A00
unionsqtext=2A06 unionsqdisplay=2A06 hatwide=0302 hatwider=0302 hatwidest=0302 tildewide=0303
tildewider=0303 tildewidest=0303 parenlefttp=239B parenleftex=0020 parenleftbt=239D parenrighttp=239E
parenrightex=0020 parenrightbt=23A0 bracketlefttp=23A1 bracketleftex=0020 bracketleftbt=23A3
bracketrighttp=23A4 bracketrightex=0020 bracketrightbt=23A6 bracelefttp=23A7 braceleftmid=23A8
braceleftbt=23A9 braceex=0020 bracerighttp=23AB bracerightmid=23AC bracerightbt=23AD integralex=23AE
radicalex=203E arrowvertex=23D0 arrowhorizex=23AF registersans=00AE registerserif=00AE
copyrightsans=00A9 copyrightserif=00A9 trademarksans=2122 trademarkserif=2122
threequartersemdash=2014 centinferior=00A2 centsuperior=00A2
commainferior=002C commasuperior=002C dollarinferior=0024 dollarsuperior=0024 hypheninferior=002D
hyphensuperior=002D periodinferior=002E periodsuperior=002E asuperior=1D43 bsuperior=1D47
dsuperior=1D48 esuperior=1D49 isuperior=2071 lsuperior=02E1 msuperior=1D50 osuperior=1D52
rsuperior=02B3 ssuperior=02E2 tsuperior=1D57
prime=2032 subsetnoteql=228A supersetnoteql=228B notsubseteql=2288 notsuperseteql=2289 integerdivide=2216
notlessorslnteql=2270 notgreaterorslnteql=2271 lessnotequal=2A87 greaternotequal=2A88 notapproxequal=2247
subsetornotdbleql=2ACB supersetornotdbleql=2ACC downslope=2572 upslope=2571 Digamma=03DC fork=22D4
complement=2201 circlering=229A radicalbt=221A Ifractur=2111 Rfractur=211C
lessornotequal=2268 greaterornotequal=2269 lessornotdbleql=2268 greaterornotdbleql=2269 notprecedesoreql=22E0
notfollowsoreql=22E1 precedeornoteqvlnt=22E8 followornoteqvlnt=22E9 lessornotsimilar=22E6
greaterornotsimilar=22E7 notlessdblequal=2270 notgreaterdblequal=2271 precedenotslnteql=2AB5
follownotslnteql=2AB6 precedenotdbleqv=2AB9 follownotdbleqv=2ABA lessnotdblequal=2A89 greaternotdblequal=2A8A
notsimilar=2241 notsubsetoreql=228A notsupersetoreql=228B notsubsetordbleql=2288 notsupersetordbleql=2289
subsetornoteql=2ACB supersetornoteql=2ACC notshortbar=2224 notshortparallel=2226 notturnstile=22AC
notforces=22AE notsatisfies=22AD notforcesextra=22AF nottriangeqlright=22ED nottriangeqlleft=22EC
nottriangleleft=22EA nottriangleright=22EB notarrowleft=219A notarrowright=219B notdblarrowleft=21CD
notdblarrowright=21CF notdblarrowboth=21CE notarrowboth=21AE dividemultiply=22C7 notexistential=2204 Gmir=2141
Omegainv=2127 barshort=2223 parallelshort=2225 approxorequal=224A archleftdown=21B6 archrightdown=21B7
epsiloninv=03F6 primereverse=2035 between=226C triangleleftsld=25C0 trianglerightsld=25B6 ringinequal=2256
lessdbleqlgreater=2A8B greaterdbleqlless=2A8C arrowtripleright=21DB arrowtripleleft=21DA orunderscore=22BB
nand=22BC perpcorrespond=2A5E measuredangle=2221 sphericalangle=2222 smile=2323 frown=2322 uniondbl=22D3
intersectiondbl=22D2 multiopenleft=22CB multiopenright=22CC geomequivalent=224E rightanglenw=231C
rightanglene=231D rightanglesw=231E rightanglese=231F circleS=24C8 circleR=24C7 dotplus=2214 revsimilar=223D
revasymptequal=22CD intercal=22BA circleasterisk=229B check=2713 dblbracketleft=27E6 dblbracketright=27E7
radicaltp=0020 radicalvertex=0020 arrowaxisleft=2190 arrowaxisright=2192
axisshort=0020 arrowvertexdbl=0020 arrowdblbt=21D3 arrowdbltp=21D1 llbracket=27E6 rrbracket=27E7 nequal=2260 vec=20D7
"""

# Names for which none of these confirms a sign, among them the pieces that tall bars and flat braces
# are made of. Their glyphs count as letters that are missing: without an entry, the code of the glyph
# would pass for its letter.
UNSURE = """
triangledown trianglesld planckover shortmid backepsilon eth1 kappa1 hslash compwordmark ng Ng
rupiah rupee onefitted isolatinsmall SS visualspace bracehtipdownleft bracehtipdownright
bracehtipupleft bracehtipupright vextendsingle vextenddouble barex
"""


def plain(c):
    """Adobe put small capitals and old-style figures at U+F7xx, over the letter they show."""
    return c & 0xFF if 0xF720 < c < 0xF800 else c


names = {}
for file in ["glyphlist.txt", "zapfdingbats.txt"]:
    for line in (agl / file).read_text().splitlines():
        if line and line[0] != "#":
            name, codes = line.split(";")
            codes = [plain(int(c, 16)) for c in codes.split()]
            if len(codes) == 1:
                names[name] = codes[0]
for pair in EXTRA.split():
    name, code = pair.split("=")
    names[name] = int(code, 16)
for name in UNSURE.split():
    names[name] = 0xFFFF
names = {n: c for n, c in names.items() if c <= 0xFFFF and not 0xE000 <= c < 0xF900}
by_hash = sorted((name_hash(n), c) for n, c in names.items())
assert len({h for h, _ in by_hash}) == len(by_hash), "two names share a hash"

words, places = [], []


def put(name, values, note=""):
    places.append((name, len(words), len(values), note))
    assert all(0 <= v <= 0xFFFF for v in values), name
    words.extend(values)


put("GLYPH_HIGH", [h >> 16 for h, _ in by_hash], "The high half of each glyph name's hash, in order.")
put("GLYPH_LOW", [h & 0xFFFF for h, _ in by_hash])
put("GLYPH_CHAR", [c for _, c in by_hash])

for table, encoding in [
    ("STANDARD", "StandardEncoding"),
    ("WINANSI", "WinAnsiEncoding"),
    ("MACROMAN", "MacRomanEncoding"),
    ("MACEXPERT", "MacExpertEncoding"),
    ("SYMBOL", "SymbolEncoding"),
    ("DINGBATS", "ZapfDingbatsEncoding"),
    ("PDFDOC", "PDFDocEncoding"),
]:
    put(table, [names.get(n, 0) if n else 0 for n in afm.encodings[encoding]])

put("CFF_STRINGS", [names.get(n, 0) for n in cffStandardStrings], "What the standard strings of CFF fonts stand for.")
put("MAC_GLYPHS", [names.get(n, 0) for n in standardGlyphOrder], "What the 258 glyphs every TrueType font can name stand for.")

ACCENTS = dict(zip([0x60, 0xB4, 0x2C6, 0x2DC, 0xAF, 0x2D8, 0x2D9, 0xA8, 0x2DA, 0x2DD, 0x2C7, 0xB8, 0x2DB],
                   [0x300, 0x301, 0x302, 0x303, 0x304, 0x306, 0x307, 0x308, 0x30A, 0x30B, 0x30C, 0x327, 0x328]))
marked = []
for i, mark in enumerate(ACCENTS.values()):
    for base in range(0x41, 0x250):
        whole = unicodedata.normalize("NFC", chr(base) + chr(mark))
        if len(whole) == 1 and ord(whole) != base:
            marked.append((base << 4 | i, ord(whole)))
marked.sort()
put("ACCENTS", list(ACCENTS) + list(ACCENTS.values()), "Accents that stand alone, then the same ones as combining marks.")
FORMS_FROM, FORMS_TO = 0xFB1D, 0xFEFD
offsets, forms = [], [0]
for c in range(FORMS_FROM, FORMS_TO):
    whole = unicodedata.normalize("NFKC", chr(c)).replace(" ", "")
    if whole in ("", chr(c)) or len(whole) > 18:
        offsets.append(0)
        continue
    offsets.append(len(forms))
    forms += [len(whole)] + [ord(x) for x in whole]
put("FORMS", offsets, "Where in `FORMS_TEXT` the plain letters of each Hebrew and Arabic form from U+FB1D on lie, or 0.")
put("FORMS_TEXT", forms, "How many letters a form stands for, then the letters.")
put("MARKED", [k for k, _ in marked] + [v for _, v in marked], "Letters with their accents: 16 times the letter plus the accent's place above, then the whole.")

latin = {names[n]: n for n in afm.widthsByFontGlyph["Helvetica"] if n in names}
put("LATIN", sorted(latin), "The characters the next six tables give widths for.")
for table, font in [
    ("SANS", "Helvetica"),
    ("SANS_BOLD", "Helvetica-Bold"),
    ("SERIF", "Times-Roman"),
    ("SERIF_BOLD", "Times-Bold"),
    ("SERIF_ITALIC", "Times-Italic"),
    ("SERIF_BOLD_ITALIC", "Times-BoldItalic"),
]:
    put(table, [afm.widthsByFontGlyph[font][latin[c]] for c in sorted(latin)])
for table, font in [("SYMBOLS", "Symbol"), ("ORNAMENTS", "ZapfDingbats")]:
    known = {names[n]: w for n, w in afm.widthsByFontGlyph[font].items() if n in names}
    put(table, sorted(known))
    put(table + "_WIDTH", [known[c] for c in sorted(known)])

astral, dropped = [], 0


def cid_table(path):
    """The character of each CID. One past U+FFFF is 0xE000 + n, for the nth of ASTRAL."""
    global dropped
    out = {}
    text = path.read_text()
    for body in re.findall(r"beginbf(?:char|range)(.*?)endbf", text, re.S):
        for line in body.strip().splitlines():
            hexes = re.findall(r"<([0-9a-fA-F]+)>", line)
            lo, hi, to = int(hexes[0], 16), int(hexes[-2], 16), bytes.fromhex(hexes[-1]).decode("utf-16-be")
            if len(to) > 1:
                dropped += 1
            for cid in range(lo, hi + 1):
                out[cid] = ord(to[0]) + (cid - lo if len(to) == 1 else 0)
    values = []
    for cid in range(max(out) + 1):
        c = out.get(cid, 0)
        if c == 0xFFFD or 0xE000 <= c < 0xF900:
            c = 0
        if c > 0xFFFF:
            if c not in astral:
                astral.append(c)
            c = 0xE000 + astral.index(c)
        values.append(c)
    return values


for table, name in [("JAPAN1", "Japan1"), ("GB1", "GB1"), ("CNS1", "CNS1"), ("KOREA1", "Korea1"), ("KR", "KR")]:
    put(table, cid_table(mappings / f"pdf2unicode/Adobe-{name}-UCS2"))
assert len(astral) <= 0x1900
put("ASTRAL", [w for c in astral for w in (c >> 16, c & 0xFFFF)])


def code_table(path):
    rows = []
    text = path.read_text()
    assert "usecmap" not in text.split("endcomments")[-1].split("begincmap")[1]
    for body in re.findall(r"begincid(?:char|range)(.*?)endcid", text, re.S):
        for line in body.strip().splitlines():
            hexes = re.findall(r"<([0-9a-fA-F]+)>", line)
            if len(hexes[0]) > 4:
                continue
            rows.append((int(hexes[0], 16), int(hexes[-1], 16), int(line.split()[-1])))
    joined = []
    for lo, hi, cid in sorted(rows):
        if joined and lo == joined[-1][1] + 1 and cid == joined[-1][2] + lo - joined[-1][0]:
            joined[-1] = (joined[-1][0], hi, joined[-1][2])
        else:
            joined.append((lo, hi, cid))
    return joined


for table, path in [
    ("RKSJ", "Adobe-Japan1-7/CMap/90ms-RKSJ-H"),
    ("GBK", "Adobe-GB1-6/CMap/GBK2K-H"),
    ("BIG5", "Adobe-CNS1-7/CMap/ETen-B5-H"),
    ("HKSCS", "Adobe-CNS1-7/CMap/HKscs-B5-H"),
    ("UHC", "Adobe-Korea1-2/CMap/KSCms-UHC-H"),
]:
    rows = code_table(cmaps / path)
    put(table, [r[0] for r in rows] + [r[1] for r in rows] + [r[2] for r in rows])

DIGITS = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
print(f"""/// Glyph names, encodings and widths of the standard fonts, and Adobe's CJK character collections.
/// From Adobe's glyph list, core font metrics, CMap resources and mapping resources: BSD 3-Clause,
/// Copyright Adobe. Generated by pkg/pdftool/tools/mktables.py; do not edit.
namespace fcb.pdf

/// Where one table lies in `WORDS`.
@derive(Copy)
priv struct Table {{ at: u64, len: u64 }}
""")
for name, at, n, note in places:
    if note:
        print(f"/// {note}")
    print(f"priv const {name}: Table = Table {{ at: {at}, len: {n} }}")
print(f"""
priv struct Words {{ at: [u16; {len(words)}] = [0; {len(words)}] }}
priv const WORDS: [u16; {len(words)}] = unpack_words(WORDS_TEXT).at

/// Every table end to end, three base-64 digits to a number.
priv const WORDS_TEXT: str = \"""", end="")
text = "".join(DIGITS[w >> 12] + DIGITS[w >> 6 & 63] + DIGITS[w & 63] for w in words)
print("\n".join(text[i : i + 120] for i in range(0, len(text), 120)) + '"')
print(f"{len(words)} words, {len(by_hash)} glyph names, {len(astral)} astral, {dropped} cut to one character", file=sys.stderr)
for p in places:
    print(p[:3], file=sys.stderr)
