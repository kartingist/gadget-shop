"""Generate 25 bespoke Braun/Teenage-Engineering style technical SVG illustrations."""

from __future__ import annotations

from pathlib import Path

from seed_data import PRODUCTS

OUT_DIR = Path(__file__).resolve().parent.parent / "frontend" / "public" / "images" / "products"


def _keyboard_svg(pid: str) -> str:
    if pid == "kb-03":  # Split ortho
        keys_l = "".join(
            f'<rect x="{44 + c*22}" y="{95 + r*22}" width="18" height="18" rx="1.5" fill="{"#E04819" if (r==3 and c==4) else "#FAF9F5"}" stroke="#161614" stroke-width="1.5"/>'
            for r in range(4) for c in range(6)
        )
        keys_r = "".join(
            f'<rect x="{224 + c*22}" y="{95 + r*22}" width="18" height="18" rx="1.5" fill="{"#E04819" if (r==3 and c==1) else "#FAF9F5"}" stroke="#161614" stroke-width="1.5"/>'
            for r in range(4) for c in range(6)
        )
        return (
            f'<path d="M 182 140 C 195 115, 205 165, 218 140" fill="none" stroke="#161614" stroke-width="2"/>'
            f'<rect x="34" y="84" width="148" height="106" rx="3" fill="#D8D4CA" stroke="#161614" stroke-width="2"/>'
            f'<rect x="214" y="84" width="148" height="106" rx="3" fill="#D8D4CA" stroke="#161614" stroke-width="2"/>'
            f'{keys_l}{keys_r}'
            f'<circle cx="164" cy="96" r="6" fill="#161614"/><circle cx="232" cy="96" r="6" fill="#E04819"/>'
        )
    if pid == "kb-04":  # Macro pad
        keys = "".join(
            f'<rect x="{118 + c*36}" y="{115 + r*36}" width="30" height="30" rx="2" fill="{"#E04819" if (r==0 and c==2) else "#FAF9F5"}" stroke="#161614" stroke-width="1.8"/>'
            for r in range(3) for c in range(3)
        )
        return (
            f'<rect x="104" y="54" width="192" height="182" rx="4" fill="#D8D4CA" stroke="#161614" stroke-width="2.2"/>'
            f'<circle cx="148" cy="84" r="20" fill="#161614"/>'
            f'<circle cx="148" cy="84" r="14" fill="none" stroke="#FAF9F5" stroke-width="1.2" stroke-dasharray="3 3"/>'
            f'<line x1="148" y1="84" x2="158" y2="74" stroke="#E04819" stroke-width="2.5"/>'
            f'<rect x="190" y="74" width="84" height="20" rx="1" fill="#161614"/>'
            f'<text x="200" y="88" font-family="monospace" font-size="10" fill="#E04819">LAYER: 01</text>'
            f'{keys}'
        )
    if pid == "kb-05":  # Keycap set
        caps = []
        colors = ["#FAF9F5", "#FAF9F5", "#D8D4CA", "#E04819", "#161614"]
        for r in range(4):
            for c in range(8):
                col = colors[(r + c) % len(colors)]
                caps.append(
                    f'<rect x="{64 + c*34}" y="{80 + r*34}" width="28" height="28" rx="2" fill="{col}" stroke="#161614" stroke-width="1.6"/>'
                    f'<rect x="{69 + c*34}" y="{83 + r*34}" width="18" height="18" rx="1" fill="none" stroke="{"#FAF9F5" if col=="#161614" else "#161614"}" stroke-opacity="0.25" stroke-width="1"/>'
                )
        return "".join(caps)
    # kb-01 / kb-02 standard mechanical
    rows = 5 if pid == "kb-01" else 4
    cols = 13 if pid == "kb-01" else 12
    w_box = cols * 22 + 24
    x0 = (400 - w_box) // 2
    y0 = 76 if rows == 5 else 88
    keys = []
    for r in range(rows):
        for c in range(cols):
            if r == rows - 1 and c in (4, 5, 6):
                if c == 4:
                    keys.append(f'<rect x="{x0+12+c*22}" y="{y0+12+r*22}" width="62" height="18" rx="1.5" fill="#FAF9F5" stroke="#161614" stroke-width="1.4"/>')
                continue
            fill = "#E04819" if (r == 0 and c == 0) or (r == rows - 1 and c == cols - 1) else ("#161614" if c == 0 or c == cols - 1 else "#FAF9F5")
            keys.append(f'<rect x="{x0+12+c*22}" y="{y0+12+r*22}" width="18" height="18" rx="1.5" fill="{fill}" stroke="#161614" stroke-width="1.4"/>')
    knob = f'<circle cx="{x0+w_box-20}" cy="{y0+20}" r="8" fill="#E04819" stroke="#161614" stroke-width="1.5"/>' if pid == "kb-01" else ""
    return (
        f'<rect x="{x0}" y="{y0}" width="{w_box}" height="{rows*22+24}" rx="3" fill="#D8D4CA" stroke="#161614" stroke-width="2.2"/>'
        + "".join(keys)
        + knob
    )


