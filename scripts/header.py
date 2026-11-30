"""Draws assets/header.svg: name and focus on the left, a live hex dump on the right.

The dump is real data, not decoration: it is the bytes of DUMP below, read
8 at a time, the way a debugger's memory view shows them.

    python3 scripts/header.py
"""

from pathlib import Path
from xml.sax.saxutils import escape

DUMP = b"its_Secret\0systems\0rust\0c++\0x86-64\0emulators\0gpu\0esp32\0ios\0web\0"
BASE = 0x00401000
ROW_BYTES = 8

W, H = 1200, 320
ACCENT = "#3ddc97"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"

# hex dump panel geometry
PX, PY, PW, PH = 700, 48, 436, 224
FONT = 15
ROW_H = 22
FIRST_ROW_Y = PY + 62


def rows(data: bytes):
    data = data.ljust(-(-len(data) // ROW_BYTES) * ROW_BYTES, b"\0")
    for i in range(0, len(data), ROW_BYTES):
        yield BASE + i, data[i : i + ROW_BYTES]


def dump_row(y: int, offset: int, chunk: bytes) -> str:
    parts = [f'<tspan class="off">{offset:08x}</tspan>  ']
    for b in chunk:
        cls = "zero" if b == 0 else "hex"
        parts.append(f'<tspan class="{cls}">{b:02x}</tspan> ')
    ascii_col = "".join(chr(b) if 32 <= b < 127 else "." for b in chunk)
    parts.append(f' <tspan class="asc">{escape(ascii_col)}</tspan>')
    return f'<text x="{PX + 16}" y="{y}" xml:space="preserve">{"".join(parts)}</text>'


def build() -> str:
    dump_rows = list(rows(DUMP))
    n = len(dump_rows)
    body = "\n    ".join(
        dump_row(FIRST_ROW_Y + i * ROW_H, off, chunk) for i, (off, chunk) in enumerate(dump_rows)
    )
    scan_top = FIRST_ROW_Y - 15
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t">
  <title id="t">its_Secret: low-level and systems developer. C, C++, Rust, x86-64, emulators and reverse engineering, plus full-stack web.</title>
  <style>
    text {{ font-family: {MONO}; }}
    .off  {{ fill: #4a5a6a; }}
    .hex  {{ fill: #a9b8c6; }}
    .zero {{ fill: #34404d; }}
    .asc  {{ fill: {ACCENT}; }}
    .scan {{ animation: scan {n * 0.75}s steps({n}) infinite; }}
    .cursor {{ animation: blink 1.1s steps(2, jump-none) infinite; }}
    @keyframes scan {{ from {{ transform: translateY(0); }} to {{ transform: translateY({n * ROW_H}px); }} }}
    @keyframes blink {{ 0% {{ opacity: 1; }} 100% {{ opacity: 0; }} }}
    @media (prefers-reduced-motion: reduce) {{ .scan, .cursor {{ animation: none; }} }}
  </style>
  <defs>
    <pattern id="dots" width="24" height="24" patternUnits="userSpaceOnUse">
      <circle cx="1" cy="1" r="1" fill="#1a222c"/>
    </pattern>
    <linearGradient id="fade" x1="0" x2="1">
      <stop offset="0" stop-color="#0b0e12" stop-opacity="1"/>
      <stop offset="0.55" stop-color="#0b0e12" stop-opacity="0.6"/>
      <stop offset="1" stop-color="#0b0e12" stop-opacity="0"/>
    </linearGradient>
  </defs>

  <rect width="{W}" height="{H}" rx="16" fill="#0b0e12"/>
  <rect width="{W}" height="{H}" rx="16" fill="url(#dots)"/>
  <rect width="{W}" height="{H}" rx="16" fill="url(#fade)"/>
  <rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="16" fill="none" stroke="#1c2430"/>

  <text x="64" y="92" font-size="15" fill="#5b6b7d">// low-level &amp; systems</text>
  <text x="64" y="156" font-size="62" font-weight="700" fill="#e6edf3">its_Secret<tspan class="cursor" fill="{ACCENT}" font-weight="400">_</tspan></text>
  <text x="64" y="200" font-size="18" fill="#a9b8c6">C · C++ · Rust · x86-64 · emulators · reversing</text>
  <text x="64" y="230" font-size="16" fill="#6b7b8c">and full-stack web when the project needs it</text>
  <text x="64" y="274" font-size="14" fill="{ACCENT}">▸ latest: rugi 0.1, a GPU immediate-mode GUI for Rust, C and C++</text>

  <rect x="{PX}" y="{PY}" width="{PW}" height="{PH}" rx="10" fill="#0e1318" stroke="#1c2430"/>
  <text x="{PX + 16}" y="{PY + 28}" font-size="{FONT}" fill="#3a4654" xml:space="preserve">offset   00 01 02 03 04 05 06 07  ascii</text>
  <line x1="{PX}" y1="{PY + 40}" x2="{PX + PW}" y2="{PY + 40}" stroke="#1c2430"/>
  <rect class="scan" x="{PX + 4}" y="{scan_top}" width="{PW - 8}" height="{ROW_H - 2}" rx="4" fill="{ACCENT}" fill-opacity="0.09"/>
  <g font-size="{FONT}">
    {body}
  </g>
</svg>
"""


if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "assets" / "header.svg"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(build(), encoding="utf-8")
    print(f"wrote {out}")
