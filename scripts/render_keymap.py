"""Render the Lily58 ZMK keymap as self-contained SVG diagrams.

Run from anywhere with: python scripts/render_keymap.py
The drawings are generated from config/lily58.keymap.
"""

from __future__ import annotations

import html
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
KEYMAP = ROOT / "config" / "lily58.keymap"
OUTPUT = ROOT / "docs" / "keymap"
LAYERS = [
    ("base_layer", "BASE"),
    ("nav_layer", "NAV"),
    ("sym_layer", "SYM"),
    ("adjust_layer", "ADJ"),
    ("mouse_layer", "MOUSE"),
]
WIDTH = 1200
HEIGHT = 520
KEY_WIDTH = 74
KEY_HEIGHT = 62
ROWS = [12, 12, 12, 14, 8]
Y_POSITIONS = [88, 166, 244, 322, 410]
X_POSITIONS = [
    [42 + 82 * i for i in range(6)] + [696 + 82 * i for i in range(6)],
    [42 + 82 * i for i in range(6)] + [696 + 82 * i for i in range(6)],
    [42 + 82 * i for i in range(6)] + [696 + 82 * i for i in range(6)],
    [42 + 82 * i for i in range(7)] + [614 + 82 * i for i in range(7)],
    [230 + 82 * i for i in range(4)] + [650 + 82 * i for i in range(4)],
]

PALETTE = {
    "normal": ("#25334a", "#516782"),
    "inherited": ("#172235", "#38475e"),
    "layer": ("#885826", "#d59b5c"),
    "shortcut": ("#543b73", "#a67dce"),
    "function": ("#294b77", "#6e9cd0"),
    "navigation": ("#225b59", "#64afa8"),
    "number": ("#31526c", "#75a9c8"),
    "media": ("#66562d", "#ad9654"),
    "system": ("#743a45", "#c77b86"),
    "mouse": ("#65476d", "#b38bbd"),
    "none": ("#121b2a", "#304057"),
}

LAYER_HINTS = {
    "BASE": "QWERTY · Espacio en ambas manos",
    "NAV": "Mantén Tab/NAV · Espacio derecho: Enter · F1–F12 en la fila superior",
    "SYM": "Toque: Esc · mantener: SYM, con el segundo pulgar derecho",
    "ADJ": "SYM + Espacio izquierdo",
    "MOUSE": "Mantén B para mover el ratón y hacer clic",
}

KEY_NAMES = {
    "ESC": "Esc",
    "TAB": "Tab",
    "SPACE": "Espacio",
    "RET": "Enter",
    "ENTER": "Enter",
    "BSPC": "Borrar",
    "BACKSPACE": "Borrar",
    "DEL": "Supr",
    "LCTRL": "Ctrl",
    "LALT": "Alt",
    "LGUI": "Win",
    "LSHFT": "Shift",
    "LEFT_SHIFT": "Shift",
    "RSHFT": "Shift der.",
    "HOME": "Inicio",
    "END": "Fin",
    "UP": "↑",
    "DOWN": "↓",
    "LEFT": "←",
    "RIGHT": "→",
    "PG_UP": "Re Pág",
    "PG_DN": "Av Pág",
    "C_MUTE": "Silencio",
    "C_VOL_DN": "Vol −",
    "C_VOL_UP": "Vol +",
    "C_PREV": "Anterior",
    "C_NEXT": "Siguiente",
    "C_PP": "Pausa",
    "MINUS": "−",
    "PLUS": "+",
    "EQUAL": "=",
    "EXCL": "!",
    "AT": "@",
    "HASH": "#",
    "DLLR": "$",
    "PRCNT": "%",
    "CARET": "^",
    "AMPS": "&",
    "ASTRK": "*",
    "LPAR": "(",
    "RPAR": ")",
    "UNDER": "_",
    "LBKT": "[",
    "RBKT": "]",
    "LBRC": "{",
    "RBRC": "}",
    "BSLH": "\\",
    "SEMI": ";",
    "SQT": "'",
    "COMMA": ",",
    "DOT": ".",
    "FSLH": "/",
}