def _audio_svg(pid: str) -> str:
    if pid == "au-01":  # Open-back headphones
        return (
            '<path d="M 110 155 C 110 70, 290 70, 290 155" fill="none" stroke="#161614" stroke-width="10" stroke-linecap="round"/>'
            '<path d="M 122 150 C 122 82, 278 82, 278 150" fill="none" stroke="#D8D4CA" stroke-width="4"/>'
            '<rect x="92" y="138" width="38" height="68" rx="14" fill="#FAF9F5" stroke="#161614" stroke-width="2.2"/>'
            '<rect x="270" y="138" width="38" height="68" rx="14" fill="#FAF9F5" stroke="#161614" stroke-width="2.2"/>'
            '<circle cx="111" cy="172" r="14" fill="#161614"/><circle cx="111" cy="172" r="6" fill="#E04819"/>'
            '<circle cx="289" cy="172" r="14" fill="#161614"/><circle cx="289" cy="172" r="6" fill="#E04819"/>'
        )
    if pid == "au-02":  # DAC Amp
        return (
            '<rect x="70" y="102" width="260" height="86" rx="3" fill="#D8D4CA" stroke="#161614" stroke-width="2.2"/>'
            '<rect x="88" y="120" width="90" height="48" fill="#161614"/>'
            '<text x="98" y="140" font-family="monospace" font-size="11" fill="#FAF9F5">PCM 768k</text>'
            '<text x="98" y="158" font-family="monospace" font-size="13" fill="#E04819">-14.5 dB</text>'
            '<circle cx="232" cy="145" r="24" fill="#FAF9F5" stroke="#161614" stroke-width="2"/>'
            '<line x1="232" y1="145" x2="246" y2="131" stroke="#E04819" stroke-width="3"/>'
            '<circle cx="294" cy="134" r="9" fill="#161614"/><circle cx="294" cy="158" r="6" fill="#161614"/>'
        )
    if pid == "au-03":  # Dynamic Mic
        return (
            '<rect x="170" y="56" width="60" height="122" rx="28" fill="#161614"/>'
            '<rect x="174" y="60" width="52" height="58" rx="22" fill="#D8D4CA" stroke="#161614" stroke-width="1.5"/>'
            '<line x1="176" y1="78" x2="224" y2="78" stroke="#161614" stroke-width="1.5"/>'
            '<line x1="176" y1="92" x2="224" y2="92" stroke="#161614" stroke-width="1.5"/>'
            '<line x1="176" y1="106" x2="224" y2="106" stroke="#E04819" stroke-width="2"/>'
            '<path d="M 150 130 L 150 175 C 150 202, 250 202, 250 175 L 250 130" fill="none" stroke="#161614" stroke-width="3"/>'
            '<rect x="194" y="195" width="12" height="30" fill="#161614"/>'
            '<rect x="155" y="222" width="90" height="10" rx="2" fill="#161614"/>'
        )
    if pid == "au-04":  # IEM
        return (
            '<path d="M 120 120 C 120 75, 175 75, 175 110" fill="none" stroke="#161614" stroke-width="3"/>'
            '<path d="M 280 120 C 280 75, 225 75, 225 110" fill="none" stroke="#161614" stroke-width="3"/>'
            '<path d="M 118 122 L 166 114 L 176 154 L 136 176 Z" fill="#FAF9F5" stroke="#161614" stroke-width="2.2"/>'
            '<path d="M 282 122 L 234 114 L 224 154 L 264 176 Z" fill="#FAF9F5" stroke="#161614" stroke-width="2.2"/>'
            '<circle cx="148" cy="144" r="9" fill="#E04819"/><circle cx="252" cy="144" r="9" fill="#E04819"/>'
            '<rect x="168" y="156" width="16" height="10" rx="2" transform="rotate(28 168 156)" fill="#161614"/>'
            '<rect x="216" y="164" width="16" height="10" rx="2" transform="rotate(-28 216 164)" fill="#161614"/>'
        )
    # au-05 Nearfield monitors pair
    return (
        '<rect x="86" y="64" width="98" height="156" rx="3" fill="#161614"/>'
        '<rect x="216" y="64" width="98" height="156" rx="3" fill="#161614"/>'
        '<circle cx="135" cy="96" r="14" fill="#D8D4CA"/><circle cx="135" cy="96" r="5" fill="#E04819"/>'
        '<circle cx="135" cy="164" r="32" fill="#D8D4CA"/><circle cx="135" cy="164" r="11" fill="#161614"/>'
        '<circle cx="265" cy="96" r="14" fill="#D8D4CA"/><circle cx="265" cy="96" r="5" fill="#E04819"/>'
        '<circle cx="265" cy="164" r="32" fill="#D8D4CA"/><circle cx="265" cy="164" r="11" fill="#161614"/>'
    )


