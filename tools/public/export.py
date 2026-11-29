#!/usr/bin/env python3
# Author: Claude (Anthropic) for Ken Rother's System-5 project, 2026-11-15
"""Make the public System-5 repository (github.com/ksr/System-5) from this one.

    python3 tools/public/export.py                       build the public tree in a temporary folder and scan it
    python3 tools/public/export.py --out ../System-5     ... and make ../System-5 hold exactly that tree
    python3 tools/public/export.py --out ../System-5 --commit "message"     ... and commit it there

ksr/elf stays the working repository: it keeps Claude's notes and the history of the third-party files. ksr/System-5
is a copy of its publishable files, made by this program from a commit (--ref, default HEAD, so nothing uncommitted
is ever published). The program never pushes: Ken pushes, after looking at what it made.

1. The files of the commit, minus PRIVATE below.
2. The files in tools/public/overrides/ in place of the working ones (the Codespace set-up without the private
   repository and Elf/OS v5).
3. The scan, as YACC1-D's (ported 2026-11-29, Ken: "Yes, add them"; the readers and the private patterns are in
   scanlib.py, the tests in test_export.py). Any finding stops it, unless ALLOW below names it with a reason: a file
   of the third-party folders that moved to private-resources on 2026-11-15; secrets (private keys, tokens,
   passwords); email addresses (with a real top-level domain); phone numbers; reserved-rights and do-not-distribute
   notices; a home-folder path (Mac, Windows, Linux) or /private/tmp; the private patterns (../private-resources: an
   address, old addresses, a licence serial, the Macs' login names); a GPS position, a camera, a capture time or a
   time-zone offset in a picture's Exif or XMP data, and other text in its metadata; a file over 50 MB. It reads every
   file, every member of a zip and of a zip in a zip, .rar/.7z/.tar/.tgz/.gz/.Z contents, UTF-16 text (either end),
   each PDF's compressed streams, each PDF's text as a reader shows it, and (unless --no-ocr, never for a copy to
   publish) the text macOS's Vision recognises in every PDF page and picture. The one narrow pass: an embedded font's
   copyright, trademark and licence records (its name table, in UTF-16) for the rights rule only
   (scanlib.FONT_NOTICES; a font that does not add up is scanned whole). Pictures inside zips get their metadata
   and OCR read too. The scan stops if the PDF text or the OCR comes back for fewer files than it asked for (a swift
   that runs and reads nothing). A finding is printed with what matched, except a private pattern's (its label only) and a
   home folder's (the rule only).
   Before the scan, KiCad's and Eagle's paths to where their files were are taken out of every text file: a path into
   this repository becomes relative to it (/Users/<name>/Developer/elf/hardware/... -> hardware/...), any other one
   starts at ~/ (Ken, 2026-11-20: no usernames in the public copy).
4. With --out, the folder is made to hold exactly the tree (git init on first use); with --commit, it is committed.
"""
import argparse, io, os, re, shutil, subprocess, sys, tarfile, tempfile, zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scanlib as sl                                       # noqa: E402  the readers and the private patterns

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
OVERRIDES = os.path.join(ROOT, "tools", "public", "overrides")
MARK = "system5-public-export"            # in the output's .git/: this program made that folder and may empty it

PRIVATE = [                               # kept out of the public repository
    "CLAUDE.md",                          # the working notes for Claude sessions (Ken, 2026-11-15)
    "docs/.removed-dups.txt",             # the list of duplicates left out of the old website copy
    ".github/workflows/website.yml",      # the website is built and published from ksr/elf
    "tools/public/overrides/",            # copied over the working files, not as themselves
]
MOVED = ["reference/", "firmware/elfos-install-rom/", "firmware/system4-tiny-basic-rom/", "software/rcasm-mac-build/",
         "software/disktool/", "hardware/memory/eagle/rev-b/bringup/2026-10-30-eprom-ic5"]   # third-party: never

