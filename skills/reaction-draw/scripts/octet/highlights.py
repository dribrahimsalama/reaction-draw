"""Render atom/species highlight boxes and labels onto figure.svg and figure.cdxml."""

import html as _html
import re

_SUB_SUP_RE = re.compile(r'(_\{[^}]+\}|\^\{[^}]+\})')


def _hex_to_rgb_frac(hex_color):
    h = hex_color.lstrip('#')
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


def _svg_text_spans(text, base_size):
    """Convert literal text with _{...} and ^{...} into SVG tspan markup."""
    parts = _SUB_SUP_RE.split(text)
    out = []
    sub_size = base_size * 0.74
    dy_sub = base_size * 0.22
    dy_sup = -base_size * 0.30
    for part in parts:
        if not part:
            continue
        if part.startswith('_{') and part.endswith('}'):
            inner = _html.escape(part[2:-1])
            out.append('<tspan dy="%.2f" font-size="%.2fpx">%s</tspan><tspan dy="%.2f" font-size="%.2fpx"></tspan>'
                       % (dy_sub, sub_size, inner, -dy_sub, base_size))
        elif part.startswith('^{') and part.endswith('}'):
            inner = _html.escape(part[2:-1])
            out.append('<tspan dy="%.2f" font-size="%.2fpx">%s</tspan><tspan dy="%.2f" font-size="%.2fpx"></tspan>'
                       % (dy_sup, sub_size, inner, -dy_sup, base_size))
        else:
            out.append(_html.escape(part))
    return ''.join(out)


def _cdxml_text_spans(text, font_size, color_idx):
    """Convert literal text with _{...} and ^{...} into CDXML <s> elements (italic)."""
    parts = _SUB_SUP_RE.split(text)
    out = []
    for part in parts:
        if not part:
            continue
        if part.startswith('_{') and part.endswith('}'):
            out.append('<s font="1" size="%.2f" face="34" color="%d">%s</s>'
                       % (font_size, color_idx, _html.escape(part[2:-1])))
        elif part.startswith('^{') and part.endswith('}'):
            out.append('<s font="1" size="%.2f" face="66" color="%d">%s</s>'
                       % (font_size, color_idx, _html.escape(part[2:-1])))
        else:
            out.append('<s font="1" size="%.2f" face="2" color="%d">%s</s>'
                       % (font_size, color_idx, _html.escape(part)))
    return ''.join(out)


def _compute_box_pt(hl, report, bond_pt):
    """Compute (x1, y1, x2, y2) in SVG pt from report['atoms'], or fallback to layout coords."""
    atoms = report.get('atoms') or {}
    target_refs = list(hl.get('atoms') or [])
    sp_sids = set(hl.get('species_sids') or ())
    if sp_sids:
        for ref in atoms:
            if ref.rsplit(':', 1)[0] in sp_sids and ref not in target_refs:
                target_refs.append(ref)

    xs, ys = [], []
    for ref in target_refs:
        a = atoms.get(ref)
        if not a:
            continue
        lb = a.get('label_box_pt')
        if lb:
            xs += [lb[0], lb[2]]
            ys += [lb[1], lb[3]]
        else:
            x, y = a['x_pt'], a['y_pt']
            xs += [x - 1.8, x + 1.8]
            ys += [y - 1.8, y + 1.8]

    if not xs:
        return (hl['x1'] * bond_pt, hl['y1'] * bond_pt, hl['x2'] * bond_pt, hl['y2'] * bond_pt)

    pad_pt = float(hl.get('pad', 0.28)) * bond_pt
    return (min(xs) - pad_pt, min(ys) - pad_pt, max(xs) + pad_pt, max(ys) + pad_pt)


def apply_highlights(svg_text, cdxml_text, highlights, report, style, refs=None):
    """Inject highlight boxes and labels into SVG and CDXML. Returns (svg_text, cdxml_text)."""
    if not highlights:
        return svg_text, cdxml_text

    bond_pt = float((style or {}).get('bond_length_pt', 14.4))
    label_pt = float((style or {}).get('font_size_pt', 10.0))
    boxes_pt = []
    for hl in highlights:
        x1, y1, x2, y2 = _compute_box_pt(hl, report, bond_pt)
        fill = hl.get('fill') or 'none'
        stroke = hl.get('stroke') or hl.get('color') or ('none' if fill != 'none' else '#000000')
        dashed = bool(hl.get('dashed'))
        kind = hl.get('kind', 'box')
        rx_pt = float(hl['rx']) * bond_pt if 'rx' in hl else (0.25 * bond_pt if kind == 'rounded' else 0.0)
        label = hl.get('label')
        label_color = hl.get('label_color') or (stroke if stroke != 'none' else '#000000')
        boxes_pt.append({
            'x1': x1, 'y1': y1, 'x2': x2, 'y2': y2,
            'fill': fill, 'stroke': stroke, 'dashed': dashed,
            'kind': kind, 'rx_pt': rx_pt,
            'label': label, 'label_color': label_color,
        })

    svg_out = _apply_svg(svg_text, boxes_pt, bond_pt, label_pt)
    cdxml_out = _apply_cdxml(cdxml_text, boxes_pt, report, bond_pt, label_pt, refs)
    return svg_out, cdxml_out


