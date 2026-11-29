#!/usr/bin/env python3
# Author: Claude (Anthropic) for Ken Rother's System-5 project, 2026-11-29
"""Tests of the public export's scan (export.py, scanlib.py): each plants what the scan must find in a tree of its
own and runs the scan over it. Every planted pattern is made up here (an example.com address, a marker given as a
private pattern from a temporary file): nothing private is in this file.

    python3 tools/public/test_export.py            (seconds with swift's cache warm; the first run compiles the PDF reader and the OCR)

The plants of the first six were missed by the scan before 2026-11-29 (export.py of elf fec9498), which read no
UTF-16, no zip inside a zip, no PDF stream's UTF-16, no private patterns and no picture's pixels."""
import gzip, io, os, shutil, stat, struct, subprocess, sys, tarfile, tempfile, unittest, zipfile, zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import export as ex                                             # noqa: E402
import scanlib as sl                                            # noqa: E402

ADDR = "zq.planted" + "@" + "example.com"          # spelt in parts: this file must not match itself
MARK = "zqxw-planted-marker"
RIGHTS = "All right" + "s reserved"


def pats():
    """the public patterns and one made-up private one, read from a temporary file as the real ones are"""
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f:
        f.write("# test\nplanted marker\t%s\t%s\n" % (MARK, MARK))
    try:
        p, src = sl.patterns([f.name])
        assert src
        return p
    finally:
        os.remove(f.name)


def pdf(*streams):
    """a small PDF whose objects are the given byte strings, each a Flate stream"""
    out = [b"%PDF-1.4\n"]
    for i, s in enumerate(streams, 1):
        z = zlib.compress(s)
        out.append(b"%d 0 obj\n<< /Length %d /Filter /FlateDecode >>\nstream\n" % (i, len(z)) + z + b"\nendstream\nendobj\n")
    out.append(b"trailer\n<< >>\n%%EOF\n")
    return b"".join(out)


def font(records):
    """a TrueType font program with a name table only: records = [(name ID, text)], each in UTF-16BE (Windows)"""
    strings, recs, off = b"", b"", 0
    for nid, text in records:
        s = text.encode("utf-16-be")
        recs += struct.pack(">HHHHHH", 3, 1, 0x409, nid, len(s), off)
        strings += s; off += len(s)
    name = struct.pack(">HHH", 0, len(records), 6 + 12 * len(records)) + recs + strings
    return struct.pack(">IHHHH", 0x00010000, 1, 16, 0, 0) + struct.pack(">4sIII", b"name", 0, 28, len(name)) + name


def zipped(members):
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w", zipfile.ZIP_DEFLATED) as z:
        for n, d in members.items():
            z.writestr(n, d)
    return b.getvalue()


def png_with_text(text):
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new("RGB", (1400, 160), "white")
    ImageDraw.Draw(im).text((30, 40), text, fill="black", font=ImageFont.load_default(size=56))
    b = io.BytesIO(); im.save(b, "PNG"); return b.getvalue()




def plant(stage, rel, data):
    p = os.path.join(stage, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "wb") as f:
        f.write(data)


def run(files, ocr=False):
    """-> (findings, allowed, OCR files read, font records passed) of a tree holding files {path: bytes}"""
    with tempfile.TemporaryDirectory() as t:
        for rel, data in files.items():
            plant(t, rel, data)
        return ex.scan(t, pats(), ocr)


def rules_at(found, path):
    return {f[0] for f in found if f[1].split("!")[0] == path}