SECRETS = [(re.compile(p), what) for p, what in [
    (rb"-----BEGIN [A-Z ]*PRIVATE KEY-----", "a private key"),
    (rb"\bgh[pousr]_[A-Za-z0-9]{36,}", "a GitHub token"),
    (rb"\bgithub_pat_[A-Za-z0-9_]{22,}", "a GitHub token"),
    (rb"\bAKIA[0-9A-Z]{16}\b", "an AWS key"),
    (rb"\bAIza[0-9A-Za-z_-]{35}", "a Google API key"),
    (rb"\bxox[abposr]-[A-Za-z0-9-]{10,}", "a Slack token"),
    (rb"\bsk_live_[0-9A-Za-z]{16,}", "a payment key"),
    (rb"(?i)\b(password|passwd|secret|api[_-]?key|auth[_-]?token)\b\s*[:=]\s*['\"][^'\"\s]{6,}['\"]", "a password or key"),
]]
EMAIL = re.compile(rb"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")
PHONE = re.compile(rb"(?<![\w.$#-])(?:\(\d{3}\) ?|\d{3}[-. ])\d{3}[-.]\d{4}(?![\w.-])")
RIGHTS = re.compile(rb"(?i)all right[s] reserved|do not distribut[e]|not for (?:re)?distributio[n]|confidentia[l]|proprietar[y]")
IMAGES = {".png", ".jpg", ".jpeg", ".gif", ".bmp", ".tif", ".tiff", ".heic", ".webp"}
USERS = re.compile(rb"/Users/(?!\.\.\.)[A-Za-z0-9._-]+")          # a home folder; "/Users/..." is the generic one
HOME_REPO = re.compile(rb"/Users/(?!\.\.\.)[A-Za-z0-9._-]+/Developer/elf/")
HOME = re.compile(rb"/Users/(?!\.\.\.)[A-Za-z0-9._-]+/")
BINARY = {".pdf", ".zip"} | IMAGES
DATA = {".gbr", ".gbl", ".gtl", ".gbs", ".gts", ".gbo", ".gto", ".gko", ".gbp", ".gtp", ".gm1", ".g1", ".g2", ".drl",
        ".xln", ".kicad_pcb", ".kicad_sch", ".kicad_pro", ".kicad_prl", ".kicad_sym", ".kicad_mod", ".net", ".hex",
        ".lst", ".rpt", ".pos", ".svg", ".dsn", ".ses", ".sym", ".ps", ".eps", ".rom", ".bin", ".img", ".lbr", ".brd",
        ".sch", ".pdf", ".zip", ".png", ".jpg", ".jpeg", ".gif", ".bmp", ".step", ".wrl", ".dri", ".gpi", ".cmp",
        ".sol", ".stc", ".sts", ".plc", ".pls", ".crc", ".crs"}    # numbers in these are data, not phone numbers
BIG = 50 * 1024 * 1024
TLDS = set("com net org edu gov mil int info biz name pro io co me tv us uk de fr nl be at ch it es pt se no dk fi "
           "is ie pl cz sk hu ro ru ua jp cn kr tw hk sg in au nz ca mx br ar za eu cc ws".split())
ALLOW = [  # (rule, path pattern, matched-text pattern, why): findings checked by hand and left in
    ("email", r"^hardware/libraries/eagle/library/74xx-eu\.lbr$", r"^librarian@cadsoft\.de$",
     "CadSoft's library contact address, inside their own Eagle library (2026-11-15)"),
    ("email", r"^hardware/video-g/kicad/text-1\.0/video-g-text-gerbers\.zip$", r"^q@4\.ls$",
     "six bytes of the zip's packed data (offset 94324, in the deflate stream of video-g-text-F_Silkscreen.gbr), "
     "not text: the files in the zip, scanned unpacked, have no finding. The zip is the one made on 2026-11-22; "
     "a rebuilt zip has other bytes, and this entry then matches nothing (2026-11-23)"),
]


