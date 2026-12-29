"""Rebuild the sharing images from the existing workbook text.

Usage: python tools/build_cards.py /path/to/fonts
Requires Python 3.9+, beautifulsoup4, reportlab, fonttools, segno, pdftoppm.
Use IBM Plex Sans 400/600 and Noto Sans SC/TC 450 in static TTF form.
"""

import subprocess
import sys
from itertools import groupby
from pathlib import Path
from tempfile import TemporaryDirectory

import segno
from bs4 import BeautifulSoup
from fontTools.ttLib import TTFont as Font
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

OUT = Path(__file__).resolve().parents[1] / "docs"
FONTS = ("IBM400", "IBM600", "SC450", "TC450")
COLORS = {
    "A": ("#006747", "#E6F3EB"),
    "B": ("#134F75", "#E5EFF6"),
    "C": ("#914017", "#FCEDE1"),
    "D": ("#714336", "#F4EBE6"),
}
INK = "#102D24"
MUTED = "#405F53"


def render(pdf, doc, maps):
    unit = doc.body["class"][0][-1]
    accent, pale = COLORS[unit]
    example = doc.select_one("#model")
    title = doc.h1.get_text(strip=True)
    if example:
        number = doc.select_one(".unit span").get_text(strip=True)
        phrase = example.get_text()
        mode = doc.select_one(".method").get_text(strip=True)
        gloss = doc.select_one(".gloss").get_text(strip=True)
        language = "TC450" if example["lang"] == "zh-Hant" else "SC450"
    else:
        number = "20 worksheets"
        phrase = "你好。今天想練什麼？"
        mode = "Pinyin   /   Zhuyin   /   Cangjie"
        gloss = "Choose one skill. Try a short line. Check your answer."
        language = "TC450"

    def write(value, x, y, size, bold=False, color=INK, max_width=1060):
        def face(c):
            return next(
                f
                for f in (FONTS[int(bold)], language, "SC450", "TC450")
                if ord(c) in maps[f]
            )

        runs = [(font, "".join(run)) for font, run in groupby(value, key=face)]
        width = sum(pdfmetrics.stringWidth(s, f, size) for f, s in runs)
        size *= min(1, max_width / width)
        pdf.setFillColor(HexColor(color))
        for font, s in runs:
            pdf.setFont(font, size)
            pdf.drawString(x, 630 - y, s)
            x += pdfmetrics.stringWidth(s, font, size)

    def box(x, y, w, h, fill):
        pdf.setFillColor(HexColor(fill))
        pdf.rect(x, 630 - y - h, w, h, stroke=0, fill=1)

    box(0, 0, 1200, 630, "#FAFBF8")
    for x, y, c in (
        (0, 0, INK),
        (23, -3, "#C85A23"),
        (0, 23, "#5A9482"),
        (23, 23, accent),
    ):
        box(70 + x, 50 + y, 19, 19, c)
    write("TypeMosaic", 129, 84, 34, True)
    write(number, 908, 84, 28, True, accent, 225)
    box(70, 126, 1060, 2, "#CADBD3")
    write(mode.upper(), 70, 193, 27, True, accent)
    write(title, 67, 280, 70, True)
    box(70, 337, 1060, 156, pale)
    box(70, 337, 8, 156, accent)
    write(phrase, 106, 442, 82, False, INK, 984)
    write(gloss, 70, 565, 35, False, MUTED)
    pdf.showPage()


def build(font_dir):
    out = OUT / "media"
    out.mkdir(exist_ok=True)
    maps = {}
    for name in FONTS:
        file = font_dir / (name + ".ttf")
        pdfmetrics.registerFont(TTFont(name, str(file)))
        maps[name] = Font(file).getBestCmap()
    for html in sorted(OUT.glob("*.html")):
        doc = BeautifulSoup(html.read_text(encoding="utf-8"), "html.parser")
        url = doc.select_one('link[rel="canonical"]')["href"]
        segno.make_qr(url, error="m").save(
            str(out / (html.stem + "-qr.png")), border=4, scale=10
        )
        with TemporaryDirectory() as tmp:
            file = Path(tmp) / "card.pdf"
            pdf = Canvas(str(file), pagesize=(1200, 630), invariant=1)
            render(pdf, doc, maps)
            pdf.save()
            subprocess.run(
                [
                    "pdftoppm",
                    "-r",
                    "72",
                    "-singlefile",
                    "-png",
                    str(file),
                    str(out / html.stem),
                ],
                check=True,
            )


if __name__ == "__main__":
    build(Path(sys.argv[1]))
