"""Generate index.html (Terms and Conditions) from the docx.

Usage: python3 tools/build_terms.py "<path to docx>" tools/terms-template.html index.html
"""
import html
import re
import sys
import zipfile
from xml.etree import ElementTree as ET

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
docx, template, out = sys.argv[1:4]

root = ET.fromstring(zipfile.ZipFile(docx).read("word/document.xml"))
paras = []
for p in root.iter(W + "p"):
    st = p.find(f"{W}pPr/{W}pStyle")
    style = st.get(W + "val") if st is not None else ""
    is_list = p.find(f"{W}pPr/{W}numPr") is not None
    parts = []
    for r in p.iter(W + "r"):
        t = "".join(x.text or "" for x in r.iter(W + "t"))
        if not t:
            continue
        bold = r.find(f"{W}rPr/{W}b") is not None and t.strip()
        e = html.escape(t, quote=False)
        parts.append(f"<strong>{e}</strong>" if bold else e)
    text = "".join(parts).strip()
    if text:
        paras.append((style, is_list, text))


def ph(s):
    """Highlight [placeholders] that must be filled in before publishing."""
    s = s.replace("</strong><strong>", "")
    return re.sub(r"\[([^\]]+)\]", r'<span class="ph">[\1]</span>', s)


# Split into languages on the Heading1 "Монгол" / "English" markers.
langs, cur = {}, None
for style, is_list, text in paras:
    if style == "Heading1" and text in ("Монгол", "English"):
        cur = "mn" if text == "Монгол" else "en"
        langs[cur] = []
        continue
    if cur:
        langs[cur].append((style, is_list, text))


# ---- Content edits applied on top of the docx text -------------------------
# Price sharing is not built yet: drop every part of the Terms that describes it.
DROP_SECTIONS = ("Үнийн мэдээлэл хуваалцах", "Shared price information")
DROP_ITEMS = ("[үнэ хуваалцах боломж нэвтэрсний дараа:]", "[once price sharing exists:]")
TEXT_EDITS = [
    (r"\s*\[Үнэ хуваалцах боломж нэвтэрсний дараа:\].*?лавлагаа болгон харуулна\.", ""),
    (r"\s*\[Once price sharing exists:\].*?for reference only\.", ""),
    (r"хэрэглэгчийн эрх, үнэ хуваалцах зэрэг", "хэрэглэгчийн эрх зэрэг"),
    (r"when we add accounts, price sharing or other features", "when we add accounts or other features"),
    # The App does not show its app-instance ID, so users cannot quote it.
    (r"^Таны app-instance ID-тай холбогдох статистикийн мэдээллийг устгуулахыг хүсвэл (.*)-ээр бидэнд хандана уу\.$",
     r"Статистикийн мэдээллийн талаар асуух, устгуулах хүсэлт гаргах бол \1-ээр бидэнд хандана уу. Ийм хүсэлтийг хэрхэн шийдвэрлэхийг Нууцлалын бодлогод тайлбарласан."),
    (r"^You can ask us to delete analytics data linked to your app-instance identifier by contacting us at (.*)\.$",
     r"To ask about or request deletion of analytics data, contact us at \1. Our Privacy Policy explains how we handle these requests."),
]


# Android build declares the AD_ID permission (Play Console Advertising ID = yes):
# list the advertising ID after the last item of the analytics list.
AD_ID_ITEMS = {
    "далдалсан IP хаягаас тодорхойлсон ойролцоо байршил (улс, хотын түвшинд).":
        "Android төхөөрөмж дээр, таны тохиргоо зөвшөөрсөн тохиолдолд Google-ийн зар сурталчилгааны "
        "таних дугаар (Advertising ID). Үүнийг зөвхөн статистикийн зорилгоор ашиглах бөгөөд та "
        "төхөөрөмжийнхөө тохиргооноос хэдийд ч шинэчлэх, устгах боломжтой.",
    "approximate location (country/city level) derived from a masked IP address.":
        "on Android, if your device settings allow it, the Google Advertising ID. It is used for "
        "analytics only, and you can reset or delete it at any time in your device settings.",
}


def apply_edits(items):
    out, dropping, n = [], False, 0
    for style, is_list, text in items:
        if style == "Heading2":
            dropping = any(t in text for t in DROP_SECTIONS)
            if dropping:
                continue
            m = re.match(r"^\d+\.\s*(.*)$", text)
            if m:  # renumber the sections that are left
                n += 1
                text = f"{n}. {m.group(1)}"
        if dropping:
            continue
        if is_list and text.startswith(DROP_ITEMS):
            continue
        for pattern, repl in TEXT_EDITS:
            text = re.sub(pattern, repl, text)
        if is_list and text in AD_ID_ITEMS:
            out.append((style, is_list, text[:-1] + ";"))
            out.append((style, is_list, AD_ID_ITEMS[text]))
            continue
        out.append((style, is_list, text))
    return out


def render(lang, items):
    toc, body = [], []
    note, dates = "", ""
    in_section = in_list = skip = False

    def close_list():
        nonlocal in_list
        if in_list:
            body.append("</ul>")
            in_list = False

    for style, is_list, text in items:
        if style == "Heading1":
            continue  # page title is in the hero
        if re.match(r"^\w{3} \d{1,2}, \d{4} · @", text):
            continue  # doc byline
        if style == "Quote":
            note = ph(text)
            continue
        if not in_section and ("Хүчин төгөлдөр" in text or "Effective date" in text):
            dates = ph(text)
            continue
        if style == "Heading2":
            close_list()
            if in_section:
                body.append("</section>")
            m = re.match(r"^(\d+)\.\s*(.*)$", text)
            if not m:  # "Implementation checklist" — internal, not published
                skip = True
                in_section = False
                continue
            skip = False
            num, title = m.groups()
            sid = f"{lang}-{num}"
            toc.append(f'<li><a href="#{sid}">{title}</a></li>')
            body.append(f'<section id="{sid}">\n<h2><span class="num">{num}</span> {title}</h2>')
            in_section = True
            continue
        if skip:
            continue
        if is_list:
            if not in_list:
                body.append("<ul>")
                in_list = True
            body.append(f"<li>{ph(text)}</li>")
        else:
            close_list()
            body.append(f"<p>{ph(text)}</p>")
    close_list()
    if in_section:
        body.append("</section>")
    return "\n".join(toc), "\n".join(body), note, dates


tpl = open(template, encoding="utf-8").read()
for lang in ("mn", "en"):
    toc, body, note, dates = render(lang, apply_edits(langs[lang]))
    # Split "Effective date ... Last updated ..." onto a separator
    dates = re.sub(r"\s+(<strong>(Сүүлд|Last))", r" · \1", dates)
    tpl = (tpl.replace(f"{{{{TOC_{lang}}}}}", toc)
              .replace(f"{{{{BODY_{lang}}}}}", body)
              .replace(f"{{{{NOTE_{lang}}}}}", note)
              .replace(f"{{{{DATES_{lang}}}}}", dates))
# The Privacy Policy now lives on this site: link it instead of showing a placeholder.
tpl = tpl.replace('Нууцлалын бодлого <span class="ph">[холбоос]</span>',
                  '<a href="privacy/" data-keep-lang>Нууцлалын бодлого</a>')
tpl = tpl.replace('Privacy Policy at <span class="ph">[privacy policy URL]</span>',
                  '<a href="privacy/" data-keep-lang>Privacy Policy</a>')
assert "{{" not in tpl, "unfilled template slot"
open(out, "w", encoding="utf-8").write(tpl)
print("ok", {k: len(v) for k, v in langs.items()})
