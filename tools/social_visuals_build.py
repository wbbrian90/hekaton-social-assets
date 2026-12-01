"""Build six 13 Creations concept visuals (1080x1350) as PNGs."""
import asyncio, pathlib
from playwright.async_api import async_playwright

OUT = pathlib.Path(__file__).parent / "out"
OUT.mkdir(exist_ok=True)

# palette
SKY = "#EAF1EE"; SOIL = "#B5643C"; SAND = "#E9D9BF"; GRASS = "#7FA05A"; DGREEN = "#3E5F3A"
WALL = "#F4EDE2"; ROOF = "#8C3B2A"; INK = "#22312B"; WOOD = "#A0703F"; GLASS = "#9CC3CF"
ACCENT = "#C8522E"; STEEL = "#4A5560"

def tree(x, y, s=1.0, c=DGREEN):
    return f'''<g transform="translate({x},{y}) scale({s})">
      <rect x="-8" y="-10" width="16" height="120" fill="{WOOD}"/>
      <circle cx="0" cy="-60" r="80" fill="{c}"/><circle cx="-55" cy="-20" r="55" fill="{c}"/>
      <circle cx="55" cy="-25" r="60" fill="{c}"/><circle cx="10" cy="-110" r="50" fill="#56804A"/></g>'''

def banana(x, y, s=1.0):
    return f'''<g transform="translate({x},{y}) scale({s})" fill="{GRASS}">
      <rect x="-6" y="-120" width="12" height="120" fill="#6B8A45"/>
      <path d="M0,-120 C-60,-150 -110,-120 -130,-80 C-80,-110 -40,-115 0,-110Z"/>
      <path d="M0,-120 C60,-160 110,-130 130,-90 C80,-115 40,-120 0,-112Z"/>
      <path d="M0,-125 C-20,-190 10,-220 30,-230 C20,-190 15,-160 4,-120Z"/></g>'''

def window(x, y, w=90, h=110, grille=False):
    g = ""
    if grille:
        g = "".join(f'<line x1="{x+i*w/4}" y1="{y}" x2="{x+i*w/4}" y2="{y+h}" stroke="{STEEL}" stroke-width="3"/>' for i in range(1, 4))
        g += f'<path d="M{x},{y+h/2} Q{x+w/2},{y+h/2-25} {x+w},{y+h/2}" stroke="{STEEL}" stroke-width="3" fill="none"/>'
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{GLASS}" stroke="{INK}" stroke-width="4"/>'
            f'<line x1="{x+w/2}" y1="{y}" x2="{x+w/2}" y2="{y+h}" stroke="{INK}" stroke-width="3"/>' + g)

def house(x, y, verandah=True, grille=False, door_grille=False):
    """Single-storey house, base at y (ground). Width 600."""
    s = f'''<g transform="translate({x},{y})">
      <rect x="0" y="-260" width="600" height="260" fill="{WALL}" stroke="{INK}" stroke-width="5"/>
      <path d="M-40,-255 L300,-420 L640,-255 Z" fill="{ROOF}" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>
      <rect x="-10" y="0" width="620" height="18" fill="#CFC3AE" stroke="{INK}" stroke-width="3"/>'''
    s += window(40, -200, grille=grille) + window(470, -200, grille=grille)
    if verandah:
        s += f'''<rect x="170" y="-230" width="260" height="230" fill="#E6DCCB" stroke="{INK}" stroke-width="4"/>
        <path d="M150,-235 L450,-235 L470,-260 L130,-260Z" fill="{ROOF}" stroke="{INK}" stroke-width="4"/>
        <rect x="175" y="-230" width="14" height="230" fill="{WOOD}"/><rect x="411" y="-230" width="14" height="230" fill="{WOOD}"/>
        <rect x="255" y="-170" width="90" height="170" fill="{WOOD}" stroke="{INK}" stroke-width="4"/>
        <circle cx="330" cy="-85" r="5" fill="{INK}"/>'''
        if door_grille:
            s += f'<rect x="190" y="-225" width="220" height="225" fill="none" stroke="{STEEL}" stroke-width="5"/>'
            s += "".join(f'<line x1="{190+i*22}" y1="-225" x2="{190+i*22}" y2="0" stroke="{STEEL}" stroke-width="3"/>' for i in range(1, 10))
            s += f'<rect x="388" y="-120" width="14" height="22" fill="{ACCENT}"/>'
    s += "</g>"
    return s