def _input_svg(pid: str) -> str:
    if pid == "in-01":  # Mouse
        return (
            '<rect x="150" y="58" width="100" height="168" rx="46" fill="#FAF9F5" stroke="#161614" stroke-width="2.4"/>'
            '<line x1="200" y1="58" x2="200" y2="122" stroke="#161614" stroke-width="1.8"/>'
            '<line x1="150" y1="122" x2="250" y2="122" stroke="#161614" stroke-width="1.5"/>'
            '<rect x="194" y="78" width="12" height="28" rx="4" fill="#E04819" stroke="#161614" stroke-width="1.5"/>'
            '<circle cx="200" cy="176" r="4" fill="#161614"/>'
        )
    if pid == "in-02":  # Trackball
        return (
            '<rect x="128" y="64" width="144" height="158" rx="18" fill="#D8D4CA" stroke="#161614" stroke-width="2.2"/>'
            '<circle cx="200" cy="128" r="42" fill="#161614"/>'
            '<circle cx="200" cy="128" r="32" fill="#E04819"/>'
            '<circle cx="188" cy="116" r="7" fill="#FAF9F5" fill-opacity="0.45"/>'
            '<rect x="142" y="182" width="52" height="26" rx="2" fill="#FAF9F5" stroke="#161614" stroke-width="1.6"/>'
            '<rect x="206" y="182" width="52" height="26" rx="2" fill="#FAF9F5" stroke="#161614" stroke-width="1.6"/>'
        )
    if pid == "in-03":  # Deskmat
        return (
            '<rect x="52" y="84" width="296" height="122" rx="3" fill="#161614"/>'
            '<rect x="58" y="90" width="284" height="110" rx="2" fill="none" stroke="#66645E" stroke-width="1.2" stroke-dasharray="4 3"/>'
            '<line x1="82" y1="110" x2="82" y2="180" stroke="#E04819" stroke-width="2"/>'
            '<text x="94" y="150" font-family="monospace" font-size="13" fill="#FAF9F5">CORDURA // 900x400x4</text>'
        )
    if pid == "in-04":  # Pen tablet
        return (
            '<rect x="64" y="76" width="256" height="136" rx="4" fill="#D8D4CA" stroke="#161614" stroke-width="2.2"/>'
            '<rect x="104" y="90" width="202" height="108" fill="#FAF9F5" stroke="#161614" stroke-width="1.5"/>'
            '<circle cx="84" cy="108" r="6" fill="#E04819"/>'
            '<rect x="78" y="128" width="12" height="32" rx="2" fill="#161614"/>'
            '<line x1="258" y1="204" x2="340" y2="96" stroke="#161614" stroke-width="7" stroke-linecap="round"/>'
            '<line x1="258" y1="204" x2="266" y2="193" stroke="#E04819" stroke-width="4"/>'
        )
    # in-05 3D Space Controller
    return (
        '<ellipse cx="200" cy="172" rx="76" ry="34" fill="#D8D4CA" stroke="#161614" stroke-width="2.2"/>'
        '<rect x="158" y="106" width="84" height="54" rx="14" fill="#161614"/>'
        '<ellipse cx="200" cy="106" rx="42" ry="16" fill="#32322E" stroke="#161614" stroke-width="2"/>'
        '<circle cx="200" cy="106" r="10" fill="#E04819"/>'
    )