def _apply_svg(svg_text, boxes_pt, bond_pt, label_pt):
    m = re.search(r'<g\s+transform="scale\(([^)]+)\)">', svg_text)
    if not m:
        return svg_text
    scale = float(m.group(1))
    insert_pos = m.end()

    elems = []
    min_x, min_y = float('inf'), float('inf')
    max_x, max_y = float('-inf'), float('-inf')

    for b in boxes_pt:
        x = b['x1'] / scale
        y = b['y1'] / scale
        w = (b['x2'] - b['x1']) / scale
        h = (b['y2'] - b['y1']) / scale
        sw = (0.75 if b['dashed'] else 0.60) / scale
        dash_attr = ' stroke-dasharray="%.2f,%.2f"' % (3.0 / scale, 2.0 / scale) if b['dashed'] else ''

        if b['kind'] == 'oval':
            elems.append(
                '<ellipse cx="%.2f" cy="%.2f" rx="%.2f" ry="%.2f" fill="%s" stroke="%s" stroke-width="%.2f"%s data-role="highlight"/>'
                % (x + w / 2.0, y + h / 2.0, w / 2.0, h / 2.0, b['fill'], b['stroke'], sw, dash_attr)
            )
        else:
            rx = b['rx_pt'] / scale
            rx_attr = ' rx="%.2f" ry="%.2f"' % (rx, rx) if rx > 0 else ''
            elems.append(
                '<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f"%s fill="%s" stroke="%s" stroke-width="%.2f"%s data-role="highlight"/>'
                % (x, y, w, h, rx_attr, b['fill'], b['stroke'], sw, dash_attr)
            )

        min_x = min(min_x, b['x1'] - 2.0)
        min_y = min(min_y, b['y1'] - 2.0)
        max_x = max(max_x, b['x2'] + 2.0)
        max_y = max(max_y, b['y2'] + 2.0)

        if b['label']:
            fs_pt = label_pt * 0.75
            fs_svg = fs_pt / scale
            lx = (b['x1'] + b['x2']) / 2.0 / scale
            ly_pt = b['y1'] - 0.22 * bond_pt
            ly = ly_pt / scale
            spans = _svg_text_spans(b['label'], fs_svg)
            elems.append(
                '<text x="%.2f" y="%.2f" text-anchor="middle" font-family="Arial, Helvetica, sans-serif" '
                'font-size="%.2fpx" font-style="italic" fill="%s" data-role="highlight-label">%s</text>'
                % (lx, ly, fs_svg, b['label_color'], spans)
            )
            min_y = min(min_y, ly_pt - fs_pt - 2.0)

    group = '<g data-role="highlights">' + ''.join(elems) + '</g>'
    svg_out = svg_text[:insert_pos] + group + svg_text[insert_pos:]

    # Expand SVG viewBox, width, and height if any highlight or label extends outside
    vb_m = re.search(r'viewBox="([^"]+)"', svg_out)
    if vb_m:
        vx, vy, vw, vh = [float(v) for v in vb_m.group(1).split()]
        nx1 = min(vx, min_x)
        ny1 = min(vy, min_y)
        nx2 = max(vx + vw, max_x)
        ny2 = max(vy + vh, max_y)
        nw, nh = nx2 - nx1, ny2 - ny1
        if nx1 < vx or ny1 < vy or nx2 > vx + vw or ny2 > vy + vh:
            svg_out = svg_out[:vb_m.start()] + 'viewBox="%.2f %.2f %.2f %.2f"' % (nx1, ny1, nw, nh) + svg_out[vb_m.end():]
            svg_out = re.sub(r'width="[^"]+pt"', 'width="%.2fpt"' % nw, svg_out, count=1)
            svg_out = re.sub(r'height="[^"]+pt"', 'height="%.2fpt"' % nh, svg_out, count=1)

    return svg_out