def tree(ref, stage):
    """the commit's files into stage, minus PRIVATE, plus the overrides; the list of findings so far"""
    p = subprocess.Popen(["git", "-C", ROOT, "archive", "--format=tar", ref], stdout=subprocess.PIPE)
    with tarfile.open(fileobj=p.stdout, mode="r|") as t:
        t.extractall(stage, **({"filter": "data"} if hasattr(tarfile, "data_filter") else {}))
    if p.wait(): sys.exit("git archive %s failed" % ref)
    found = []
    for rel in files(stage):
        if any(rel == m or rel.startswith(m) for m in MOVED):
            found.append(("third-party", rel, rel))
    for rel in PRIVATE:
        p = os.path.join(stage, rel)
        if os.path.isdir(p): shutil.rmtree(p)
        elif os.path.lexists(p): os.remove(p)
    for rel in files(OVERRIDES) if os.path.isdir(OVERRIDES) else []:
        dst = os.path.join(stage, rel)
        if not os.path.exists(dst):
            sys.exit("tools/public/overrides/%s replaces nothing: %s is not in %s" % (rel, rel, ref))
        shutil.copy2(os.path.join(OVERRIDES, rel), dst)
    return found


def strip_homes(stage):
    """home-folder paths out of every text file: into this repository relative to it, anything else from ~/"""
    n, where = 0, 0
    for rel in files(stage):
        path = os.path.join(stage, rel)
        if os.path.islink(path) or os.path.splitext(rel)[1].lower() in BINARY: continue
        b = open(path, "rb").read()
        if b"/Users/" not in b or b"\0" in b[:8192]: continue
        b, k1 = HOME_REPO.subn(b"", b)
        b, k2 = HOME.subn(b"~/", b)
        if k1 + k2:
            open(path, "wb").write(b); n += k1 + k2; where += 1
    return n, where


def files(top):
    for d, dirs, fs in os.walk(top):
        dirs[:] = [x for x in dirs if x != ".git"]
        for f in fs:
            yield os.path.relpath(os.path.join(d, f), top)


# ---- the scan (2026-11-29: YACC1-D's, ported: Ken, "Yes, add them") ---------------------------------------------

def real_email(m):
    """an address's last part must be a real top-level domain, all lower or all upper case: the regex alone matches
    picture names (mt1@2x.jpg) and chance runs of letters in packed bytes"""
    tld = m.rsplit(b".", 1)[-1]
    return tld.lower().decode("latin-1") in TLDS and (tld.islower() or tld.isupper())


def parts(name, data, depth=0):
    """(name, bytes, the bytes the rights rule reads) of a file and of everything inside it: a PDF's inflated
    streams (with the embedded fonts' notice records blanked for the rights rule only: scanlib.FONT_NOTICES), the
    members of a zip and of a zip in it, .rar/.7z/.tar/.tgz/.gz/.Z contents, Keynote .iwa parts. A picture inside a
    zip comes with None for the third: scan() reads its metadata and its pixels (OCR), as a picture on its own"""
    yield name, data, data
    low = name.lower()
    if low.endswith(".pdf"):
        full, kept, n = sl.pdf_streams(data)
        FONTS[0] += n
        yield name + "!streams", full, kept
    elif low.endswith(sl.ZIPS):
        try:
            z = zipfile.ZipFile(io.BytesIO(data))
            for i in z.infolist():
                if i.filename.endswith("/"):
                    continue
                if any(m in i.filename for m in MOVED):
                    yield name + "!" + i.filename, b"", b""   # (named as third-party in scan())
                if os.path.splitext(i.filename)[1].lower() in IMAGES:
                    yield name + "!" + i.filename, z.read(i), None
                elif depth < 3:
                    yield from parts(name + "!" + i.filename, z.read(i), depth + 1)
        except (zipfile.BadZipFile, OSError, RuntimeError, NotImplementedError):
            yield name + "!", b"unreadable zip", b""
    else:
        u = sl.unpack(name.split("!")[-1], data)
        if u:
            yield name + "!*", u, u


FONTS = [0]                                 # font notice records blanked for the rights rule, this run


