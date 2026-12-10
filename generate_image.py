"""Programming tip image generator (1080x1350, dark theme)."""
from PIL import Image, ImageDraw, ImageFont
from pygments import lex
from pygments.lexers import get_lexer_by_name
from pygments.token import Token

W, H = 1080, 1350
BG, CARD, WHITE, MUTED, ACCENT = "#0d1117", "#161b22", "#e6edf3", "#8b949e", "#58a6ff"
HANDLE = "@programmerfriend"
FD = "/usr/share/fonts/truetype/dejavu/"
SANS_B, MONO = FD + "DejaVuSans-Bold.ttf", FD + "DejaVuSansMono.ttf"

COLORS = {
    Token.Keyword: "#ff7b72", Token.Operator: "#ff7b72",
    Token.Literal.String: "#a5d6ff", Token.Literal.Number: "#79c0ff",
    Token.Comment: "#8b949e", Token.Name.Function: "#d2a8ff",
    Token.Name.Class: "#d2a8ff", Token.Name.Builtin: "#ffa657",
    Token.Name.Decorator: "#d2a8ff",
}

def color_for(ttype):
    while ttype not in COLORS and ttype.parent is not None:
        ttype = ttype.parent
    return COLORS.get(ttype, WHITE)

def wrap(text, font, max_w):
    lines, cur = [], ""
    for word in text.split():
        t = (cur + " " + word).strip()
        if font.getlength(t) <= max_w:
            cur = t
        else:
            lines.append(cur); cur = word
    return lines + [cur]

def render(item, out_path):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    m = 70

    # top accent bar + language chip
    d.rectangle([0, 0, W, 12], fill=ACCENT)
    chip_font = ImageFont.truetype(SANS_B, 30)
    chip = item["lang"].upper()
    cw = chip_font.getlength(chip) + 50
    d.rounded_rectangle([m, 70, m + cw, 130], radius=30, fill=CARD, outline=ACCENT, width=3)
    d.text((m + 25, 79), chip, font=chip_font, fill=ACCENT)

    # title (auto-shrink to max 3 lines)
    size = 78
    while True:
        tf = ImageFont.truetype(SANS_B, size)
        tl = wrap(item["title"], tf, W - 2 * m)
        if len(tl) <= 3 or size <= 50:
            break
        size -= 4
    y = 175
    for line in tl:
        d.text((m, y), line, font=tf, fill=WHITE)
        y += int(size * 1.25)

    # code card
    code = item["code"].strip("\n")
    lines = code.split("\n")
    cs = 36
    while cs > 20:
        cf = ImageFont.truetype(MONO, cs)
        if max(cf.getlength(l) for l in lines) <= W - 2 * m - 90:
            break
        cs -= 2
    lh = int(cs * 1.55)
    top = y + 40
    card_h = lh * len(lines) + 150
    bottom = min(top + card_h, H - 170)
    d.rounded_rectangle([m, top, W - m, bottom], radius=28, fill=CARD)
    for i, c in enumerate(["#ff5f56", "#ffbd2e", "#27c93f"]):
        d.ellipse([m + 30 + i * 40, top + 28, m + 52 + i * 40, top + 50], fill=c)

    x0, cx, cy = m + 45, m + 45, top + 90
    for ttype, value in lex(code, get_lexer_by_name(item["lang"])):
        col = color_for(ttype)
        for i, part in enumerate(value.split("\n")):
            if i > 0:
                cx = x0
                cy += lh
            if part:
                d.text((cx, cy), part, font=cf, fill=col)
                cx += cf.getlength(part)

    # footer
    ff = ImageFont.truetype(SANS_B, 36)
    d.text((m, H - 110), HANDLE, font=ff, fill=ACCENT)
    sf = ImageFont.truetype(SANS_B, 30)
    s = "Save • Follow"
    d.text((W - m - sf.getlength(s), H - 106), s, font=sf, fill=MUTED)

    img.save(out_path, "JPEG", quality=95)  # Instagram API accepts JPEG only
    return out_path
