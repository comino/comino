"""Render dark_mode.svg and light_mode.svg: ASCII portrait + neofetch-style info block."""
from html import escape
from PIL import Image, ImageFilter, ImageOps

RAMP = " .`',:;!|ijlJk%KH&M@"
ART_W, ART_H, INFO_W = 46, 24, 58
TITLE = "sven@eliasson"
INFO = [
    ("OS", "macOS, Arch Linux (Omarchy)"),
    ("Host", "Munich, Germany"),
    ("Blog", "https://sveneliasson.de"),
    ("Focus", "Time Series & AI Agents"),
    ("Tools", "Claude Code, Codex, DuckDB"),
    None,
    ("Languages.Programming", "Python, TypeScript, Rust, SQL"),
    ("Languages.Real", "German, English"),
    None,
    ("Research", "AI time-series forecasting"),
    ("Projects", "time-blast, benchy-mcp, MQCP"),
    ("Projects.OSS", "ClickHouse, LibreChessVR"),
    None,
    ("Hardware", "Mac mini M4, Linux build box"),
    ("Hardware.Home", "Home Assistant, Kobra 3D printer"),
    "Contact",
    ("Email.Personal", "sven.eliasson@gmail.com"),
    ("Email.Consulting", "mail@sveneliasson.de"),
]
THEMES = {
    "dark": dict(bg="#161b22", text="#c9d1d9", key="#ffa657", value="#a5d6ff", dots="#616e7f", dense_is_bright=True),
    "light": dict(bg="#f6f8fa", text="#24292f", key="#953800", value="#0a3069", dots="#c2cfde", dense_is_bright=False),
}


def ascii_art(path, dense_is_bright):
    img = Image.open(path).convert("RGBA")
    l, t, r, b = img.getchannel("A").getbbox()
    img = img.crop((l, t, r, t + round((b - t) * 0.85))).resize((ART_W, ART_H), Image.LANCZOS)
    alpha = img.getchannel("A")
    mask = alpha.point(lambda a: 255 if a >= 128 else 0)
    gray = ImageOps.equalize(img.convert("L").filter(ImageFilter.UnsharpMask(2, 150)), mask)
    lines = []
    for y in range(ART_H):
        line = ""
        for x in range(ART_W):
            if alpha.getpixel((x, y)) < 128:
                line += " "
                continue
            v = gray.getpixel((x, y)) / 255
            v = v if dense_is_bright else 1 - v
            line += RAMP[max(1, round(v * (len(RAMP) - 1)))]
        lines.append(line.rstrip())
    return lines


def info_lines(c):
    """Each line is a list of (text, color) segments."""
    head = TITLE + " " + "-" * (INFO_W - len(TITLE) - 1)
    out = [[(TITLE, c["key"]), (head[len(TITLE):], c["dots"])]]
    for item in INFO:
        if item is None:
            out.append([(".", c["dots"])])
        elif isinstance(item, str):
            out.append([("- ", c["dots"]), (item, c["text"]), (" " + "-" * (INFO_W - len(item) - 3), c["dots"])])
        else:
            k, v = item
            dots = " " + "." * (INFO_W - len(k) - len(v) - 5) + " "
            out.append([(". ", c["dots"]), (k, c["key"]), (":", c["text"]), (dots, c["dots"]), (v, c["value"])])
    return out


def svg(theme, art):
    c = THEMES[theme]
    info = info_lines(c)
    n, lh, cw = max(len(art), len(info)), 20, 9.6
    w, h = round((ART_W + 3 + INFO_W) * cw + 30), n * lh + 30
    pad_art = (n - len(art)) // 2
    pad_info = (n - len(info)) // 2
    body = []
    for i, line in enumerate(art):
        body.append(f'<text x="15" y="{30 + (i + pad_art) * lh}" fill="{c["text"]}" xml:space="preserve">{escape(line)}</text>')
    x0 = 15 + (ART_W + 3) * cw
    for i, segs in enumerate(info):
        spans = "".join(f'<tspan fill="{col}">{escape(t)}</tspan>' for t, col in segs)
        body.append(f'<text x="{x0:.0f}" y="{30 + (i + pad_info) * lh}" xml:space="preserve">{spans}</text>')
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" font-family="ConsolasFallback,Consolas,monospace" '
        f'width="{w}px" height="{h}px" font-size="16px">\n'
        "<style>@font-face{src:local('Consolas'),local('Consolas Bold');font-family:'ConsolasFallback';"
        "font-display:swap;-webkit-size-adjust:109%;size-adjust:109%}</style>\n"
        f'<rect width="{w}px" height="{h}px" fill="{c["bg"]}" rx="15"/>\n' + "\n".join(body) + "\n</svg>\n"
    )


if __name__ == "__main__":
    for theme, c in THEMES.items():
        art = ascii_art("portrait.png", c["dense_is_bright"])
        open(f"{theme}_mode.svg", "w").write(svg(theme, art))