def arrow(x1, y1, x2, y2, c=ACCENT, w=6):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{w}" stroke-linecap="round" marker-end="url(#ah)"/>'

def callout(x, y, text, anchor="start"):
    return (f'<g font-family="Inter" font-size="26" font-weight="600" fill="{INK}">'
            f'<circle cx="{x}" cy="{y}" r="9" fill="{ACCENT}"/>'
            f'<text x="{x + (18 if anchor=="start" else -18)}" y="{y+9}" text-anchor="{anchor}">{text}</text></g>')

DEFS = f'''<defs><marker id="ah" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="5" markerHeight="5" orient="auto">
<path d="M0,0 L10,5 L0,10 z" fill="{ACCENT}"/></marker>
<marker id="ab" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="5" markerHeight="5" orient="auto">
<path d="M0,0 L10,5 L0,10 z" fill="#3B7FA6"/></marker></defs>'''

def ground(y=780):
    return (f'<rect x="0" y="0" width="1080" height="{y}" fill="{SKY}"/>'
            f'<rect x="0" y="{y}" width="1080" height="{900-y}" fill="{GRASS}"/>')

# ---------------- scenes (1080 x 900) ----------------
def scene_play():
    s = ground(700)
    s += house(60, 700, verandah=True)
    # driveway + gate on right, separated by hedge
    s += f'<path d="M820,900 L900,700 L1080,700 L1080,900Z" fill="{SAND}"/>'
    s += f'<rect x="960" y="560" width="110" height="140" fill="none" stroke="{STEEL}" stroke-width="6"/>'
    s += "".join(f'<line x1="{960+i*18}" y1="560" x2="{960+i*18}" y2="700" stroke="{STEEL}" stroke-width="3"/>' for i in range(1, 6))
    s += f'<rect x="740" y="700" width="40" height="200" fill="{DGREEN}" rx="16"/>'
    # play area front left with shade tree, swing, sandpit
    s += tree(560, 760, 0.9)
    s += f'<line x1="470" y1="720" x2="470" y2="840" stroke="{WOOD}" stroke-width="8"/><line x1="610" y1="720" x2="610" y2="840" stroke="{WOOD}" stroke-width="8"/>'
    s += f'<line x1="460" y1="720" x2="620" y2="720" stroke="{WOOD}" stroke-width="10"/>'
    s += f'<line x1="520" y1="722" x2="520" y2="800" stroke="{INK}" stroke-width="3"/><line x1="560" y1="722" x2="560" y2="800" stroke="{INK}" stroke-width="3"/>'
    s += f'<rect x="510" y="798" width="60" height="10" fill="{ACCENT}"/>'
    s += f'<ellipse cx="250" cy="830" rx="150" ry="40" fill="{SAND}" stroke="{WOOD}" stroke-width="6"/>'
    s += f'<rect x="215" y="805" width="26" height="20" fill="{ACCENT}"/><circle cx="290" cy="820" r="12" fill="#E8B44A"/>'
    # sight line from window
    s += f'<line x1="145" y1="550" x2="250" y2="800" stroke="#3B7FA6" stroke-width="4" stroke-dasharray="12 10" marker-end="url(#ab)"/>'
    s += callout(40, 70, "Play space in view of the house")
    s += callout(40, 118, "Shade, soft ground, a covered corner")
    s += callout(1040, 520, "Cars and gate kept apart", "end")
    return s

def scene_drain():
    s = ground(700)
    # rain
    s += "".join(f'<line x1="{x}" y1="{y}" x2="{x-12}" y2="{y+36}" stroke="#8FB3C8" stroke-width="3"/>'
                 for x in range(30, 1080, 55) for y in (20, 120, 220))
    s += house(150, 700, verandah=True)
    # gutter + downpipe + tank
    s += f'<rect x="110" y="438" width="680" height="16" fill="{STEEL}"/>'
    s += f'<rect x="772" y="438" width="16" height="140" fill="{STEEL}"/><rect x="772" y="565" width="80" height="16" fill="{STEEL}"/>'
    s += f'<rect x="840" y="520" width="150" height="180" rx="14" fill="#2F4F5F" stroke="{INK}" stroke-width="4"/>'
    s += f'<text x="915" y="620" text-anchor="middle" font-family="Inter" font-size="24" font-weight="700" fill="#fff">TANK</text>'
    # apron and sloped paving
    s += f'<path d="M100,700 L800,700 L840,730 L60,730Z" fill="#CFC3AE" stroke="{INK}" stroke-width="3"/>'
    s += f'<path d="M0,760 L1080,760 L1080,790 L0,790Z" fill="#6F8D9A"/>'
    s += arrow(300, 718, 300, 752) + arrow(600, 718, 600, 752)
    s += arrow(700, 775, 1000, 775, "#fff")
    s += f'<text x="760" y="830" font-family="Inter" font-size="24" font-weight="600" fill="#fff">to road drain</text>'
    s += callout(40, 330, "Gutters on every edge")
    s += callout(1040, 360, "Roof feeds the tank first", "end")
    s += callout(40, 860, "Apron and paving fall away from walls")
    return s

def scene_table():
    s = f'<rect width="1080" height="900" fill="#F1E8DA"/>'
    s += f'<rect x="0" y="640" width="1080" height="260" fill="#D9C4A3"/>'
    # window to garden
    s += f'<rect x="380" y="120" width="320" height="330" fill="{GLASS}" stroke="{INK}" stroke-width="6"/>'
    s += f'<rect x="380" y="330" width="320" height="120" fill="{GRASS}"/>' + tree(470, 360, 0.45) + tree(620, 370, 0.35)
    s += f'<rect x="380" y="120" width="320" height="330" fill="none" stroke="{INK}" stroke-width="6"/>'
    s += f'<line x1="540" y1="120" x2="540" y2="450" stroke="{INK}" stroke-width="5"/>'
    # kitchen counter left
    s += f'<rect x="20" y="460" width="260" height="190" fill="{WOOD}" stroke="{INK}" stroke-width="5"/>'
    s += f'<rect x="10" y="440" width="280" height="24" fill="#E9E2D5" stroke="{INK}" stroke-width="4"/>'
    s += f'<rect x="30" y="200" width="240" height="120" fill="#E9E2D5" stroke="{INK}" stroke-width="4"/>'
    # sofa right
    s += f'<rect x="830" y="520" width="240" height="130" rx="20" fill="#5D7A6A" stroke="{INK}" stroke-width="5"/>'
    s += f'<rect x="830" y="470" width="240" height="70" rx="20" fill="#6F8E7C" stroke="{INK}" stroke-width="5"/>'
    # table + chairs centre
    s += f'<line x1="540" y1="0" x2="540" y2="440" stroke="{INK}" stroke-width="3"/>'
    s += f'<path d="M490,440 L590,440 L570,480 L510,480Z" fill="#E8B44A" stroke="{INK}" stroke-width="4"/>'
    s += f'<ellipse cx="540" cy="500" rx="120" ry="30" fill="#FFF2C4" opacity="0.6"/>'
    s += f'<rect x="330" y="600" width="420" height="24" fill="{WOOD}" stroke="{INK}" stroke-width="5"/>'
    s += f'<rect x="350" y="624" width="16" height="150" fill="{WOOD}"/><rect x="714" y="624" width="16" height="150" fill="{WOOD}"/>'
    for cx in (300, 780):
        s += f'<rect x="{cx-30}" y="560" width="60" height="110" fill="#8A5A33" stroke="{INK}" stroke-width="4"/><rect x="{cx-35}" y="660" width="70" height="16" fill="#8A5A33"/>'
        s += f'<rect x="{cx-28}" y="676" width="10" height="100" fill="#8A5A33"/><rect x="{cx+18}" y="676" width="10" height="100" fill="#8A5A33"/>'
    for px in (420, 540, 660):
        s += f'<ellipse cx="{px}" cy="598" rx="38" ry="10" fill="#fff" stroke="{INK}" stroke-width="3"/>'
    s += arrow(290, 540, 330, 590) + arrow(830, 560, 760, 590)
    s += callout(40, 70, "Table between kitchen and sitting room")
    s += callout(1040, 300, "Daylight and a garden view", "end")
    s += callout(1040, 350, "A light over the table", "end")
    return s

def scene_security():
    s = ground(720)
    s += house(240, 720, verandah=True, grille=True, door_grille=True)
    # boundary wall + gate
    s += f'<rect x="0" y="640" width="200" height="80" fill="#D9CFC0" stroke="{INK}" stroke-width="4"/>'
    s += f'<rect x="880" y="640" width="200" height="80" fill="#D9CFC0" stroke="{INK}" stroke-width="4"/>'
    # lights
    for lx, ly in ((40, 600), (1040, 600), (250, 470), (830, 470)):
        s += f'<rect x="{lx-8}" y="{ly}" width="16" height="22" fill="{STEEL}"/><circle cx="{lx}" cy="{ly+26}" r="9" fill="#FFD866"/>'
        s += f'<path d="M{lx-10},{ly+32} L{lx-60},{ly+120} L{lx+60},{ly+120} L{lx+10},{ly+32}Z" fill="#FFE9A0" opacity="0.35"/>'
    s += f'<path d="M500,738 L580,738 L680,900 L400,900Z" fill="{SAND}"/>'
    s += callout(40, 70, "Grilles drawn with the window frames")
    s += callout(40, 118, "Lockable grille at the verandah")
    s += callout(1040, 840, "Lit paths, gate and corners", "end")
    return s

def scene_cost():
    s = ground(760)
    labels = ["Phase 1", "Phase 2", "Phase 3"]
    subs = ["Foundation and slab", "Walls and roof", "Finishes, safe to live in"]
    for i, x in enumerate((40, 380, 720)):
        g = f'<g transform="translate({x},0)">'
        g += f'<rect x="0" y="760" width="320" height="24" fill="#9E9384" stroke="{INK}" stroke-width="3"/>'
        g += f'<rect x="10" y="784" width="300" height="40" fill="#8A7F70"/>'
        if i >= 1:
            g += f'<rect x="20" y="560" width="280" height="200" fill="{"#D8CCB8" if i==1 else WALL}" stroke="{INK}" stroke-width="4"/>'
            g += f'<path d="M0,565 L160,460 L320,565Z" fill="{ROOF}" stroke="{INK}" stroke-width="4"/>'
            if i == 1:
                g += f'<rect x="60" y="620" width="60" height="70" fill="#5E5A52"/><rect x="200" y="620" width="60" height="70" fill="#5E5A52"/><rect x="130" y="660" width="60" height="100" fill="#5E5A52"/>'
            else:
                g += window(55, 610, 60, 70) + window(205, 610, 60, 70)
                g += f'<rect x="130" y="660" width="60" height="100" fill="{WOOD}" stroke="{INK}" stroke-width="4"/>'
                g += f'<rect x="20" y="330" width="280" height="130" fill="none" stroke="{ACCENT}" stroke-width="4" stroke-dasharray="14 10"/>'
                g += f'<text x="160" y="405" text-anchor="middle" font-family="Inter" font-size="22" font-weight="600" fill="{ACCENT}">future floor</text>'
        else:
            g += "".join(f'<rect x="{18+j*70}" y="735" width="14" height="25" fill="{STEEL}"/>' for j in range(5))
        g += f'<text x="160" y="870" text-anchor="middle" font-family="Inter" font-size="34" font-weight="800" fill="#fff">{labels[i]}</text>'
        g += "</g>"
        s += g
        s += f'<text x="{x+160}" y="{230 if i==0 else 230}" text-anchor="middle" font-family="Inter" font-size="26" font-weight="600" fill="{INK}">{subs[i]}</text>'
        s += f'<circle cx="{x+160}" cy="180" r="26" fill="{ACCENT}"/><text x="{x+160}" y="191" text-anchor="middle" font-family="Inter" font-size="30" font-weight="800" fill="#fff">{i+1}</text>'
    s += arrow(345, 650, 375, 650) + arrow(685, 650, 715, 650)
    s += f'<text x="540" y="90" text-anchor="middle" font-family="Inter" font-size="30" font-weight="600" fill="{INK}">Each phase leaves a building that is safe, dry and usable</text>'
    return s

def scene_kitchen():
    s = f'<rect width="1080" height="900" fill="{SKY}"/>'
    # section through kitchen
    s += f'<path d="M80,260 L540,120 L1000,260Z" fill="{ROOF}" stroke="{INK}" stroke-width="5"/>'
    s += f'<rect x="120" y="260" width="840" height="520" fill="{WALL}" stroke="{INK}" stroke-width="6"/>'
    s += f'<rect x="0" y="780" width="1080" height="120" fill="{GRASS}"/>'
    # windows both sides + clerestory
    s += f'<rect x="108" y="420" width="24" height="160" fill="{GLASS}" stroke="{INK}" stroke-width="3"/>'
    s += f'<rect x="948" y="420" width="24" height="160" fill="{GLASS}" stroke="{INK}" stroke-width="3"/>'
    s += f'<rect x="948" y="290" width="24" height="70" fill="{GLASS}" stroke="{INK}" stroke-width="3"/>'
    # counters + cooker + hood + duct
    s += f'<rect x="150" y="640" width="480" height="140" fill="{WOOD}" stroke="{INK}" stroke-width="4"/><rect x="140" y="625" width="500" height="18" fill="#E9E2D5" stroke="{INK}" stroke-width="3"/>'
    s += f'<rect x="420" y="560" width="120" height="65" fill="{STEEL}"/>'
    s += f'<path d="M400,430 L560,430 L530,380 L430,380Z" fill="#B8C0C8" stroke="{INK}" stroke-width="4"/>'
    s += f'<rect x="460" y="300" width="40" height="80" fill="#B8C0C8" stroke="{INK}" stroke-width="4"/>'
    s += f'<path d="M480,300 L480,240 L1010,240" fill="none" stroke="#B8C0C8" stroke-width="40"/>'
    s += f'<path d="M480,300 L480,240 L1010,240" fill="none" stroke="{INK}" stroke-width="4" stroke-dasharray="4 0" opacity="0.0"/>'
    # yard door
    s += f'<rect x="780" y="560" width="110" height="220" fill="{WOOD}" stroke="{INK}" stroke-width="4"/>'
    # airflow arrows
    s += arrow(40, 500, 300, 500, "#3B7FA6") .replace('url(#ah)', 'url(#ab)')
    s += arrow(320, 500, 700, 470, "#3B7FA6").replace('url(#ah)', 'url(#ab)')
    s += arrow(720, 460, 1050, 330, "#3B7FA6").replace('url(#ah)', 'url(#ab)')
    s += arrow(480, 540, 480, 450)
    s += arrow(1015, 240, 1060, 240)
    s += callout(40, 60, "Windows on two sides for cross-breeze")
    s += callout(580, 310, "Hood ducted to the outside")
    s += callout(1040, 840, "Door to the yard", "end")
    return s

POSTS = [
    ("2026-12-02", "Give children a place to play", scene_play),
    ("2026-12-03", "Plan the drainage", scene_drain),
    ("2026-12-04", "A table for the whole family", scene_table),
    ("2026-12-05", "Make security beautiful", scene_security),
    ("2026-12-06", "Count the cost before you build", scene_cost),
    ("2026-12-07", "Let the kitchen breathe", scene_kitchen),
]

def page(title, scene_svg):
    return f'''<!doctype html><html><head><meta charset="utf-8"><style>
    *{{margin:0;padding:0;box-sizing:border-box}}
    body{{width:1080px;height:1350px;background:#FBF7F0;font-family:Inter,sans-serif;color:{INK}}}
    .art{{position:relative;width:1080px;height:900px;overflow:hidden}}
    .tag{{position:absolute;top:24px;right:24px;background:rgba(34,49,43,.85);color:#fff;font-size:22px;font-weight:600;
          letter-spacing:.08em;text-transform:uppercase;padding:10px 18px;border-radius:6px}}
    .band{{height:450px;padding:52px 64px 0;display:flex;flex-direction:column}}
    .brand{{font-size:24px;font-weight:800;letter-spacing:.22em;color:{ACCENT}}}
    h1{{font-family:'Inter Display',Inter;font-size:76px;line-height:1.02;font-weight:800;margin-top:20px;letter-spacing:-.01em}}
    .foot{{margin-top:auto;margin-bottom:46px;display:flex;justify-content:space-between;align-items:flex-end;border-top:3px solid {INK};padding-top:22px}}
    .foot .l{{font-size:26px;font-weight:600}} .foot .r{{font-size:34px;font-weight:800}}
    .foot small{{display:block;font-size:20px;font-weight:500;opacity:.7;margin-bottom:4px}}
    </style></head><body>
    <div class="art"><svg width="1080" height="900" viewBox="0 0 1080 900" xmlns="http://www.w3.org/2000/svg">{DEFS}{scene_svg}</svg>
    <div class="tag">Concept visual</div></div>
    <div class="band"><div class="brand">13 CREATIONS STUDIO</div><h1>{title}</h1>
    <div class="foot"><div class="l">Design that works for the way you live</div>
    <div class="r"><small>Call or WhatsApp</small>+256 750 684 282</div></div></div>
    </body></html>'''

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        pg = await b.new_page(viewport={"width": 1080, "height": 1350})
        for date, title, fn in POSTS:
            await pg.set_content(page(title, fn()))
            await pg.wait_for_timeout(300)
            f = OUT / f"13creations-{date}-{title.lower().replace(' ', '-')}.png"
            await pg.screenshot(path=str(f), full_page=False)
            print(f)
        await b.close()

asyncio.run(main())