def elf_scan(rel, b, found, ext, rights=None):
    """elf's rules over bytes, and over the same bytes with the zeros of UTF-16 text (either end) dropped"""
    rights = b if rights is None else rights
    views = [(b, rights)]
    if b"\0" in b:
        views.append((b.replace(b"\0", b""), rights.replace(b"\0", b"")))
    for v, r in views:
        for rx, what in SECRETS:
            for m in rx.finditer(v): found.append(("secret: " + what, rel, m.group(0)))
        for m in EMAIL.finditer(v):
            if real_email(m.group(0)): found.append(("email", rel, m.group(0)))
        if ext not in DATA and b"\0" not in v[:8192]:
            for m in PHONE.finditer(v): found.append(("phone", rel, m.group(0)))
        for m in RIGHTS.finditer(r): found.append(("rights", rel, r[max(0, m.start() - 60):m.end()]))
        for m in USERS.finditer(v): found.append((HOME_RULE, rel, None))   # the name is never printed


CAMERA = {271: "Make", 272: "Model", 306: "DateTime", 36867: "DateTimeOriginal", 36868: "DateTimeDigitized",
          36880: "OffsetTime", 36881: "OffsetTimeOriginal", 36882: "OffsetTimeDigitized", 42033: "BodySerialNumber",
          42036: "LensModel", 315: "Artist", 33432: "Copyright"}
XMP_FIELDS = re.compile(rb"(?:xmp:(?:CreateDate|ModifyDate|MetadataDate)|photoshop:DateCreated|exif:DateTimeOriginal|"
                        rb"tiff:(?:Make|Model)|dc:creator)\b[^<>]{0,40}")


def image(rel, path, found, pats):
    """a picture's metadata: a GPS position, a camera, a capture time or its time-zone offset (Exif or XMP), and the
    text it carries (Exif strings, PNG text) scanned like a file's; its pixels are read by the OCR"""
    try:
        from PIL import Image
        with Image.open(path) as im:
            exif = im.getexif(); g = exif.get_ifd(0x8825); sub = exif.get_ifd(0x8769)
            text = [v for v in list(exif.values()) + list(im.info.values()) if isinstance(v, (str, bytes))]
        if g and (2 in g or 4 in g): found.append(("GPS position", rel, b"(a position)"))
        tags = {k: v for k, v in list(exif.items()) + list(sub.items()) if k in CAMERA}
        if tags:
            found.append(("picture metadata", rel, ", ".join("%s %s" % (CAMERA[k], str(v).strip("\0 ")[:24])
                                                            for k, v in sorted(tags.items())).encode()))
        with open(path, "rb") as fh:
            raw = fh.read(256 * 1024)
        if b"<x:xmpmeta" in raw:
            m = XMP_FIELDS.search(raw)
            if m: found.append(("picture metadata", rel, b"XMP " + m.group(0)[:60]))
        t = b"\n".join(v.encode("utf-8", "replace") if isinstance(v, str) else v for v in text)
        elf_scan(rel + "!metadata", t, found, ".txt")
        for label in sl.scan_bytes(t, pats): found.append((label, rel + "!metadata", None))
    except Exception as e:                                  # an image PIL cannot read is looked at by hand
        found.append(("unreadable image", rel, str(e)[:80].encode()))


HOME_RULE = "home folder path"            # elf's USERS rule and scanlib's home-folder patterns report under one name


def scan(stage, pats, ocr=True):
    """-> (findings, allowed, OCR files read, font notice records passed); a finding is (rule, where, matched bytes,
    or None where the match is not to be printed: a private pattern, a home folder's name)"""
    found = []
    FONTS[0] = 0
    every = sorted(f for f in files(stage) if not os.path.islink(os.path.join(stage, f)))
    zdir = tempfile.mkdtemp(prefix="export-zip-pictures-")   # pictures found inside zips, written out to be read
    zpics = {}                                               # their file there -> where they are in the tree
    try:
        return _scan(stage, pats, ocr, found, every, zdir, zpics)
    finally:
        shutil.rmtree(zdir, ignore_errors=True)


