"""Print-ready output: one HTML file (US Letter or A4, one puzzle per page,
answer key at the end; open it and Print / Save as PDF) or one SVG per page."""
from html import escape

LETTER = (816, 1056)  # CSS px at 96 dpi (8.5 x 11 in)


def ws_svg(p, title, answers=False, w=816, h=1056):
    """SVG page for a word search. Large bold letters, word list below."""
    n = p["size"]
    cell = min(44, (w - 120) // n)
    gw = cell * n
    x0, y0 = (w - gw) / 2, 120
    hit = set()
    if answers:
        for word, (r, c, dr, dc) in p["pos"].items():
            for i in range(len(word)):
                hit.add((r + dr * i, c + dc * i))
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" font-family="Helvetica, Arial, sans-serif">' % (w, h, w, h),
         '<rect width="100%%" height="100%%" fill="#fff"/>',
         '<text x="%d" y="70" font-size="40" font-weight="bold" text-anchor="middle">%s</text>' % (w // 2, escape(title + (" - ANSWERS" if answers else "")))]
    for r in range(n):
        for c in range(n):
            x, y = x0 + c * cell, y0 + r * cell
            if (r, c) in hit:
                o.append('<rect x="%g" y="%g" width="%d" height="%d" fill="#ddd"/>' % (x, y, cell, cell))
            o.append('<text x="%g" y="%g" font-size="%d" font-weight="bold" text-anchor="middle">%s</text>'
                     % (x + cell / 2, y + cell * 0.72, int(cell * 0.68), p["grid"][r][c]))
    o.append('<rect x="%g" y="%g" width="%d" height="%d" fill="none" stroke="#000" stroke-width="3"/>' % (x0, y0, gw, gw))
    ws = sorted(p["words"])
    cols = 3
    per = -(-len(ws) // cols)
    ly = y0 + gw + 50
    for i, word in enumerate(ws):
        o.append('<text x="%g" y="%g" font-size="26" font-weight="bold">%s</text>'
                 % (x0 + (i // per) * (gw / cols), ly + (i % per) * 36, word))
    o.append("</svg>")
    return "\n".join(o)


def su_svg(p, title, answers=False, w=816, h=1056):
    cell = 74
    gw = cell * 9
    x0, y0 = (w - gw) / 2, 140
    grid = p["solution"] if answers else p["puzzle"]
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" font-family="Helvetica, Arial, sans-serif">' % (w, h, w, h),
         '<rect width="100%%" height="100%%" fill="#fff"/>',
         '<text x="%d" y="80" font-size="40" font-weight="bold" text-anchor="middle">%s</text>' % (w // 2, escape(title + (" - ANSWERS" if answers else "")))]
    for i in range(10):
        t = 5 if i % 3 == 0 else 1.2
        o.append('<line x1="%g" y1="%g" x2="%g" y2="%g" stroke="#000" stroke-width="%g"/>' % (x0 + i * cell, y0, x0 + i * cell, y0 + gw, t))
        o.append('<line x1="%g" y1="%g" x2="%g" y2="%g" stroke="#000" stroke-width="%g"/>' % (x0, y0 + i * cell, x0 + gw, y0 + i * cell, t))
    for i, v in enumerate(grid):
        if v:
            given = p["puzzle"][i] != 0
            fill = "#000" if (given or not answers) else "#555"
            o.append('<text x="%g" y="%g" font-size="50" font-weight="bold" fill="%s" text-anchor="middle">%d</text>'
                     % (x0 + (i % 9) * cell + cell / 2, y0 + (i // 9) * cell + cell * 0.72, fill, v))
    o.append("</svg>")
    return "\n".join(o)


def html_book(pages, title, paper="letter"):
    """pages: list of SVG strings. Each is one printed page."""
    size = "8.5in 11in" if paper == "letter" else "210mm 297mm"
    body = "\n".join('<section class="pg">%s</section>' % s for s in pages)
    return ("<!doctype html><html lang=\"en\"><head><meta charset=\"utf-8\"><title>%s</title>"
            "<style>@page{size:%s;margin:0}body{margin:0;background:#fff}"
            ".pg{page-break-after:always;break-after:page;display:flex;justify-content:center}"
            ".pg svg{width:100%%;height:auto;max-height:100vh}"
            "@media screen{.pg{border-bottom:1px solid #ccc}}</style></head><body>\n%s\n</body></html>\n"
            % (escape(title), size, body))