def _display_svg(pid: str) -> str:
    if pid in ("dp-01", "dp-02"):
        w, h = (244, 138) if pid == "dp-01" else (206, 128)
        x = (400 - w) // 2
        y = 58
        return (
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2" fill="#161614"/>'
            f'<rect x="{x+8}" y="{y+8}" width="{w-16}" height="{h-20}" fill="#FAF9F5"/>'
            f'<line x1="{x+20}" y1="{y+30}" x2="{x+110}" y2="{y+30}" stroke="#E04819" stroke-width="4"/>'
            f'<rect x="{x+20}" y="{y+46}" width="{w-40}" height="10" fill="#D8D4CA"/>'
            f'<rect x="{x+20}" y="{y+64}" width="{w-75}" height="10" fill="#D8D4CA"/>'
            f'<rect x="184" y="{y+h}" width="32" height="28" fill="#D8D4CA" stroke="#161614" stroke-width="1.8"/>'
            f'<rect x="148" y="{y+h+28}" width="104" height="8" rx="1" fill="#161614"/>'
        )
    if pid == "dp-03":  # TB4 Dock
        ports = "".join(f'<rect x="{84 + i*30}" y="136" width="18" height="10" rx="2" fill="#E04819" if i==0 else "#FAF9F5"/>' for i in range(7))
        ports = "".join(
            f'<rect x="{86 + i*32}" y="140" width="20" height="9" rx="2" fill="{"#E04819" if i==0 else "#FAF9F5"}"/>'
            for i in range(7)
        )
        return (
            '<rect x="64" y="106" width="272" height="68" rx="3" fill="#161614"/>'
            '<line x1="64" y1="118" x2="336" y2="118" stroke="#66645E" stroke-width="1.5"/>'
            f'{ports}'
            '<text x="86" y="166" font-family="monospace" font-size="10" fill="#D8D4CA">TB4 // 40Gbps // 98W PD</text>'
        )
    if pid == "dp-04":  # Lightbar
        return (
            '<rect x="64" y="96" width="272" height="14" rx="2" fill="#161614"/>'
            '<polygon points="74,110 326,110 356,216 44,216" fill="#E04819" fill-opacity="0.14"/>'
            '<rect x="182" y="84" width="36" height="14" fill="#D8D4CA" stroke="#161614" stroke-width="1.8"/>'
            '<circle cx="200" cy="196" r="22" fill="#FAF9F5" stroke="#161614" stroke-width="2"/>'
            '<circle cx="200" cy="196" r="10" fill="#E04819"/>'
        )
    # dp-05 USB4 Cable
    return (
        '<circle cx="200" cy="144" r="56" fill="none" stroke="#161614" stroke-width="10"/>'
        '<circle cx="200" cy="144" r="44" fill="none" stroke="#D8D4CA" stroke-width="4"/>'
        '<rect x="92" y="176" width="38" height="18" rx="2" fill="#E04819" stroke="#161614" stroke-width="1.8"/>'
        '<rect x="270" y="176" width="38" height="18" rx="2" fill="#E04819" stroke="#161614" stroke-width="1.8"/>'
    )