SHORTCUTS = {
    "LC(Z)": ("Ctrl+Z", "Deshacer"),
    "LC(X)": ("Ctrl+X", "Cortar"),
    "LC(C)": ("Ctrl+C", "Copiar"),
    "LC(V)": ("Ctrl+V", "Pegar"),
    "LC(Y)": ("Ctrl+Y", "Rehacer"),
    "LA(TAB)": ("Alt+Tab", "Ventana"),
    "LS(LA(TAB))": ("Alt+Shift", "Tab ←"),
    "LC(TAB)": ("Ctrl+Tab", "Pestaña"),
    "LS(LC(TAB))": ("Ctrl+Shift", "Tab ←"),
    "LA(F4)": ("Alt+F4", "Cerrar"),
    "LG(LS(S))": ("Win+Shift", "S · Captura"),
    "LG(D)": ("Win+D", "Escritorio"),
    "RA(N)": ("AltGr+N", "Ñ"),
}

def parse_layers(source: str) -> dict[str, list[str]]:
    """Read only the keymap's layer bindings, preserving their position order."""
    source = re.sub(r"/\*.*?\*/", "", source, flags=re.S)
    source = re.sub(r"//[^\n]*", "", source)
    layers: dict[str, list[str]] = {}
    for node_name, display_name in LAYERS:
        match = re.search(rf"\b{node_name}\s*\{{(.*?)\n\s*\}};", source, re.S)
        if not match:
            raise ValueError(f"Missing layer: {node_name}")
        bindings_match = re.search(r"\bbindings\s*=\s*<(.*?)>;", match.group(1), re.S)
        if not bindings_match:
            raise ValueError(f"Missing bindings in {node_name}")
        block = bindings_match.group(1)
        starts = list(re.finditer(r"&[A-Za-z_][A-Za-z0-9_]*", block))
        bindings = [
            " ".join(block[start.start() : (starts[i + 1].start() if i + 1 < len(starts) else len(block))].split())
            for i, start in enumerate(starts)
        ]
        if len(bindings) != 58:
            raise ValueError(f"{display_name} has {len(bindings)} keys; expected 58")
        layers[display_name] = bindings
    return layers


def physical_keys() -> list[tuple[float, float, float, float]]:
    """Approximate the Lily58's 58-key geometry for a readable diagram."""
    positions = [
        (float(x), float(y), float(KEY_WIDTH), float(KEY_HEIGHT))
        for count, xs, y in zip(ROWS, X_POSITIONS, Y_POSITIONS, strict=True)
        for x in xs[:count]
    ]
    if len(positions) != 58:
        raise ValueError(f"Diagram geometry has {len(positions)} keys; expected 58")
    return positions