def _scan(stage, pats, ocr, found, every, zdir, zpics):
    for rel in every:
        path = os.path.join(stage, rel)
        if os.path.getsize(path) > BIG: found.append(("over 50 MB", rel, str(os.path.getsize(path)).encode()))
        if os.path.splitext(rel)[1].lower() in IMAGES:
            image(rel, path, found, pats); continue
        with open(path, "rb") as fh:
            whole = fh.read()
        for name, data, rights in parts(rel, whole):
            inner = name.split("!")[-1] if "!" in name else ""
            if inner and any(m in inner for m in MOVED): found.append(("third-party", name, inner.encode()))
            if rights is None:                       # a picture inside a zip: its metadata here, its pixels by the OCR
                tmp = "%d%s" % (len(zpics), os.path.splitext(inner)[1].lower())
                with open(os.path.join(zdir, tmp), "wb") as fh:
                    fh.write(data)
                zpics[tmp] = name
                image(name, os.path.join(zdir, tmp), found, pats)
                continue
            ext = ".pdf" if name.endswith("!streams") else os.path.splitext(inner or rel)[1].lower()
            elf_scan(name, data, found, ext, rights)
            for label in sl.scan_bytes(data, pats): found.append((label, name, None))
    # the PDFs' text and the OCR must come back for every file they were asked for: a swift that runs and reads nothing
    # (an Xcode licence not accepted, a broken SDK) must stop the scan, not let it say "clean" (YACC1-D's guard; QA)
    pdfs = [f for f in every if f.lower().endswith(".pdf")]
    texts = sl.pdf_texts(stage, every)
    if texts is None or len(texts) < len(pdfs):
        sys.exit("the PDFs' text was read for %s of %d PDFs (swift, PDFKit, from the Xcode command-line tools): the scan "
                 "is incomplete" % ("none" if texts is None else len(texts), len(pdfs)))
    texts = {f + "!text": t for f, t in texts.items()}
    n_ocr = 0
    if ocr:
        pics = [f for f in every if f.lower().endswith(sl.PICTURES)]
        o = sl.ocr_texts(stage, every)
        oz = sl.ocr_texts(zdir, sorted(zpics))
        if o is None or oz is None or len(o) < len(pics) or len(oz) < len(zpics):
            sys.exit("the OCR read %s of %d PDFs and pictures (swift, Vision, from the Xcode command-line tools): the scan "
                     "is incomplete; use --no-ocr only to try a change" % (
                         "none" if o is None or oz is None else len(o) + len(oz), len(pics) + len(zpics)))
        n_ocr = len(o) + len(oz)
        texts.update({f + "!ocr": t for f, t in o.items()})
        texts.update({zpics[f] + "!ocr": t for f, t in oz.items()})
    for where, t in texts.items():                          # elf's rules and the private patterns over the text shown
        for rx, what in SECRETS:
            for m in rx.finditer(t): found.append(("secret: " + what, where, m.group(0)))
        for m in EMAIL.finditer(t):
            if real_email(m.group(0)): found.append(("email", where, m.group(0)))
        for m in RIGHTS.finditer(t): found.append(("rights", where, t[max(0, m.start() - 60):m.end()]))
        for m in USERS.finditer(t): found.append((HOME_RULE, where, None))
        for label in sl.scan_bytes(t, pats): found.append((label, where, None))
    found = list(dict.fromkeys(found))

    def ok(f):
        txt = "" if f[2] is None else f[2].decode("latin-1")
        return any(r == f[0] and re.search(p, f[1].split("!")[0]) and (f[2] is None and not t or
                   f[2] is not None and re.search(t, txt)) for r, p, t, _ in ALLOW)
    allowed = [f for f in found if ok(f)]
    return [f for f in found if not ok(f)], allowed, n_ocr, FONTS[0]


def shown(f, pats):
    """a finding as printed: never the text a private pattern matches, nor a home folder's name"""
    rule, where, text = f
    if text is None:
        return "  %-28s %s" % (rule, where)
    labels = sl.scan_bytes(text, pats)
    if labels:
        return "  %-28s %s: (matches a private pattern: %s)" % (rule, where, ", ".join(labels))
    return "  %-28s %s: %s" % (rule, where, text.decode("latin-1").replace("\0", "").replace("\n", " ")[:160])


