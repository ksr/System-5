#!/usr/bin/env python3
# Author: Claude (Anthropic) for Ken Rother's System-5 project, 2026-11-29
"""tools/public/scanlib.py - the readers and private patterns of the public export's scan (export.py).

Ported from YACC1-D's tools/privacy_check.py (2026-11-29, Ken: "Yes, add them"), so that elf's export scans as
YACC1-D's does: the same readers, the same private patterns, the same way of reporting (a private pattern's label and
the file, never what matched). What it reads, beyond a file's own bytes:
  - UTF-16 text, little or big end (Windows metadata, a font's name table): the zeros dropped, then scanned;
  - every member of a zip and of a zip inside it (.zip and the zip-format documents), of a .rar/.7z/.tar/.tgz
    (bsdtar), of a .gz and of a .Z (gzip), and Keynote's snappy-compressed .iwa parts;
  - each PDF's text as a reader shows it (macOS's PDFKit, through swift);
  - with OCR, the text macOS's Vision recognises in every PDF page and picture (text a PDF draws as shapes, a screen
    in a photo).
The private patterns (a home address, old e-mail addresses, a licence serial, the Macs' login names) are in the
private repository beside this one, because they are themselves the private data: PRIV below, the first file of the
list that exists. The export refuses to run without one.

FONT_NOTICES: the one narrow pass. A PDF that embeds a TrueType or OpenType font carries the font maker's notice in
the font's name table, in UTF-16 (Helvetica Neue's, in every manual PDF): copyright, trademark and licence records
(name IDs 0, 7, 13 and 14). Only those records, only in a font program the parser reads as one, and only for the
"rights" rule are blanked: every other rule still reads them, and every other byte of the stream is read for
"rights" too.
"""
import gzip, io, os, re, shutil, struct, subprocess, tempfile, zipfile, zlib

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
PRIVATE_RESOURCES = os.path.join(os.path.dirname(ROOT), "private-resources")
# elf's own list first; YACC1-D's is the same person's data (Ken's address, old addresses, logins), used until elf has one
PRIV = [os.path.join(PRIVATE_RESOURCES, "elf", "privacy-patterns.txt"),
        os.path.join(PRIVATE_RESOURCES, "YACC1-D", "privacy-patterns.txt")]
U = "Us" + "ers"                       # spelt in two parts, so this file does not match itself
# (?!\.\.\.): "/Users/..." is the generic one elf's documents write, as elf's own USERS rule lets it pass
PUBLIC = [("home folder path", r"(?:^|[^A-Za-z0-9])[A-Za-z]?:?[/\\]" + U + r"[/\\](?!\.\.\.)[A-Za-z0-9_.-]", U.lower() + "/"),
          ("home folder path", r"(?:^|[^A-Za-z0-9])[A-Za-z]?:?[/\\]" + U + r"[/\\](?!\.\.\.)[A-Za-z0-9_.-]", U.lower() + "\\"),
          ("home folder path", r"(?:^|[^A-Za-z0-9.])/home/(?!(?:user|username|you|yourname|name|me|runner|ubuntu|pi)/)"
           r"[A-Za-z0-9_.-]+/", "/home/"),
          ("/private/tmp path", "/priv" + "ate/tmp/", "/priv" + "ate/tmp/")]
ZIPS = (".zip", ".xlsx", ".docx", ".pptx", ".key", ".numbers", ".pages", ".odt", ".ods", ".jar")
TARS = (".rar", ".7z", ".tar", ".tgz", ".tar.gz")
PICTURES = (".pdf", ".jpg", ".jpeg", ".png", ".gif", ".tif", ".tiff", ".bmp", ".heic")


def patterns(files=None):
    """-> ([(label, compiled bytes regex, lower-case text the match holds)], the private file read or None)"""
    pats = list(PUBLIC)
    src = next((p for p in (files if files is not None else PRIV) if os.path.isfile(p)), None)
    if src:
        with open(src, encoding="utf-8") as f:
            for line in f:
                line = line.rstrip("\n")
                if line and not line.startswith("#") and line.count("\t") == 2:
                    pats.append(tuple(line.split("\t")))
    return [(label, re.compile(rx.encode(), re.I), hint.lower().encode()) for label, rx, hint in pats], src


def scan_bytes(data, pats):
    """the labels of the patterns in data, and in its UTF-16 text (little or big end) with the zeros dropped"""
    low = data.lower()                 # the plain-text test first: a regex over a big file takes long, this not
    hits = {label for label, rx, hint in pats if hint in low and rx.search(data)}
    if b"\0" in data:
        if any(h.decode("latin-1").encode("utf-16-le") in low or h.decode("latin-1").encode("utf-16-be") in low
               for _, _, h in pats):
            plain = data.replace(b"\0", b"")
            lowp = plain.lower()
            hits |= {label for label, rx, hint in pats if hint in lowp and rx.search(plain)}
    return sorted(hits)


