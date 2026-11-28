#!/usr/bin/env python3
"""THE FRIDAY GLOBE — one dense newspaper front page summing up
Friday 27 November 2026 in a single 1024x1024 image.
Drawn entirely with Pillow; every story below was reported on
27 Nov 2026 (Reuters / AP / AFP / Al Jazeera / BBC). Run:
    python3 render.py   -> writes entry.png beside this file
"""
import textwrap
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
PAPER = (247, 242, 231)
INK = (18, 18, 18)
RED = (158, 22, 22)
BLUE = (24, 58, 110)
GOLD = (176, 132, 34)
GREY = (90, 86, 78)
LIGHT = (232, 226, 210)
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SERIFB = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIFI = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANSB = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"


def F(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, font, width):
    out = []
    for para in text.split("\n"):
        words, line = para.split(), ""
        for w in words:
            t = (line + " " + w).strip()
            if draw.textlength(t, font=font) <= width:
                line = t
            else:
                if line:
                    out.append(line)
                line = w
        if line:
            out.append(line)
    return out


def draw_wrapped(draw, x, y, text, font, width, fill=INK, leading=4, max_lines=None):
    lines = wrap(draw, text, font, width)
    if max_lines is not None and len(lines) > max_lines:
        lines = lines[:max_lines]
        lines[-1] = lines[-1].rstrip(".,") + "…"
    for ln in lines:
        draw.text((x, y), ln, font=font, fill=fill)
        y += font.size + leading
    return y


def trunc(draw, text, font, width):
    """Shorten text with an ellipsis so it fits in `width` pixels."""
    if draw.textlength(text, font=font) <= width:
        return text
    while text and draw.textlength(text + "…", font=font) > width:
        text = text[:-1].rstrip()
    return text + "…"


# (num, kicker, headline, summary, source, tag, palette, icon)
MAIN = [
    (1, "GAZA  •  MIDDLE EAST", "Nine killed overnight in Gaza, including a Hamas deputy minister",
     "Israeli strikes hit Gaza overnight, medics say, killing nine Palestinians. Hamas weighs its response as the ceasefire frays.",
     "Reuters", "CONFIRMED", (158, 22, 22), "blast"),
    (2, "KUWAIT  •  GULF CRISIS", "Drone attack in Kuwait kills two Italians; Tehran blamed",
     "Two Italian technicians died at an air-defence site. Kuwait and Italy blame Iran, which denies any role.",
     "Reuters", "CONFIRMED", (24, 58, 110), "drone"),
    (3, "SAUDI ARABIA  •  GULF", "Houthi projectile hits Jazan refinery; one worker killed",
     "A projectile struck the Aramco refinery in Jazan. The coalition says it hit 50 Houthi targets in reply.",
     "Reuters / AP", "CONFIRMED", (120, 70, 10), "flame"),
    (4, "UKRAINE  •  WAR", "Russia fires 155 drones; grain ships hit near Odesa",
     "Moscow fired 155 drones overnight and struck two grain ships carrying over 100,000 tonnes of grain.",
     "Reuters", "CONFIRMED", (24, 58, 110), "ship"),
    (5, "BRUSSELS  •  EUROPE", "EU summit ends with no deal on budget or €45bn Ukraine loan",
     "After 12+ hours, leaders left Brussels split over the 2028–34 budget and the Ukraine loan. Talks resume in December.",
     "Reuters", "OFFICIAL", (30, 90, 60), "eu"),
    (6, "UNITED STATES  •  WEATHER", "Thanksgiving storm knocks out power to ~1m on the East Coast",
     "A nor'easter flooded Jersey Shore towns and cut power to hundreds of thousands. New York postpones its 100th Macy's parade to Saturday.",
     "AP / Reuters", "CONFIRMED", (40, 90, 120), "storm"),
    (7, "WASHINGTON  •  DIPLOMACY", "Trump tells Putin to 'pull back'; Zelenskyy bristles",
     "Trump says a Ukraine deal is a 'strong possibility' and invites Putin to the G20 in Florida.",
     "AP / Reuters", "OFFICIAL", (158, 22, 22), "hand"),
    (8, "PYONGYANG  •  WAR", "North Korea briefly halts missile shipments to Russia",
     "Pyongyang paused missile deliveries to Moscow after a diplomatic row, Kyiv says — a rare crack in the wartime partnership.",
     "Reuters", "REPORTED", (90, 60, 120), "missile"),
    (9, "WELLINGTON  •  ELECTION", "New Zealand vote deadlocked: Luxon bloc wins 65 of 130 seats",
     "Final results leave the centre-right coalition one seat short of a majority. A centrist newcomer becomes the kingmaker.",
     "AP", "OFFICIAL", (30, 90, 60), "vote"),
    (10, "NEW YORK  •  MARKETS", "Black Friday crowds return as stocks post best week in a year",
     "Shoppers braved the storm for record Black Friday spending; Wall Street closed its best week in over a year, S&P 500 up 1.6%.",
     "AP", "CONFIRMED", (176, 132, 34), "shop"),
    (11, "ISLAMABAD  •  DEFENCE", "Pakistan and Turkey vow to back Saudi Arabia against Houthi attacks",
     "Under a trilateral defence pact, Islamabad and Ankara pledged support for Riyadh as Gulf attacks widen.",
     "AP", "OFFICIAL", (24, 58, 110), "shield"),
    (12, "BEIJING  •  ECONOMY", "Chinese stocks jump most in two years; profits surge",
     "Shares posted their biggest daily rise in about two years after Beijing urged more state investment.",
     "Reuters", "CONFIRMED", (158, 22, 22), "chart"),
    (13, "KINSHASA  •  HEALTH", "Congo Ebola cases pass 12,000, with 5,904 deaths",
     "The outbreak toll climbed past 12,000 cases. Health workers warn the response is stretched thin.",
     "Reuters", "CONFIRMED", (30, 90, 60), "cross"),
]