def _cdxml_offset(cdxml_text, report, refs=None):
    """Find (dx, dy) from SVG pt coords to CDXML page coords using the first matching atom."""
    atoms = report.get('atoms') or {}
    refs = refs or report.get('refs') or []
    # Find <n ... AtomNumber="0" ... p="cx cy"> or first <n ... p="cx cy">
    n_matches = list(re.finditer(r'<n\b[^>]*\bp="([^"]+)"[^>]*>', cdxml_text))
    for nm in n_matches:
        tag = nm.group(0)
        an_m = re.search(r'\bAtomNumber="(\d+)"', tag)
        idx = int(an_m.group(1)) if an_m else None
        if idx is not None and 0 <= idx < len(refs):
            ref = refs[idx]
            a = atoms.get(ref)
            if a:
                cx, cy = [float(v) for v in nm.group(1).split()]
                return cx - a['x_pt'], cy - a['y_pt']
    return 0.0, 0.0


def _apply_cdxml(cdxml_text, boxes_pt, report, bond_pt, label_pt, refs=None):
    if not cdxml_text or '<colortable>' not in cdxml_text or '<page ' not in cdxml_text:
        return cdxml_text

    dx, dy = _cdxml_offset(cdxml_text, report, refs)

    # Count existing <color .../> entries in <colortable>
    ct_m = re.search(r'<colortable>(.*?)</colortable>', cdxml_text, re.DOTALL)
    if not ct_m:
        return cdxml_text
    existing_colors = re.findall(r'<color\b[^>]*/?>', ct_m.group(1))
    # CDXML color index is 1-based? Wait: colortable has background(0?), foreground(1?) ->
    # In Octet's CDXML: index 2 is first <color>, index 3 is second, etc. (10 entries -> indices 2..11).
    next_color_idx = 2 + len(existing_colors)
    color_map = {}
    new_colors = []

    def get_color_idx(hex_c):
        nonlocal next_color_idx
        key = hex_c.lower()
        if key not in color_map:
            r, g, b = _hex_to_rgb_frac(key)
            new_colors.append('<color r="%.4f" g="%.4f" b="%.4f" />\n' % (r, g, b))
            color_map[key] = next_color_idx
            next_color_idx += 1
        return color_map[key]

    # Find highest existing id= in CDXML so new ids don't collide
    existing_ids = [int(x) for x in re.findall(r'\bid="(\d+)"', cdxml_text)]
    next_id = max(existing_ids, default=100) + 1

    graphics = []
    for b in boxes_pt:
        x1 = b['x1'] + dx
        y1 = b['y1'] + dy
        x2 = b['x2'] + dx
        y2 = b['y2'] + dy

        if b['kind'] == 'oval':
            gtype = 'Oval'
            rect_type = ''
        else:
            gtype = 'Rectangle'
            rt_parts = []
            if b['kind'] == 'rounded':
                rt_parts.append('RoundEdge')
            if b['dashed']:
                rt_parts.append('Dashed')
            rect_type = ' RectangleType="%s"' % ' '.join(rt_parts) if rt_parts else ''

        line_type = ' LineType="Dashed"' if b['dashed'] else ''
        if b['fill'] != 'none':
            fill_idx = get_color_idx(b['fill'])
            fill_attrs = ' FillType="Solid" bgcolor="%d"' % fill_idx
        else:
            fill_attrs = ' FillType="None"'

        stroke_c = b['stroke'] if b['stroke'] != 'none' else (b['fill'] if b['fill'] != 'none' else '#000000')
        stroke_idx = get_color_idx(stroke_c)

        graphics.append(
            '<graphic id="%d" BoundingBox="%.2f %.2f %.2f %.2f" Z="0" GraphicType="%s"%s%s%s color="%d" />'
            % (next_id, x1, y1, x2, y2, gtype, rect_type, line_type, fill_attrs, stroke_idx)
        )
        next_id += 1

        if b['label']:
            l_idx = get_color_idx(b['label_color'])
            lx = (x1 + x2) / 2.0
            ly = y1 - 0.22 * bond_pt
            fs = label_pt * 0.75
            spans = _cdxml_text_spans(b['label'], fs, l_idx)
            graphics.append(
                '<t id="%d" p="%.2f %.2f" Z="82" CaptionJustification="Center" Justification="Center" '
                'InterpretChemically="no" color="%d">%s</t>'
                % (next_id, lx, ly, l_idx, spans)
            )
            next_id += 1

    out = cdxml_text
    if new_colors:
        out = out.replace('</colortable>', ''.join(new_colors) + '</colortable>', 1)
    page_m = re.search(r'<page\b[^>]*>', out)
    if page_m:
        pos = page_m.end()
        out = out[:pos] + ''.join(graphics) + out[pos:]
    return out