# ---- the readers ------------------------------------------------------------------------------------------------

def snappy(b):
    """a raw snappy block, decompressed (Keynote's .iwa parts)"""
    n, shift, pos = 0, 0, 0
    while True:
        c = b[pos]; pos += 1; n |= (c & 0x7F) << shift; shift += 7
        if c < 0x80: break
    out = bytearray()
    while pos < len(b):
        tag = b[pos]; t = tag & 3
        if t == 0:
            ln = (tag >> 2) + 1; pos += 1
            if ln > 60:
                k = ln - 60; ln = int.from_bytes(b[pos:pos + k], "little") + 1; pos += k
            out += b[pos:pos + ln]; pos += ln; continue
        if t == 1:
            ln = ((tag >> 2) & 7) + 4; off = ((tag >> 5) << 8) | b[pos + 1]; pos += 2
        elif t == 2:
            ln = (tag >> 2) + 1; off = int.from_bytes(b[pos + 1:pos + 3], "little"); pos += 3
        else:
            ln = (tag >> 2) + 1; off = int.from_bytes(b[pos + 1:pos + 5], "little"); pos += 5
        if off <= 0 or off > len(out): raise ValueError("bad snappy offset")
        for _ in range(ln): out.append(out[-off])
    return bytes(out[:n])


def iwa(data):
    out, pos = [], 0
    while pos + 4 <= len(data) and data[pos] == 0:
        ln = int.from_bytes(data[pos + 1:pos + 4], "little"); out.append(snappy(data[pos + 4:pos + 4 + ln])); pos += 4 + ln
    return b"".join(out)


def unpack(name, data):
    """-> the contents of a compressed member or file, or None if it is not one of the forms read here"""
    n = name.lower()
    try:
        if n.endswith(".iwa"): return iwa(data)
        if n.endswith(".z"):
            return subprocess.run(["gzip", "-dc"], input=data, capture_output=True, timeout=120).stdout
        if n.endswith(".gz") and not n.endswith(".tar.gz"): return gzip.decompress(data)
        if n.endswith(TARS):
            return subprocess.run(["bsdtar", "-xOf", "-"], input=data, capture_output=True, timeout=120).stdout
    except (OSError, ValueError, IndexError, EOFError, subprocess.TimeoutExpired):
        return None
    return None


# ---- embedded fonts' notices --------------------------------------------------------------------------------------

FONT_NOTICE_IDS = {0: "copyright", 7: "trademark", 13: "licence", 14: "licence URL"}


def font_notices(b):
    """-> [(start, end)] of the copyright, trademark and licence records of b's name table, if b is a TrueType or
    OpenType font program (an sfnt) the parser reads; [] for anything else. Nothing is guessed: a font that does not add
    up gives [] and is scanned whole. That is: a table directory or name table past the end; a name table that overlaps
    another table (its declared length running on past its strings); a record outside the name table's string storage;
    or a notice record that overlaps another record's text without being that same text (QA, 2026-11-29: either would
    let a malformed font hide a notice from the rights rule)"""
    if len(b) < 12 or b[:4] not in (b"\x00\x01\x00\x00", b"true", b"OTTO"):
        return []
    try:
        ntab = struct.unpack(">H", b[4:6])[0]
        if not 0 < ntab < 64 or 12 + 16 * ntab > len(b):
            return []
        name, tables = None, []
        for i in range(ntab):
            tag, _, off, ln = struct.unpack(">4sIII", b[12 + 16 * i:28 + 16 * i])
            tables.append((tag, off, ln))
            if tag == b"name":
                name = (off, ln)
        if not name or name[0] + name[1] > len(b) or name[1] < 6:
            return []
        off, ln = name
        if any(t != b"name" and o < off + ln and off < o + l for t, o, l in tables):
            return []                                    # the name table runs into another table
        _, count, store = struct.unpack(">HHH", b[off:off + 6])
        if 6 + 12 * count > store or store > ln:
            return []                                    # the records and the string storage must not overlap
        recs = []
        for i in range(count):
            _, _, _, nid, rlen, roff = struct.unpack(">HHHHHH", b[off + 6 + 12 * i:off + 18 + 12 * i])
            s = off + store + roff
            if s + rlen > off + ln:
                return []                                # a record's text outside the string storage
            recs.append((nid, s, s + rlen))
        out = []
        for nid, s, e in recs:
            if nid not in FONT_NOTICE_IDS or not e > s:
                continue
            if any(n2 not in FONT_NOTICE_IDS and s2 < e and s < e2 and (s2, e2) != (s, e) for n2, s2, e2 in recs):
                return []                                # a notice overlapping another record's text: not a real font
            out.append((s, e))
        return out
    except struct.error:
        return []