class NewReaders(unittest.TestCase):
    """the six plants of 2026-11-29: each must be found (the scan before that missed every one)"""

    def test_utf16_little_end(self):
        found = run({"notes/utf16le.txt": ("contact %s" % ADDR).encode("utf-16-le")})[0]
        self.assertIn("email", rules_at(found, "notes/utf16le.txt"))

    def test_utf16_big_end_private_pattern(self):
        found = run({"notes/utf16be.dat": ("%s, planted" % MARK).encode("utf-16-be")})[0]
        self.assertIn("planted marker", rules_at(found, "notes/utf16be.dat"))

    def test_utf16_in_a_zip_member(self):
        found = run({"fab/order.zip": zipped({"meta.xml": ("%s %s" % (RIGHTS, ADDR)).encode("utf-16-le")})})[0]
        self.assertTrue({"email", "rights"} <= rules_at(found, "fab/order.zip"))

    def test_a_zip_inside_a_zip(self):
        inner = zipped({"readme.txt": ("mail %s" % ADDR).encode()})
        found = run({"fab/nested.zip": zipped({"gerbers.zip": inner})})[0]
        self.assertIn("email", rules_at(found, "fab/nested.zip"))

    def test_utf16_in_a_pdf_stream(self):
        found = run({"docs/streams.pdf": pdf(b"BT /F1 9 Tf ET", ("%s" % MARK).encode("utf-16-be"))})[0]
        self.assertIn("planted marker", rules_at(found, "docs/streams.pdf"))

    def test_text_in_a_picture_by_ocr(self):
        found, _, n, _ = run({"media/screen.png": png_with_text("mail: " + ADDR)}, ocr=True)
        self.assertEqual(n, 1)
        self.assertIn(("email", "media/screen.png!ocr"), {(f[0], f[1]) for f in found})

    def test_no_ocr_no_finding_in_the_picture(self):
        """the control: the PNG's metadata and bytes hold no address; only the OCR reads it"""
        found = run({"media/screen.png": png_with_text("mail: " + ADDR)}, ocr=False)[0]
        self.assertNotIn("email", rules_at(found, "media/screen.png"))


class FontNotices(unittest.TestCase):
    """an embedded font's copyright, trademark and licence records pass the rights rule, and nothing else does"""

    def test_a_fonts_copyright_record_passes_the_rights_rule(self):
        f = font([(0, "Copyright 1981 Some Foundry. " + RIGHTS + "."), (1, "Planted Sans")])
        found, _, _, n = run({"docs/manual.pdf": pdf(f)})
        self.assertEqual(n, 1)
        self.assertNotIn("rights", rules_at(found, "docs/manual.pdf"))

    def test_other_rules_still_read_the_record(self):
        f = font([(0, "Copyright Some Foundry, write to " + ADDR + " "), (13, "licence " + MARK)])
        found = run({"docs/manual.pdf": pdf(f)})[0]
        self.assertTrue({"email", "planted marker"} <= rules_at(found, "docs/manual.pdf"))

    def test_rights_in_another_name_record_is_found(self):
        f = font([(0, "Copyright Some Foundry"), (1, RIGHTS)])
        found = run({"docs/manual.pdf": pdf(f)})[0]
        self.assertIn("rights", rules_at(found, "docs/manual.pdf"))

    def test_rights_elsewhere_in_the_pdf_is_found(self):
        f = font([(0, "Copyright Some Foundry. " + RIGHTS)])
        found = run({"docs/manual.pdf": pdf(f, ("Confidentia" + "l: " + RIGHTS).encode("utf-16-be"))})[0]
        self.assertIn("rights", rules_at(found, "docs/manual.pdf"))

    def test_not_a_font_is_not_parsed_as_one(self):
        self.assertEqual(sl.font_notices(b"\x00\x01\x00\x00" + b"\xff" * 40), [])
        self.assertEqual(sl.font_notices(RIGHTS.encode("utf-16-be")), [])


HOME = "/" + "Users/zqplanted/notes"                     # a made-up home folder, spelt in parts as the address is


def real_pdf(text):
    """a PDF a reader opens, its one line of text in a hex string: the bytes never hold the text, only the reader shows it"""
    content = b"BT /F1 14 Tf 40 700 Td <" + text.encode("latin-1").hex().encode() + b"> Tj ET"
    objs = [b"<< /Type /Catalog /Pages 2 0 R >>", b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
            b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>",
            b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
            b"<< /Length %d >>\nstream\n" % len(content) + content + b"\nendstream"]
    out, offs = bytearray(b"%PDF-1.4\n"), []
    for i, o in enumerate(objs, 1):
        offs.append(len(out)); out += b"%d 0 obj\n" % i + o + b"\nendobj\n"
    x = len(out)
    out += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objs) + 1) + b"".join(b"%010d 00000 n \n" % o for o in offs)
    out += b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (len(objs) + 1, x)
    return bytes(out)


def png_meta(text=None, xmp=None):
    from PIL import Image, PngImagePlugin
    info = PngImagePlugin.PngInfo()
    if text: info.add_text("Comment", text)
    if xmp: info.add_itxt("XML:com.adobe.xmp", xmp)
    b = io.BytesIO(); Image.new("RGB", (8, 8), "white").save(b, "PNG", pnginfo=info); return b.getvalue()


def jpeg_camera():
    from PIL import Image
    e = Image.Exif(); e[271] = "PlantedCam"; e[272] = "Model Z"; e[306] = "2004:07:17 23:21:51"
    b = io.BytesIO(); Image.new("RGB", (8, 8), "white").save(b, "JPEG", exif=e.tobytes()); return b.getvalue()