def describe(binding: str) -> tuple[str, str, str]:
    """Return a short top label, optional second label, and color category."""
    if binding == "&mt RSHFT CAPS":
        return "Bloq Mayús", "Shift hold", "layer"
    if binding.startswith("&lt "):
        _, layer, tap = binding.split()
        return KEY_NAMES.get(tap, tap), f"{layer} hold", "layer"
    if binding.startswith("&mo "):
        return binding.split()[1], "mantener", "layer"
    if binding.startswith("&n_enye "):
        return "N", "Ñ hold", "layer"
    if binding.startswith("&kp "):
        key = binding[4:]
        if key in SHORTCUTS:
            first, second = SHORTCUTS[key]
            return first, second, "shortcut"
        if re.fullmatch(r"F(?:[1-9]|1[0-9]|2[0-4])", key):
            return key, "", "function"
        if key.startswith("KP_"):
            keypad = key[3:].replace("N", "", 1)
            keypad = {"PLUS": "+", "MINUS": "−", "MULTIPLY": "×"}.get(keypad, keypad)
            return f"Num {keypad}", "", "number"
        label = KEY_NAMES.get(key, key)
        if key in {"UP", "DOWN", "LEFT", "RIGHT", "HOME", "END", "PG_UP", "PG_DN", "DEL"}:
            return label, "", "navigation"
        if key.startswith("C_"):
            return label, "", "media"
        return label, "", "normal"
    if binding.startswith("&bt "):
        command = binding[4:]
        if command.startswith("BT_SEL "):
            return "BT " + command.split()[-1], "perfil", "system"
        return {"BT_CLR": ("BT borrar", ""), "BT_NXT": ("BT sig.", ""), "BT_PRV": ("BT ant.", "")}.get(command, (command, "")) + ("system",)
    if binding.startswith("&out "):
        return {"OUT_USB": "USB", "OUT_BLE": "BLE", "OUT_TOG": "USB/BLE"}.get(binding[5:], binding[5:]), "", "system"
    if binding.startswith("&mmv "):
        direction = binding.split()[-1].removeprefix("MOVE_")
        return "Ratón", {"UP": "↑", "DOWN": "↓", "LEFT": "←", "RIGHT": "→"}.get(direction, direction), "mouse"
    if binding.startswith("&mkp "):
        return ("Clic izq." if binding.endswith("LCLK") else "Clic der."), "", "mouse"
    if binding.startswith("&tog "):
        return binding[5:], "alternar", "layer"
    return {
        "&sys_reset": ("Reset", "", "system"),
        "&bootloader": ("Flashear", "", "system"),
        "&gif": ("GIF", "", "shortcut"),
        "&none": ("—", "", "none"),
    }.get(binding, (binding, "", "normal"))


def svg_key(
    x: float,
    y: float,
    width: float,
    height: float,
    binding: str,
    fallback_binding: str | None,
) -> str:
    inherited = binding == "&trans"
    effective = (fallback_binding or "") if inherited else binding
    primary, secondary, category = describe(effective) if effective else ("↳", "hereda", "inherited")
    if inherited:
        category = "inherited"
    fill, stroke = PALETTE[category]
    tooltip = ("Heredada de BASE: " + effective if fallback_binding else "Transparente: usa la capa inferior activa") if inherited else binding
    label_color = "#b7c6d9" if inherited else "#ffffff"
    second_color = "#91a7be" if inherited else "#e2eaf4"
    center = x + width / 2
    text_y = y + (27 if secondary else 37)
    elements = [
        f'<g><title>{html.escape(tooltip)}</title>',
        f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="9" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>',
        f'<text x="{center}" y="{text_y}" text-anchor="middle" font-size="12" font-weight="700" fill="{label_color}">{html.escape(primary)}</text>',
    ]
    if secondary:
        elements.append(f'<text x="{center}" y="{y + 46}" text-anchor="middle" font-size="10" fill="{second_color}">{html.escape(secondary)}</text>')
    if inherited:
        elements.append(f'<text x="{x + width - 8}" y="{y + 14}" text-anchor="end" font-size="12" fill="#7290ae">↳</text>')
    elements.append("</g>")
    return "".join(elements)


def panel(
    layer_name: str,
    bindings: list[str],
    base: list[str],
    positions: list[tuple[float, float, float, float]],
    y_offset: int = 0,
) -> str:
    pieces = [f'<g transform="translate(0,{y_offset})">']
    pieces.append(f'<rect width="{WIDTH}" height="{HEIGHT}" fill="#0c1524"/>')
    pieces.append(f'<text x="42" y="39" font-size="26" font-weight="700" fill="#f3f7fc">Lily58 · {layer_name}</text>')
    pieces.append(f'<text x="42" y="63" font-size="12" fill="#aebfd2">{html.escape(LAYER_HINTS[layer_name])}</text>')
    pieces.append('<text x="1158" y="42" text-anchor="end" font-size="12" fill="#aebfd2">Gris ↳ = tecla transparente</text>')
    for index, ((x, y, width, height), binding) in enumerate(zip(positions, bindings, strict=True)):
        fallback = base[index] if layer_name in {"NAV", "SYM", "MOUSE"} else None
        pieces.append(svg_key(x, y, width, height, binding, fallback))
    pieces.append('<text x="42" y="494" font-size="11" fill="#9db1c7">Fuente: config/lily58.keymap · Gris = hereda la tecla de una capa inferior.</text>')
    pieces.append("</g>")
    return "\n".join(pieces)


