from __future__ import annotations
import argparse, asyncio, html, json, os
from pathlib import Path

PROFILES = {
    "aqa-a-level-eas": {
        "blue": "#2458A6", "red": "#C9342D", "ink": "#151515", "gray": "#5B5B5B",
        "aromatic_ring": "circle", "intermediate": "horseshoe", "arrow_count": 2,
        "arrow_note": "ring-to-electrophile; C-H bond-to-ring",
        # Default open C2-C6 horseshoe: 10 px inset at each end, 130 px deep.
        "horseshoe_arc": {"start": [1290, 752], "end": [1110, 752], "rx": 90, "ry": 130},
        "deprotonation_arrow_path": "M 1164 610 C 1115 625, 1200 675, 1194 728",
        "intermediate_caption_baselines": [1115, 1155]
    }
}

def txt(x, y, body, size, *, fill, weight="400", anchor="middle"):
    body=html.escape(str(body))
    return f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-family="Arial, Helvetica, sans-serif" font-size="{size}px" font-weight="{weight}" fill="{fill}">{body}</text>'

def formula_txt(x, y, body, size, *, fill, weight="500", anchor="middle"):
    """Render chemical formula subscripts and ionic charges larger and clearly aligned."""
    subs=dict(zip("₀₁₂₃₄₅₆₇₈₉₊₋₌₍₎", "0123456789+-=()"))
    supers=dict(zip("⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾", "0123456789+−=()"))
    parts=[]
    for ch in str(body):
        if ch in subs:
            parts.append(f'<tspan font-size="82%" baseline-shift="sub">{subs[ch]}</tspan>')
        elif ch in supers:
            if ch in "⁺⁻":
                parts.append(f'<tspan font-size="70%" font-weight="700" baseline-shift="super">{supers[ch]}</tspan>')
            else:
                parts.append(f'<tspan font-size="84%" font-weight="700" baseline-shift="super">{supers[ch]}</tspan>')
        else:
            parts.append(html.escape(ch))
    return f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-family="Arial, Helvetica, sans-serif" font-size="{size}px" font-weight="{weight}" fill="{fill}">{"".join(parts)}</text>'

def line(x1,y1,x2,y2,sw,color):
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" stroke-width="{sw}" stroke-linecap="round"/>'

def ring(cx,cy,r,*,circle=False,ink="#151515"):
    import math
    pts=[]
    for i in range(6):
        a=-math.pi/2+i*math.pi/3
        pts.append((cx+r*math.cos(a),cy+r*math.sin(a)))
    poly=" ".join(f"{x:.1f},{y:.1f}" for x,y in pts)
    s=[f'<polygon points="{poly}" fill="none" stroke="{ink}" stroke-width="7" stroke-linejoin="round"/>']
    if circle:
        s.append(f'<circle cx="{cx}" cy="{cy}" r="{r*.59:.1f}" fill="none" stroke="{ink}" stroke-width="6"/>')
    return "".join(s),pts

def graph_fragment(graph, profile):
    """Draw an electrophile graph from atom labels, relative coordinates and bond orders."""
    ox,oy=graph["center"]
    by_id={a["id"]:a for a in graph["atoms"]}
    parts=[]
    for b in graph.get("bonds",[]):
        a1,a2=by_id[b["from"]],by_id[b["to"]]
        x1,y1=ox+a1["x"],oy+a1["y"]
        x2,y2=ox+a2["x"],oy+a2["y"]
        dx,dy=x2-x1,y2-y1
        length=max((dx*dx+dy*dy)**0.5,1)
        ux,uy=dx/length,dy/length
        trim1=a1.get("bond_clearance",24)
        trim2=a2.get("bond_clearance",24)
        sx,sy=x1+ux*trim1,y1+uy*trim1
        ex,ey=x2-ux*trim2,y2-uy*trim2
        parts.append(line(sx,sy,ex,ey,4.8 if b.get("order",1)==2 else 7,profile["ink"]))
        if b.get("order",1)==2:
            nx,ny=-uy*6,ux*6
            parts.append(line(sx+nx,sy+ny,ex+nx,ey+ny,3.5,profile["ink"]))
    for a in graph["atoms"]:
        label_x,label_y=ox+a["x"],oy+a["y"]+14
        parts.append(formula_txt(label_x,label_y,a["label"],a.get("size",48),fill=profile["ink"],weight="500"))
        if a.get("charge"):
            dx,dy=a.get("charge_offset",[40,-49])
            parts.append(txt(label_x+dx,label_y+dy,a["charge"],a.get("charge_size",30),fill=profile["ink"],weight="700"))
    return "".join(parts),by_id