def stub_swift(folder, vision_fails=False):
    """a 'swift' on PATH: either it fails outright, or it writes a text for each file unless the script is the OCR's"""
    p = os.path.join(folder, "swift")
    with open(p, "w") as f:
        if not vision_fails:
            f.write("#!/bin/sh\nexit 1\n")
        else:
            f.write("#!/bin/sh\ngrep -q 'import Vision' \"$1\" && exit 1\ni=0\nwhile IFS= read -r l || [ -n \"$l\" ]; do : > \"$2/$i.txt\"; i=$((i+1)); done < \"$3\"\n")
    os.chmod(p, os.stat(p).st_mode | stat.S_IXUSR)


class Guards(unittest.TestCase):
    """swift runs but reads nothing (a licence not accepted, a broken SDK): the scan must stop, not say clean"""

    def with_stub(self, vision_fails, files, ocr):
        with tempfile.TemporaryDirectory() as d:
            stub_swift(d, vision_fails)
            old = os.environ["PATH"]; os.environ["PATH"] = d + os.pathsep + old
            try:
                return run(files, ocr)
            finally:
                os.environ["PATH"] = old

    def test_no_pdf_text_stops_the_scan(self):
        with self.assertRaises(SystemExit) as c:
            self.with_stub(False, {"docs/a.pdf": real_pdf("hello")}, False)
        self.assertIn("PDFs' text", str(c.exception.code))

    def test_no_ocr_stops_the_scan(self):
        with self.assertRaises(SystemExit) as c:
            self.with_stub(True, {"docs/a.pdf": real_pdf("hello"), "media/a.png": png_with_text("hello")}, True)
        self.assertIn("OCR read", str(c.exception.code))

    def test_the_same_stub_without_ocr_goes_on(self):
        """the control: the stub reads the PDFs, and without OCR nothing else is asked of it"""
        self.with_stub(True, {"docs/a.pdf": real_pdf("hello")}, False)


class ShownText(unittest.TestCase):
    """the private patterns and the home rule over the text a reader shows and the text the OCR reads"""

    def test_pdf_reader_text(self):
        found = run({"docs/a.pdf": real_pdf("note %s at %s" % (MARK, HOME))})[0]
        where = {(f[0], f[1]) for f in found}
        self.assertIn(("planted marker", "docs/a.pdf!text"), where)
        self.assertIn((ex.HOME_RULE, "docs/a.pdf!text"), where)
        self.assertFalse([f for f in found if f[1] in ("docs/a.pdf", "docs/a.pdf!streams")])   # not in the bytes

    def test_ocr_text(self):
        found = run({"media/screen.png": png_with_text("%s %s" % (MARK, HOME))}, ocr=True)[0]
        where = {(f[0], f[1]) for f in found}
        self.assertIn(("planted marker", "media/screen.png!ocr"), where)
        self.assertIn((ex.HOME_RULE, "media/screen.png!ocr"), where)


class PictureMetadata(unittest.TestCase):
    def test_a_camera_in_exif(self):
        found = run({"media/photo.jpg": jpeg_camera()})[0]
        self.assertIn("picture metadata", rules_at(found, "media/photo.jpg"))

    def test_a_date_in_xmp(self):
        x = '<x:xmpmeta xmlns:x="adobe:ns:meta/"><rdf:RDF><rdf:Description xmp:CreateDate="2004-07-17T23:21:51"/></rdf:RDF></x:xmpmeta>'
        found = run({"media/x.png": png_meta(xmp=x)})[0]
        self.assertIn("picture metadata", rules_at(found, "media/x.png"))

    def test_a_private_pattern_in_a_pictures_text(self):
        found = run({"media/t.png": png_meta(text="by " + MARK)})[0]
        self.assertIn(("planted marker", "media/t.png!metadata"), {(f[0], f[1]) for f in found})


