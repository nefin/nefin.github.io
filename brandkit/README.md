# NEFIN — Brand kit

Logos of NEFIN, the Center for Research in Financial Economics of the University of São Paulo.
Proof sheet with every version: [`sheet_gelasio.png`](sheet_gelasio.png).

## Files

NEFIN has two logos, which are never placed side by side:
- the **logo**: "NEFIN", a gold rule and the descriptor;
- the **symbol**: the short logo, a square with the N.

Each logo comes in four color versions and three formats:

| Folder | Use |
|---|---|
| `svg/` | web, and editing in Inkscape, Illustrator or Figma |
| `pdf/` | LaTeX (`\includegraphics`), print, and documents |
| `png/` | slides and documents that do not accept vectors (2000 px wide, transparent background) |

| Logo | File | When to use |
|---|---|---|
| Logo | `nefin-logo_*` | default choice: posters, title slides, letterheads, reports |
| Logo without descriptor | `nefin-logo-no-descriptor_*` | small sizes, where the descriptor would be unreadable; next to other institutions' logos |
| Symbol (short logo) | `nefin-symbol_*` | website icon (favicon), social media avatars, app icons, slide corners |

The symbol does not go next to the word "NEFIN", because the N would repeat. Where the name is already written,
use the logo alone. Use the symbol only when it stands by itself.

| Version | Background |
|---|---|
| `_color` | white or light |
| `_reversed` | NEFIN blue or dark |
| `_black` | one-color print, light background |
| `_white` | one-color print, dark background or photo |

All files have a transparent background. On the proof sheet, each version is shown on the background it is meant for.

## Colors

| Name | Hex | RGB | Role |
|---|---|---|---|
| NEFIN blue (USP blue) | `#003082` | 0, 48, 130 | the word NEFIN, symbol |
| Dark blue | `#00204f` | 0, 32, 79 | dark backgrounds |
| Gold | `#C8963E` | 200, 150, 62 | the rule under NEFIN and the symbol bar only; never for text on white |
| Gray | `#374151` | 55, 65, 81 | descriptor |

These are the colors of the website (`static/css/main.css`).

## Type

- **Logo:** Gelasio Bold (NEFIN) and Gelasio Regular (descriptor). The text in the files is already converted to
  outlines, so the logos do not need the font installed.
- Gelasio is free (SIL Open Font License; `fonts/OFL.txt`) and has the same metrics as Georgia, the serif of the
  website. Use either one for headings in material that accompanies the logo.
- Tracking of "NEFIN": −0.02 em.

## Usage

- **Clear space:** keep empty space around the logo of at least half the height of the letters of "NEFIN" (the margin
  already built into the files). Around the symbol, keep a quarter of its side.
- **Minimum size:** logo 40 mm wide in print or 200 px on screen; below that, use the logo without the descriptor.
  Symbol 16 px (screen) or 6 mm (print).
- **Do not:**
  - stretch or compress the logo;
  - recolor it outside the four versions;
  - add shadows or outlines;
  - rewrite the word "NEFIN" in another font;
  - place the color version on a busy photo;
  - put the symbol next to the word "NEFIN".

## Regenerating

```bash
python3 brandkit/build.py              # Gelasio (default): svg/, pdf/, png/ and sheet_gelasio.png
python3 brandkit/build.py --sheet-only # proof sheet only
```

This needs Python with `fontTools`, plus `inkscape` on the PATH for the PDF and PNG exports. All the geometry is in
`build.py`.

Logo:
- gold rule as wide as "NEFIN", 0.085 of the letter height thick, at 0.22 of the letter height below the baseline;
- descriptor sized so that its first line is exactly as wide as "NEFIN".

Symbol:
- 64 grid with corner radius 8;
- N with its cap top at 17 and cap height 30;
- bar at 50, 3 high, as wide as the N.

## History

The NEFIN logo used to be a sound waveform with "nefin / FEA-USP" (`static/img/logos/logo_horizontal_*.png`). That
logo is retired. This kit (2026-11-10) builds on the redesigned website:
- the "NEFIN" of the navbar, in blue `#003082`;
- the favicon square with the gold bar.

The symbol uses the serif N of the logo instead of the favicon's geometric N. A first version combined symbol + NEFIN in
horizontal and stacked lockups; it was dropped because the N repeated. The gold rule under NEFIN carries the symbol's
bar into the logo. Gelasio replaces Georgia because it is free to redistribute. The descriptor follows the old website. The reasons for each choice are in
[`docs/VISUAL_IDENTITY.md`](../docs/VISUAL_IDENTITY.md).

Not done yet: the website itself still uses the old favicon (geometric N) and the navbar text "NEFIN".