def eas_svg(spec, profile):
    W,H=spec["canvas"]["width"],spec["canvas"]["height"]
    blue,red,ink,gray=(profile[k] for k in ("blue","red","ink","gray"))
    if spec.get("mechanism_arrow_policy")!={"attack":"ring-to-electrophile-atom","deprotonation":"C-H-bond-to-ring","additional_electrophile_arrows":False}:
        raise ValueError("aqa-a-level-eas requires the two-arrow exam mechanism policy")
    if profile["arrow_count"]!=2 or profile["intermediate"]!="horseshoe":
        raise ValueError("Unsupported AQA EAS profile configuration")
    out=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
         '<rect width="100%" height="100%" fill="#ffffff"/>','<defs>',
         f'<marker id="redHead" markerWidth="24" markerHeight="24" refX="21" refY="12" orient="auto" markerUnits="userSpaceOnUse"><path d="M1 1 L23 12 L1 23 Z" fill="{red}"/></marker>',
         f'<marker id="blackHead" markerWidth="16" markerHeight="16" refX="13" refY="8" orient="auto" markerUnits="userSpaceOnUse"><path d="M1 1 L23 12 L1 23 Z" fill="{ink}"/></marker>','</defs>']
    out += [txt(115,100,spec["title"],68,fill=blue,weight="700",anchor="start"),
            f'<line x1="115" y1="132" x2="{W-115}" y2="132" stroke="{blue}" stroke-width="3"/>',
            txt(120,205,spec.get("electrophile_heading","Electrophile generation"),39,fill=blue,weight="700",anchor="start"),
            formula_txt(W/2,287,spec["electrophile_formation_display"],48,fill=ink,weight="500"),
            txt(120,415,spec.get("mechanism_heading","Mechanism"),39,fill=blue,weight="700",anchor="start")]
    # AQA stage 1: circle-in-ring arene and a user-configurable electrophile graph.
    ring_x,ring_y=345,790
    s,_=ring(ring_x,ring_y,138,circle=True,ink=ink); out.append(s)
    graph,atoms=graph_fragment(spec["electrophile_structure"],profile); out.append(graph)
    target=atoms[spec["electrophile_structure"]["target_atom"]]
    tx=spec["electrophile_structure"]["center"][0]+target["x"]+spec["electrophile_structure"].get("arrow_end_offset",[-17,-7])[0]
    ty=spec["electrophile_structure"]["center"][1]+target["y"]+spec["electrophile_structure"].get("arrow_end_offset",[-17,-7])[1]
    start=(ring_x+52,ring_y-44)
    c1=(ring_x+125,ring_y-170)
    c2=(tx-115,ring_y-170)
    out.append(f'<path d="M {start[0]} {start[1]} C {c1[0]} {c1[1]}, {c2[0]} {c2[1]}, {tx:.1f} {ty:.1f}" fill="none" stroke="{red}" stroke-width="9" stroke-linecap="round" marker-end="url(#redHead)"/>')
    out.append(f'<line x1="850" y1="790" x2="966" y2="790" stroke="{ink}" stroke-width="7" marker-end="url(#blackHead)"/>')
    # AQA intermediate: C1 bears H and the electrophile-derived group; arc is open at C1.
    s,p2=ring(1200,790,138,ink=ink); out.append(s)
    c1p=p2[0]
    out += [line(c1p[0],c1p[1],1127,570,7,ink), line(c1p[0],c1p[1],1290,556,7,ink),
            txt(1114,562,"H",48,fill=ink,weight="500"),
            formula_txt(1360,550,spec["substituent_label"],46,fill=ink,weight="500")]
    arc=spec.get("intermediate_geometry", {}).get("horseshoe_arc", profile["horseshoe_arc"])
    ax,ay=arc["start"]; bx,by=arc["end"]; rx,ry=arc["rx"],arc["ry"]
    out.append(f'<path d="M {ax} {ay} A {rx} {ry} 0 0 1 {bx} {by}" fill="none" stroke="{ink}" stroke-width="7" stroke-linecap="round"/>')
    out.append(txt(1200,835,"+",58,fill=ink,weight="600"))
    # The second AQA curly arrow starts on the C-H bond and points into the horseshoe gap.
    out.append(f'<path d="{profile["deprotonation_arrow_path"]}" fill="none" stroke="{red}" stroke-width="10" stroke-linecap="round" marker-end="url(#redHead)"/>')
    out.append(f'<line x1="1433" y1="790" x2="1550" y2="790" stroke="{ink}" stroke-width="7" marker-end="url(#blackHead)"/>')
    # Product: restored circle-in-ring arene, substituent and proton.
    s,p3=ring(1940,790,138,circle=True,ink=ink); out.append(s)
    out += [line(p3[0][0],p3[0][1],1940,565,7,ink),
            formula_txt(1940,550,spec["substituent_label"],46,fill=ink,weight="500"),
            formula_txt(2220,805,"+ H⁺",46,fill=ink,weight="500")]
    caption_lines=[part.strip() for part in spec["intermediate_description"].split(";") if part.strip()]
    caption_parts=[formula_txt(1200,y,caption,31,fill=gray) for y,caption in zip(profile["intermediate_caption_baselines"],caption_lines[:2])]
    out += [txt(345,1040,spec["steps"][0]["stage"],42,fill=blue,weight="700"),
            txt(1200,1040,spec["steps"][1]["stage"],42,fill=blue,weight="700"),
            txt(1940,1040,spec["steps"][2]["stage"],42,fill=blue,weight="700"),
            *caption_parts,
            txt(120,1232,spec.get("regeneration_heading","Catalyst regeneration"),36,fill=blue,weight="700",anchor="start"),
            formula_txt(W/2,1232,spec["catalyst_regeneration_display"],43,fill=ink,weight="500"),
            txt(120,1365,spec["conditions_display"],32,fill=gray,anchor="start"),'</svg>']
    return "\n".join(out)