class Archives(unittest.TestCase):
    def test_a_gz(self):
        found = run({"fab/notes.txt.gz": gzip.compress(("mail " + ADDR + " ").encode())})[0]
        self.assertIn("email", rules_at(found, "fab/notes.txt.gz"))

    def test_a_tgz(self):
        b = io.BytesIO()
        with tarfile.open(fileobj=b, mode="w:gz") as t:
            d = ("by " + MARK).encode(); i = tarfile.TarInfo("readme.txt"); i.size = len(d); t.addfile(i, io.BytesIO(d))
        found = run({"fab/old.tgz": b.getvalue()})[0]
        self.assertIn("planted marker", rules_at(found, "fab/old.tgz"))

    def test_a_picture_inside_a_zip_metadata(self):
        found = run({"fab/pics.zip": zipped({"p.png": png_meta(text="mail " + ADDR + " ")})})[0]
        self.assertIn(("email", "fab/pics.zip!p.png!metadata"), {(f[0], f[1]) for f in found})

    def test_a_picture_inside_a_zip_ocr(self):
        found, _, n, _ = run({"fab/pics.zip": zipped({"s.png": png_with_text("mail: " + ADDR)})}, ocr=True)
        self.assertEqual(n, 1)
        self.assertIn(("email", "fab/pics.zip!s.png!ocr"), {(f[0], f[1]) for f in found})


class Refusal(unittest.TestCase):
    def test_no_patterns_file_no_scan(self):
        old, argv = sl.PRIV, sys.argv
        sl.PRIV = ["/nonexistent/privacy-patterns.txt"]; sys.argv = ["export.py", "--no-ocr"]
        try:
            with self.assertRaises(SystemExit) as c:
                ex.main()
            self.assertIn("private patterns", str(c.exception.code))
        finally:
            sl.PRIV, sys.argv = old, argv


class MalformedFonts(unittest.TestCase):
    """a font whose name table does not add up is scanned whole: nothing in it is passed"""

    def test_a_notice_overlapping_another_record(self):
        txt = ("Planted Sans " + RIGHTS).encode("utf-16-be")
        k = len("Planted Sans ".encode("utf-16-be"))
        recs = struct.pack(">HHHHHH", 3, 1, 0x409, 1, len(txt), 0) + struct.pack(">HHHHHH", 3, 1, 0x409, 0, len(txt) - k, k)
        name = struct.pack(">HHH", 0, 2, 6 + 24) + recs + txt
        f = struct.pack(">IHHHH", 0x00010000, 1, 16, 0, 0) + struct.pack(">4sIII", b"name", 0, 28, len(name)) + name
        self.assertEqual(sl.font_notices(f), [])
        self.assertIn("rights", rules_at(run({"docs/m.pdf": pdf(f)})[0], "docs/m.pdf"))

    def test_a_name_table_running_into_another_table(self):
        strings = "Copyright Some Foundry".encode("utf-16-be"); hidden = RIGHTS.encode("utf-16-be")
        head = 12 + 32
        real = 6 + 12 + len(strings)
        recs = struct.pack(">HHHHHH", 3, 1, 0x409, 0, len(hidden), len(strings))   # points past the strings, into glyf
        name = struct.pack(">HHH", 0, 1, 18) + recs + strings
        f = (struct.pack(">IHHHH", 0x00010000, 2, 32, 1, 0) + struct.pack(">4sIII", b"name", 0, head, real + len(hidden))
             + struct.pack(">4sIII", b"glyf", 0, head + real, len(hidden)) + name + hidden)
        self.assertEqual(sl.font_notices(f), [])
        self.assertIn("rights", rules_at(run({"docs/m.pdf": pdf(f)})[0], "docs/m.pdf"))


class Reporting(unittest.TestCase):
    def test_a_finding_shows_its_start(self):
        line = ex.shown(("picture metadata", "a.jpg", b"Make OLYMPUS, Model C3000Z, " + b"DateTime 2004:07:17 " * 10), pats())
        self.assertIn("Make OLYMPUS, Model C3000Z", line)

    def test_a_home_path_is_reported_once(self):
        found = run({"notes.txt": (HOME + "\n").encode()})[0]
        self.assertEqual([f[0] for f in found if f[1] == "notes.txt"], [ex.HOME_RULE])

    def test_a_private_pattern_is_never_printed(self):
        p = pats()
        line = ex.shown(("email", "x.txt", ("%s %s" % (MARK, ADDR)).encode()), p)
        self.assertNotIn(MARK, line)
        self.assertIn("matches a private pattern: planted marker", line)
        self.assertEqual(ex.shown(("planted marker", "y.dat", None), p).split(), ["planted", "marker", "y.dat"])

    def test_a_generic_users_path_passes(self):
        found = run({"BACKLOG.md": b"a path such as /Users/.../Developer/elf\n"})[0]
        self.assertNotIn("home folder path", rules_at(found, "BACKLOG.md"))


if __name__ == "__main__":
    unittest.main()