def svg_document(contents: str, height: int, title: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" viewBox="0 0 {WIDTH} {height}" role="img" aria-label="{html.escape(title)}">\n'
        '<style>text { font-family: Segoe UI, Inter, Arial, sans-serif; }</style>\n'
        + contents
        + "\n</svg>\n"
    )


def html_gallery() -> str:
    buttons = "\n".join(
        f'<button type="button" data-file="{name.lower()}.svg" data-title="{name}">{i}. {name}</button>'
        for i, (_, name) in enumerate(LAYERS, 1)
    )
    return f'''<!doctype html>
<html lang="es">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Capas Lily58</title>
<style>
  body {{ margin: 0; background: #0c1524; color: #f3f7fc; font: 16px Segoe UI, Arial, sans-serif; }}
  main {{ max-width: 1200px; margin: auto; padding: 24px; }}
  h1 {{ margin: 0 0 8px; }}
  p {{ color: #aebfd2; }}
  nav {{ display: flex; flex-wrap: wrap; gap: 8px; margin: 24px 0 10px; }}
  button {{ background: #25334a; border: 1px solid #516782; border-radius: 8px; color: #fff; padding: 10px 16px; cursor: pointer; font: inherit; }}
  button[aria-pressed="true"] {{ background: #885826; border-color: #d59b5c; }}
  img {{ width: 100%; height: auto; border: 1px solid #38475e; border-radius: 12px; }}
  a {{ color: #9cc9ff; }}
</style>
<main>
  <h1>Capas de la Lily58</h1>
  <p>Selecciona una capa o usa las teclas 1–5. Las teclas grises heredan otra capa. Haz clic en el dibujo para abrir el SVG.</p>
  <nav aria-label="Capas">{buttons}</nav>
  <a id="open-svg" href="base.svg"><img id="diagram" src="base.svg" alt="Capa BASE de la Lily58"></a>
  <p><a href="overview.svg">Ver las cinco capas juntas</a></p>
</main>
<script>
  const buttons = [...document.querySelectorAll('button[data-file]')];
  const diagram = document.querySelector('#diagram');
  const openSvg = document.querySelector('#open-svg');
  function select(button) {{
    buttons.forEach(item => item.setAttribute('aria-pressed', String(item === button)));
    diagram.src = button.dataset.file;
    diagram.alt = `Capa ${{button.dataset.title}} de la Lily58`;
    openSvg.href = button.dataset.file;
  }}
  buttons.forEach(button => button.addEventListener('click', () => select(button)));
  document.addEventListener('keydown', event => {{
    if (/^[1-5]$/.test(event.key)) select(buttons[Number(event.key) - 1]);
  }});
  select(buttons[0]);
</script>
</html>
'''


def main() -> None:
    layers = parse_layers(KEYMAP.read_text(encoding="utf-8"))
    positions = physical_keys()
    OUTPUT.mkdir(parents=True, exist_ok=True)
    base = layers["BASE"]
    for _, name in LAYERS:
        svg = svg_document(panel(name, layers[name], base, positions), HEIGHT, f"Lily58, capa {name}")
        (OUTPUT / f"{name.lower()}.svg").write_text(svg, encoding="utf-8")
    all_panels = "\n".join(panel(name, layers[name], base, positions, i * HEIGHT) for i, (_, name) in enumerate(LAYERS))
    (OUTPUT / "overview.svg").write_text(svg_document(all_panels, HEIGHT * len(LAYERS), "Todas las capas de la Lily58"), encoding="utf-8")
    (OUTPUT / "index.html").write_text(html_gallery(), encoding="utf-8")
    print(f"Generated {len(LAYERS)} SVG diagrams, overview.svg and index.html in {OUTPUT}")


if __name__ == "__main__":
    main()