def sync(stage, out):
    """make out hold exactly the files in stage (its .git kept)"""
    out = os.path.abspath(out)
    if out == ROOT or ROOT.startswith(out + os.sep) or out.startswith(ROOT + os.sep):
        sys.exit("--out %s is this repository or around it: refused" % out)
    if not os.path.isdir(os.path.join(out, ".git")):
        if os.path.exists(out) and os.listdir(out): sys.exit("--out %s is a folder this program did not make: refused" % out)
        os.makedirs(out, exist_ok=True)
        subprocess.run(["git", "init", "-q", "-b", "main", out], check=True)
        open(os.path.join(out, ".git", MARK), "w").write("made by elf's tools/public/export.py\n")
    elif not os.path.exists(os.path.join(out, ".git", MARK)):
        sys.exit("--out %s is a git repository this program did not make (no .git/%s): refused" % (out, MARK))
    for name in os.listdir(out):
        if name == ".git": continue
        p = os.path.join(out, name)
        shutil.rmtree(p) if os.path.isdir(p) and not os.path.islink(p) else os.remove(p)
    for name in os.listdir(stage):
        s, d = os.path.join(stage, name), os.path.join(out, name)
        shutil.copytree(s, d, symlinks=True) if os.path.isdir(s) and not os.path.islink(s) else shutil.copy2(s, d, follow_symlinks=False)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--ref", default="HEAD"); ap.add_argument("--out"); ap.add_argument("--commit", metavar="MESSAGE")
    ap.add_argument("--no-ocr", action="store_true", help="skip the text recognition (to try a change; never to publish)")
    a = ap.parse_args()
    pats, src = sl.patterns()
    if not src:
        sys.exit("no private patterns beside this tree (%s): the scan needs them" % " or ".join(sl.PRIV))
    if a.commit and not a.out: sys.exit("--commit needs --out")
    if a.no_ocr and a.out: sys.exit("--no-ocr with --out: a copy to publish needs the OCR")
    sha = subprocess.run(["git", "-C", ROOT, "rev-parse", "--short", a.ref], capture_output=True, text=True, check=True).stdout.strip()
    with tempfile.TemporaryDirectory() as tmp:
        stage = os.path.join(tmp, "System-5")
        found = [(r, w, t.encode()) for r, w, t in tree(a.ref, stage)]
        stripped, stripped_files = strip_homes(stage)
        n = sum(1 for _ in files(stage))
        size = sum(os.path.getsize(os.path.join(stage, f)) for f in files(stage))
        more, allowed, n_ocr, n_fonts = scan(stage, pats, not a.no_ocr)
        found += more
        print("elf %s -> %d files, %.1f MB" % (sha, n, size / 1e6))
        print("private patterns: %d, from %s" % (len(pats) - len(sl.PUBLIC), os.path.relpath(src, os.path.dirname(ROOT))))
        print("scanned: every file, archive member, PDF stream, UTF-16 text and PDF text; OCR: %s" % (
            "%d PDFs and pictures" % n_ocr if not a.no_ocr else "NOT RUN (--no-ocr): not fit to publish"))
        print("embedded fonts' notice records passed for the rights rule only: %d" % n_fonts)
        print("allowed (checked by hand, ALLOW): %d" % len(allowed))
        print("home-folder paths taken out: %d in %d files" % (stripped, stripped_files))
        if found:
            print("FINDINGS: %d" % len(found))
            for f in found[:300]:
                print(shown(f, pats))
            sys.exit(1)
        print("scan: clean")
        if a.out:
            out = sync(stage, a.out)
            subprocess.run(["git", "-C", out, "add", "-A"], check=True)
            st = subprocess.run(["git", "-C", out, "status", "--short"], capture_output=True, text=True).stdout
            print("%s: %d changes staged" % (out, len(st.splitlines())))
            if a.commit and st:
                subprocess.run(["git", "-C", out, "commit", "-q", "-m", a.commit], check=True)
                print(subprocess.run(["git", "-C", out, "log", "--oneline", "-1"], capture_output=True, text=True).stdout.strip())


if __name__ == "__main__":
    main()
