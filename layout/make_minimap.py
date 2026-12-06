"""Corner map for Agent Wurkspace, drawn from floor1.json.

usage: python make_minimap.py floor1.json minimap.svg
Street side (entrance, -Y) is at the top and the ocean at the bottom, as on
Ryan's sketch. Each room is a <g id="map_<room id>"> so the app
can light it up or make it a jump target (actor name is in data-actor).
"""
import json, sys

L = json.load(open(sys.argv[1]))
S = 10                       # pixels per metre
b = L["bounds"]; PAD = 8; OCEAN = 14; ENT = 10
W = (b["x1"] - b["x0"]) * S + 2 * PAD
Hh = (b["y1"] - b["y0"]) * S + 2 * PAD + OCEAN + ENT

def px(x): return PAD + (x - b["x0"]) * S
def py(y): return PAD + ENT + (y - b["y0"]) * S

FILL = {"kitchen": "#2f3a40", "office": "#3a2a1e", "owner_office": "#5a3d22", "meeting_room": "#24323d",
        "lounge": "#2d3a2c", "core": "#2a2a2e", "floor": "#c9b99a"}
SHORT = {"main": "", "hall": "", "east_walk": "", "east_hall": "", "nook": "",
         "elevators": "Lift", "stairs": "Stairs", "reception": "Reception", "kitchen": "Kitchen",
         "boardroom": "Board", "huddle": "Huddle", "lounge": "Lounge", "office_open": "Open"}

out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} {Hh:.0f}" width="{W:.0f}" height="{Hh:.0f}" font-family="Inter, Helvetica, Arial, sans-serif">',
       f'<rect width="{W:.0f}" height="{Hh:.0f}" rx="10" fill="#101418"/>',
       f'<rect x="{PAD}" y="{Hh - OCEAN:.0f}" width="{W - 2 * PAD:.0f}" height="{OCEAN - 2}" rx="3" fill="#1f5f86"/>',
       f'<text x="{W / 2:.0f}" y="{Hh - 5:.0f}" font-size="8" fill="#cfe8f5" text-anchor="middle">Ocean</text>',
       f'<text x="{W / 2:.0f}" y="{PAD + ENT - 3}" font-size="7" fill="#8a8f96" text-anchor="middle">Entrance</text>',
       f'<rect x="{px(b["x0"]):.1f}" y="{py(b["y0"]):.1f}" width="{(b["x1"] - b["x0"]) * S:.1f}" height="{(b["y1"] - b["y0"]) * S:.1f}" fill="#d8ccb2" stroke="#0b0d10" stroke-width="2"/>']
rooms = sorted(L["rooms"], key=lambda r: r["kind"] != "floor")
for r in rooms:
    x0, y0, x1, y1 = r["rect"]
    kind = "owner_office" if r["id"] == "office_ryan" else r["kind"]
    label = SHORT.get(r["id"]) if r["id"] in SHORT else (r.get("agent_id") or "Ryan").title()
    if r["id"] == "office_ryan": label = "Ryan"
    cx, cy = px((x0 + x1) / 2), py((y0 + y1) / 2)
    out.append(f'<g id="map_{r["id"]}" data-actor="{r.get("actor_name", r["id"])}" class="room {kind}">')
    if r.get("poly"):
        pts = " ".join(f"{px(x):.1f},{py(y):.1f}" for x, y in r["poly"])
        out.append(f'<polygon points="{pts}" fill="{FILL.get(kind, "#444")}" stroke="#0b0d10" stroke-width="1"/>')
    else:
        out.append(f'<rect x="{px(x0):.1f}" y="{py(y0):.1f}" width="{(x1 - x0) * S:.1f}" height="{(y1 - y0) * S:.1f}" fill="{FILL.get(kind, "#444")}" stroke="#0b0d10" stroke-width="1"/>')
    if label:
        col = "#1a1a1a" if kind == "floor" else "#f2e9da"
        out.append(f'<text x="{cx:.1f}" y="{cy + 3:.1f}" font-size="{9 if kind != "owner_office" else 11}" fill="{col}" text-anchor="middle">{label}</text>')
    out.append("</g>")
for wl in L["walls"]:
    if wl["kind"] in ("glass", "window"):
        (ax, ay), (bx, by) = wl["a"], wl["b"]
        out.append(f'<line x1="{px(ax):.1f}" y1="{py(ay):.1f}" x2="{px(bx):.1f}" y2="{py(by):.1f}" stroke="#8fd3ff" stroke-width="1.6" opacity="0.85"/>')
out.append("</svg>")
open(sys.argv[2], "w").write("\n".join(out))
print("minimap", len(L["rooms"]), "rooms ->", sys.argv[2])