async def to_png(svg: str, out: Path, browser_cache: Path | None, width: int, height: int):
    if browser_cache:
        os.environ["PLAYWRIGHT_BROWSERS_PATH"] = str(browser_cache)
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        browser=await p.chromium.launch(headless=True)
        page=await browser.new_page(viewport={"width":width,"height":height},device_scale_factor=1)
        await page.set_content(svg,wait_until="load")
        await page.add_style_tag(content=f"html,body{{margin:0;padding:0;width:{width}px;height:{height}px;overflow:hidden}}svg{{display:block}}")
        await page.screenshot(path=str(out),full_page=True)
        await browser.close()

def main():
    ap=argparse.ArgumentParser(description="Render AQA A-level electrophilic aromatic substitution in the bundled house style.")
    ap.add_argument("--input",type=Path,required=True)
    ap.add_argument("--out",type=Path,required=True)
    ap.add_argument("--browser-cache",type=Path,help="Optional Playwright browser cache path; defaults to Playwright's normal location.")
    ap.add_argument("--style-profile",choices=sorted(PROFILES),help="Override the style profile in the JSON.")
    args=ap.parse_args()
    spec=json.loads(args.input.read_text(encoding="utf-8-sig"))
    profile_name=args.style_profile or spec.get("style_profile")
    if profile_name not in PROFILES: raise SystemExit(f"Unsupported style profile: {profile_name}")
    profile=PROFILES[profile_name]
    width,height=spec["canvas"]["width"],spec["canvas"]["height"]
    if width!=2400 or height!=1500: raise SystemExit("This profile currently requires a 2400 x 1500 canvas.")
    if len(spec.get("steps",[]))!=3: raise SystemExit("AQA EAS style expects reactant, intermediate and product stages.")
    if len(spec["steps"][0].get("arrows",[]))!=1: raise SystemExit("AQA EAS stage 1 uses one ring-to-electrophile curly arrow.")
    args.out.mkdir(parents=True,exist_ok=True)
    svg=eas_svg(spec,profile)
    stem=spec.get("figure_id","eas_mechanism")
    (args.out/f"{stem}.svg").write_text(svg,encoding="utf-8")
    asyncio.run(to_png(svg,args.out/f"{stem}.png",args.browser_cache,width,height))
    print(f"STYLE PROFILE: {profile_name}")
    print(f"AQA mechanism curly arrows: {profile['arrow_count']} ({profile['arrow_note']})")
    print(f"WROTE {args.out/f'{stem}.svg'}")
    print(f"WROTE {args.out/f'{stem}.png'} ({width}x{height})")
if __name__=="__main__": main()