def blank(b, spans):
    if not spans:
        return b
    m = bytearray(b)
    for s, e in spans:
        m[s:e] = b" " * (e - s)
    return bytes(m)


def pdf_streams(b):
    """-> (every Flate stream of the PDF inflated and joined, the same with the font notices blanked, how many font
    notice records were blanked)"""
    out, kept, n = [], [], 0
    for m in re.finditer(rb"stream\r?\n", b):
        try:
            s = zlib.decompressobj().decompress(b[m.end():m.end() + 4_000_000])
        except zlib.error:
            continue
        spans = font_notices(s)
        n += len(spans)
        out.append(s); kept.append(blank(s, spans))
    return b"\n".join(out), b"\n".join(kept), n


# ---- what a reader shows, and what Vision reads ------------------------------------------------------------------

PDFTEXT = """import PDFKit
import Foundation
let out = CommandLine.arguments[1]
let files = (try? String(contentsOfFile: CommandLine.arguments[2], encoding: .utf8))?.split(separator: "\\n") ?? []
for (i, f) in files.enumerated() {
    let s = PDFDocument(url: URL(fileURLWithPath: String(f)))?.string ?? ""
    try? s.write(toFile: "\\(out)/\\(i).txt", atomically: false, encoding: .utf8)
}
"""

OCR = """import Foundation
import PDFKit
import Vision
import AppKit
func words(_ img: CGImage) -> String {
    let r = VNRecognizeTextRequest(); r.recognitionLevel = .accurate; r.usesLanguageCorrection = false
    try? VNImageRequestHandler(cgImage: img, options: [:]).perform([r])
    return (r.results ?? []).compactMap { $0.topCandidates(1).first?.string }.joined(separator: " ")
}
let out = CommandLine.arguments[1]
let files = (try? String(contentsOfFile: CommandLine.arguments[2], encoding: .utf8))?.split(separator: "\\n") ?? []
for (i, f) in files.enumerated() {
    var text = ""
    let url = URL(fileURLWithPath: String(f))
    if f.lowercased().hasSuffix(".pdf"), let d = PDFDocument(url: url) {
        for k in 0..<d.pageCount {
            guard let p = d.page(at: k) else { continue }
            let b = p.bounds(for: .mediaBox)
            let im = p.thumbnail(of: NSSize(width: b.width * 2, height: b.height * 2), for: .mediaBox)
            if let c = im.cgImage(forProposedRect: nil, context: nil, hints: nil) { text += words(c) + "\\n" }
        }
    } else if let s = CGImageSourceCreateWithURL(url as CFURL, nil), let c = CGImageSourceCreateImageAtIndex(s, 0, nil) {
        text = words(c)
    }
    try? text.write(toFile: "\\(out)/\\(i).txt", atomically: false, encoding: .utf8)
}
"""


def _swift(script, root, fs, timeout):
    """run a swift script over fs (paths under root); -> {path: its text as bytes}, or None if swift could not run"""
    if not fs:
        return {}
    if not shutil.which("swift"):
        return None
    out = {}
    with tempfile.TemporaryDirectory() as t:
        with open(os.path.join(t, "s.swift"), "w") as fh:
            fh.write(script)
        with open(os.path.join(t, "list"), "w") as fh:
            fh.write("\n".join(os.path.join(root, f) for f in fs))
        try:
            subprocess.run(["swift", os.path.join(t, "s.swift"), t, os.path.join(t, "list")], capture_output=True,
                           timeout=timeout)
        except (OSError, subprocess.TimeoutExpired):
            return None
        for i, f in enumerate(fs):
            p = os.path.join(t, "%d.txt" % i)
            if os.path.exists(p):
                with open(p, "rb") as fh:
                    out[f] = fh.read()
    return out


def pdf_texts(root, files):
    """-> {pdf: the text a reader shows}, or None if it could not be read (no swift)"""
    return _swift(PDFTEXT, root, [f for f in files if f.lower().endswith(".pdf")], 1200)


def ocr_texts(root, files):
    """-> {pdf or picture: the text Vision recognises}, or None if it could not be run (no swift)"""
    return _swift(OCR, root, [f for f in files if f.lower().endswith(PICTURES)], 7200)