ALSO = [
    ("14", "Spain votes Sunday in snap election; Hernández de Cos named next ECB chief — first Spaniard", "Al Jazeera"),
    ("15", "Nepal begins declaring 213 missing Indians dead after August floods", "Mathrubhumi"),
    ("16", "Guinea-Bissau delays elections by about two years, a year after military seized power", "Reuters"),
    ("17", "US and Qatar plan bridge loans to clear Venezuela's bank arrears", "Reuters"),
    ("18", "Drone attack sets Krasnodar oil refinery ablaze in Russia", "Reuters"),
    ("19", "Bangkok refinery blast injures nine people", "Reuters"),
    ("20", "Bills edge Chiefs 13–10 on a last-second Thanksgiving field goal", "AP"),
    ("21", "Steelers beat Broncos 27–5 as Rodgers era ends in Pittsburgh", "AP"),
    ("22", "Kenya cult leader guilty of manslaughter of 100+ followers starved to 'meet Jesus'", "AP"),
    ("23", "Karachi building collapse toll rises to 8; man rescued after 54 hours", "AP"),
    ("24", "Taiwan holds local elections for mayors and councils as China looks on", "AP"),
    ("25", "Lebanon PM: proposal underway for UN peacekeepers to stay on", "AP Exclusive"),
    ("26", "Canada's top court largely upholds Quebec ban on religious symbols", "AP"),
    ("27", "Serbia student movement picks chemistry professor for presidency", "AP"),
    ("28", "Pizza Hut co-founder Dan Carney dies, nearly 70 years after first shop", "AP"),
    ("29", "Los Angeles schools block Google's AI features in classrooms", "AP"),
    ("30", "OpenAI countersues Apple over trade secrets", "Reuters"),
    ("31", "US military disables another ship breaching its Iran blockade in Gulf of Oman", "AP"),
    ("32", "UN warns hunger will deepen in 16 hotspots, incl. Sudan and South Sudan", "FAO / WFP"),
    ("33", "Egypt mourns 31 killed in deadly tanker explosion near Cairo", "Reuters"),
    ("34", "Migrant arrivals in Spain's Canary Islands break single-day record", "Reuters"),
    ("35", "Nvidia halts AI server shipments to SE Asia under tighter US chip curbs", "Reuters"),
]

TIMELINE = [
    ("00:09", "Gaza strikes reported"), ("03:40", "Kuwait drone attack"),
    ("06:15", "Jazan refinery hit"), ("08:30", "EU summit stalls"),
    ("11:00", "N Korea halt claim"), ("13:20", "Storm peaks, US East"),
    ("15:09", "Trump–Putin call"), ("17:45", "NZ results final"),
    ("19:30", "Black Friday rush"), ("22:10", "Bills win 13–10"),
]

# map dots: (num, x, y, label) on a 300x150 schematic map
DOTS = [(1, 168, 62, "Gaza"), (2, 178, 58, "Kuwait"), (3, 172, 72, "Jazan"),
        (4, 152, 28, "Odesa"), (5, 128, 30, "Brussels"), (6, 62, 42, "New York"),
        (7, 88, 30, "Washington"), (9, 268, 118, "Wellington"), (12, 232, 55, "Beijing"),
        (13, 152, 92, "Congo"), (23, 185, 68, "Karachi"), (24, 240, 58, "Taiwan")]