def _power_svg(pid: str) -> str:
    if pid == "pw-01":  # GaN 140W
        return (
            '<rect x="128" y="64" width="144" height="156" rx="4" fill="#FAF9F5" stroke="#161614" stroke-width="2.4"/>'
            '<rect x="148" y="84" width="104" height="44" fill="#161614"/>'
            '<text x="160" y="112" font-family="monospace" font-size="18" fill="#E04819">140.0 W</text>'
            '<rect x="150" y="150" width="22" height="10" rx="3" fill="#161614"/>'
            '<rect x="186" y="150" width="22" height="10" rx="3" fill="#161614"/>'
            '<rect x="222" y="150" width="22" height="10" rx="3" fill="#E04819"/>'
            '<rect x="164" y="178" width="72" height="14" rx="2" fill="#D8D4CA" stroke="#161614" stroke-width="1.5"/>'
        )
    if pid == "pw-02":  # Powerbank
        return (
            '<rect x="132" y="54" width="136" height="176" rx="6" fill="#161614"/>'
            '<rect x="146" y="72" width="108" height="58" rx="2" fill="#2A2A26"/>'
            '<text x="162" y="106" font-family="monospace" font-size="20" fill="#FAF9F5">99%</text>'
            '<text x="162" y="122" font-family="monospace" font-size="10" fill="#E04819">100W PD OUT</text>'
            '<rect x="156" y="160" width="88" height="4" fill="#E04819"/>'
            '<rect x="156" y="174" width="88" height="4" fill="#66645E"/>'
        )
    if pid == "pw-03":  # Soldering iron
        return (
            '<rect x="76" y="132" width="132" height="24" rx="4" fill="#161614"/>'
            '<rect x="108" y="137" width="46" height="14" fill="#FAF9F5"/>'
            '<text x="112" y="148" font-family="monospace" font-size="10" fill="#E04819">350C</text>'
            '<rect x="208" y="138" width="84" height="12" fill="#D8D4CA" stroke="#161614" stroke-width="1.6"/>'
            '<polygon points="292,138 326,144 292,150" fill="#E04819" stroke="#161614" stroke-width="1.5"/>'
        )
    if pid == "pw-04":  # Screwdriver kit
        bits = "".join(
            f'<rect x="{108 + c*24}" y="{96 + r*30}" width="12" height="20" rx="1" fill="{"#E04819" if r==0 and c==0 else "#161614"}"/>'
            for r in range(3) for c in range(8)
        )
        return (
            '<rect x="86" y="74" width="228" height="140" rx="4" fill="#D8D4CA" stroke="#161614" stroke-width="2.2"/>'
            f'{bits}'
        )
    # pw-05 NVMe enclosure
    return (
        '<rect x="86" y="102" width="228" height="82" rx="4" fill="#161614"/>'
        + "".join(f'<line x1="106" y1="{118+i*12}" x2="274" y2="{118+i*12}" stroke="#66645E" stroke-width="3"/>' for i in range(5))
        + '<circle cx="294" cy="143" r="5" fill="#E04819"/>'
    )


def render_svg(product: dict) -> str:
    pid = product["id"]
    cat = product["category"]
    if cat == "keyboards":
        body = _keyboard_svg(pid)
    elif cat == "audio":
        body = _audio_svg(pid)
    elif cat == "input":
        body = _input_svg(pid)
    elif cat == "display":
        body = _display_svg(pid)
    else:
        body = _power_svg(pid)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 280" width="400" height="280">
  <rect width="400" height="280" fill="#EAE7DF"/>
  <g stroke="#D5D2C8" stroke-width="1">
    <line x1="40" y1="0" x2="40" y2="280"/>
    <line x1="360" y1="0" x2="360" y2="280"/>
    <line x1="0" y1="36" x2="400" y2="36"/>
    <line x1="0" y1="244" x2="400" y2="244"/>
  </g>
  <text x="16" y="24" font-family="monospace" font-size="11" fill="#66645E">{product["sku"]}</text>
  <text x="384" y="24" text-anchor="end" font-family="monospace" font-size="11" fill="#66645E">{product["category"].upper()}</text>
  {body}
  <text x="16" y="264" font-family="monospace" font-size="10" fill="#66645E">MODUL // SPEC RENDER</text>
  <circle cx="378" cy="260" r="3.5" fill="#E04819"/>
</svg>
'''


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for product in PRODUCTS:
        target = OUT_DIR / f"{product['id']}.svg"
        target.write_text(render_svg(product), encoding="utf-8")
    print(f"Generated {len(PRODUCTS)} SVG images in {OUT_DIR}")


if __name__ == "__main__":
    main()