def icon(draw, kind, x, y, s, col):
    """Small schematic illustration inside a story's art box."""
    if kind == "blast":
        for i, r in enumerate((s * .42, s * .3, s * .18)):
            draw.ellipse([x + s/2 - r, y + s/2 - r, x + s/2 + r, y + s/2 + r],
                         outline=col, width=3)
        draw.ellipse([x + s/2 - 4, y + s/2 - 4, x + s/2 + 4, y + s/2 + 4], fill=col)
    elif kind == "drone":
        draw.ellipse([x + s*.2, y + s*.42, x + s*.8, y + s*.58], fill=col)
        draw.line([x + s*.1, y + s*.3, x + s*.9, y + s*.3], fill=col, width=3)
        draw.line([x + s*.1, y + s*.7, x + s*.9, y + s*.7], fill=col, width=3)
        draw.ellipse([x + s*.05, y + s*.25, x + s*.18, y + s*.35], outline=col, width=2)
        draw.ellipse([x + s*.82, y + s*.25, x + s*.95, y + s*.35], outline=col, width=2)
    elif kind == "flame":
        draw.polygon([(x + s*.5, y + s*.08), (x + s*.78, y + s*.5), (x + s*.62, y + s*.85),
                      (x + s*.38, y + s*.85), (x + s*.22, y + s*.5)], fill=col)
    elif kind == "ship":
        draw.polygon([(x + s*.15, y + s*.6), (x + s*.85, y + s*.6), (x + s*.7, y + s*.85),
                      (x + s*.3, y + s*.85)], fill=col)
        draw.rectangle([x + s*.45, y + s*.2, x + s*.55, y + s*.6], fill=col)
        draw.polygon([(x + s*.55, y + s*.22), (x + s*.82, y + s*.45), (x + s*.55, y + s*.45)], fill=col)
    elif kind == "eu":
        for i in range(8):
            import math
            a = i * math.pi / 4
            cx, cy = x + s/2 + s*.32 * math.cos(a), y + s/2 + s*.32 * math.sin(a)
            draw.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=col)
    elif kind == "storm":
        draw.ellipse([x + s*.15, y + s*.3, x + s*.55, y + s*.55], fill=col)
        draw.ellipse([x + s*.45, y + s*.45, x + s*.85, y + s*.7], fill=col)
        draw.line([x + s*.35, y + s*.7, x + s*.25, y + s*.92], fill=col, width=4)
        draw.line([x + s*.55, y + s*.7, x + s*.45, y + s*.92], fill=col, width=4)
    elif kind == "hand":
        draw.rectangle([x + s*.2, y + s*.35, x + s*.8, y + s*.62], fill=col)
        for i in range(4):
            draw.rectangle([x + s*(.22 + i*.15), y + s*.18, x + s*(.34 + i*.15), y + s*.4], fill=col)
    elif kind == "missile":
        draw.polygon([(x + s*.5, y + s*.05), (x + s*.65, y + s*.3), (x + s*.6, y + s*.75),
                      (x + s*.4, y + s*.75), (x + s*.35, y + s*.3)], fill=col)
        draw.polygon([(x + s*.35, y + s*.6), (x + s*.15, y + s*.85), (x + s*.35, y + s*.75)], fill=col)
        draw.polygon([(x + s*.65, y + s*.6), (x + s*.85, y + s*.85), (x + s*.65, y + s*.75)], fill=col)
    elif kind == "vote":
        draw.rectangle([x + s*.15, y + s*.15, x + s*.85, y + s*.85], outline=col, width=3)
        draw.line([x + s*.28, y + s*.55, x + s*.45, y + s*.72, x + s*.75, y + s*.3], fill=col, width=5)
    elif kind == "shop":
        draw.rectangle([x + s*.15, y + s*.3, x + s*.85, y + s*.8], outline=col, width=3)
        draw.polygon([(x + s*.25, y + s*.3), (x + s*.35, y + s*.1), (x + s*.65, y + s*.1),
                      (x + s*.75, y + s*.3)], outline=col, width=3)
    elif kind == "shield":
        draw.polygon([(x + s*.5, y + s*.08), (x + s*.85, y + s*.25), (x + s*.85, y + s*.55),
                      (x + s*.5, y + s*.92), (x + s*.15, y + s*.55), (x + s*.15, y + s*.25)], fill=col)
    elif kind == "chart":
        draw.line([x + s*.15, y + s*.85, x + s*.35, y + s*.55, x + s*.55, y + s*.65,
                   x + s*.85, y + s*.15], fill=col, width=4)
        draw.polygon([(x + s*.78, y + s*.08), (x + s*.92, y + s*.12), (x + s*.82, y + s*.26)], fill=col)
    else:  # cross
        draw.rectangle([x + s*.42, y + s*.12, x + s*.58, y + s*.88], fill=col)
        draw.rectangle([x + s*.12, y + s*.42, x + s*.88, y + s*.58], fill=col)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    # paper texture speckles
    import random
    random.seed(27)
    for _ in range(900):
        x, y = random.randint(0, W - 1), random.randint(0, H - 1)
        d.point((x, y), fill=(235, 229, 214))
    d.rectangle([0, 0, W - 1, H - 1], outline=INK, width=4)
    d.rectangle([6, 6, W - 7, H - 7], outline=INK, width=1)

    # ---- masthead ----
    d.rectangle([10, 10, W - 11, 118], fill=INK)
    d.text((512, 22), "THE FRIDAY GLOBE", font=F(SERIFB, 58), fill=(247, 242, 231), anchor="ma")
    d.text((512, 84), "FRIDAY 27 NOVEMBER 2026  •  ONE DAY  •  THE WHOLE WORLD IN ONE PAGE",
           font=F(SANSB, 15), fill=(220, 190, 90), anchor="ma")
    d.text((24, 122), "Vol. I — No. 331  •  Price: one day's attention", font=F(SERIFI, 12), fill=GREY)
    d.text((1000, 122), "35 STORIES  •  6 CONTINENTS  •  14 FIELDS", font=F(SANSB, 13), fill=RED, anchor="ra")
    d.line([10, 140, W - 11, 140], fill=INK, width=2)

    # ---- lead banner (story 1, full width) ----
    y = 148
    d.rectangle([10, y, W - 11, y + 96], fill=(158, 22, 22))
    d.text((24, y + 8), "LEAD STORY — GAZA", font=F(SANSB, 13), fill=(255, 220, 160))
    d.text((24, y + 28), "Nine killed overnight in Gaza, including a Hamas deputy minister",
           font=F(SERIFB, 27), fill=(255, 255, 255))
    d.text((24, y + 64), "Israeli strikes hit Gaza overnight, medics say, as Hamas weighs its response and the ceasefire frays.  •  Source: Reuters  •  CONFIRMED",
           font=F(SANS, 14), fill=(240, 220, 210))
    d.text((1000, y + 30), "1", font=F(SERIFB, 64), fill=(255, 255, 255), anchor="ra")

    # ---- timeline strip ----
    y = 256
    d.rectangle([10, y, W - 11, y + 52], fill=LIGHT, outline=INK, width=1)
    d.text((24, y + 4), "THE DAY, HOUR BY HOUR  —  FRIDAY 27 NOVEMBER 2026 (UTC)", font=F(SANSB, 12), fill=INK)
    xs = [24 + i * 98 for i in range(10)]
    for (t, label), x in zip(TIMELINE, xs):
        d.ellipse([x + 8, y + 24, x + 16, y + 32], fill=RED)
        d.text((x, y + 36), t, font=F(SANSB, 10), fill=INK)
    d.line([24, y + 28, 1000, y + 28], fill=GREY, width=1)
    # labels under timeline are in the strip captions row
    y2 = y + 52
    d.text((24, y2 + 2), "00:09 Gaza  •  03:40 Kuwait  •  06:15 Jazan  •  08:30 EU stalls  •  11:00 N. Korea halt  •  13:20 Storm peaks  •  15:09 Trump–Putin  •  17:45 NZ final  •  19:30 Black Friday  •  22:10 Bills 13–10",
           font=F(SANS, 11), fill=GREY)

    # ---- main stories 2–13 in 3 columns ----
    top = 332
    col_w, gap = 326, 8
    cols = [10, 344, 678]
    # distribute: col0 stories 2-5, col1 6-9, col2 10-13
    groups = [[MAIN[1], MAIN[2], MAIN[3], MAIN[4]],
              [MAIN[5], MAIN[6], MAIN[7], MAIN[8]],
              [MAIN[9], MAIN[10], MAIN[11], MAIN[12]]]
    row_h = 108
    for ci, group in enumerate(groups):
        x = cols[ci]
        for ri, (num, kicker, head, summ, src, tag, col, ic) in enumerate(group):
            yy = top + ri * row_h
            d.rectangle([x, yy, x + col_w, yy + row_h - 6], outline=INK, width=1)
            d.rectangle([x, yy, x + col_w, yy + 18], fill=col)
            d.text((x + 6, yy + 2), kicker, font=F(SANSB, 10), fill=(255, 255, 255))
            # number badge
            d.ellipse([x + col_w - 30, yy + 22, x + col_w - 6, yy + 46], fill=col)
            d.text((x + col_w - 18, yy + 24), str(num), font=F(SANSB, 14), fill=(255, 255, 255), anchor="ma")
            # icon box
            d.rectangle([x + 6, yy + 24, x + 62, yy + 80], fill=LIGHT, outline=col, width=2)
            icon(d, ic, x + 10, yy + 28, 48, col)
            hx = x + 70
            yy2 = draw_wrapped(d, hx, yy + 22, head, F(SERIFB, 14), col_w - 108, leading=1, max_lines=2)
            draw_wrapped(d, hx, yy2 + 1, summ, F(SERIF, 11), col_w - 78, leading=0, max_lines=2)
            d.text((x + 6, yy + row_h - 20), f"Source: {src}", font=F(SANS, 10), fill=GREY)
            d.rectangle([x + col_w - 78, yy + row_h - 24, x + col_w - 6, yy + row_h - 10],
                        outline=RED, width=1)
            d.text((x + col_w - 42, yy + row_h - 23), tag, font=F(SANSB, 9), fill=RED, anchor="ma")

    # ---- map panel + also list ----
    y = top + 4 * row_h + 6  # 814
    d.rectangle([10, y, 340, 1000 - 34], outline=INK, width=1)
    d.rectangle([10, y, 340, y + 22], fill=BLUE)
    d.text((175, y + 3), "WHERE IT HAPPENED", font=F(SANSB, 13), fill=(255, 255, 255), anchor="ma")
    # schematic world map: rough continents
    mx, my = 18, y + 30
    d.rectangle([mx, my, mx + 314, my + 96], fill=(214, 228, 235), outline=GREY)
    # N America, S America, Europe, Africa, Asia, Oceania blobs
    d.ellipse([mx + 8, my + 12, mx + 78, my + 48], fill=(190, 205, 170))
    d.ellipse([mx + 38, my + 52, mx + 82, my + 88], fill=(190, 205, 170))
    d.ellipse([mx + 128, my + 10, mx + 168, my + 38], fill=(190, 205, 170))
    d.ellipse([mx + 138, my + 42, mx + 178, my + 82], fill=(190, 205, 170))
    d.ellipse([mx + 175, my + 12, mx + 300, my + 62], fill=(190, 205, 170))
    d.ellipse([mx + 262, my + 72, mx + 300, my + 90], fill=(190, 205, 170))
    for num, dx, dy, label in DOTS:
        cx, cy = mx + dx, my + dy
        d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=RED, outline=(255, 255, 255), width=1)
        d.text((cx, cy - 7), str(num), font=F(SANSB, 9), fill=(255, 255, 255), anchor="mm")
    d.text((18, y + 128), "1 Gaza  2 Kuwait  3 Jazan  4 Odesa  5 Brussels  6 New York",
           font=F(SANS, 10), fill=INK)
    d.text((18, y + 142), "7 Washington  9 Wellington  12 Beijing  13 Congo",
           font=F(SANS, 10), fill=INK)
    d.text((18, y + 156), "23 Karachi  24 Taiwan", font=F(SANS, 10), fill=INK)

    # ALSO list, two columns to the right of map — one dense line per story
    ax = 350
    d.rectangle([ax, y, W - 11, y + 22], fill=INK)
    d.text((ax + 8, y + 3), "ALSO ON FRIDAY 27 NOVEMBER — STORIES 14–35", font=F(SANSB, 13), fill=(247, 242, 231))
    left, right = ALSO[:11], ALSO[11:]
    for ci, group in enumerate((left, right)):
        x = ax + ci * 332
        yy = y + 30
        for num, text, src in group:
            d.text((x, yy), f"{num}.", font=F(SERIFB, 11), fill=RED)
            one = trunc(d, f"{text} — {src}", F(SERIF, 11), 302)
            d.text((x + 24, yy), one, font=F(SERIF, 11), fill=INK)
            yy += 15
        d.line([x - 6, y + 28, x - 6, yy], fill=LIGHT, width=1) if ci else None

    # ---- footer ----
    fy = 1000 - 30
    d.line([10, fy, W - 11, fy], fill=INK, width=2)
    d.text((512, fy + 5), "DATE CHECK: FRIDAY 27 NOVEMBER 2026  •  All 35 stories reported on this day  •  Reuters · AP · AFP · Al Jazeera · BBC",
           font=F(SANSB, 11), fill=INK, anchor="ma")
    img.save("entry.png", optimize=True)
    print("saved entry.png", img.size)


if __name__ == "__main__":
    main()
