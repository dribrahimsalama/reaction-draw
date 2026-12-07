<!-- Modified by Codex for Ibrahim Salama, 2026-12-06: opt-in teaching arrow styles. -->
# Opt-in electron-arrow styles

All keys go in the input `style` object. Omitting them retains v1.1.0 rendering.

`electron_arrow_head_scale`: positive numeric multiplier of the original eight-line-width electron head; default `1.0`. Set `2.0` for twice the head length and barb width. Reaction heads are unchanged.

`electron_arrow_continuous`: boolean, default `false`. For solid-headed electron arrows, `true` emits one connected shaft outline instead of separate tessellation bars. It removes raster seams, not chemical endpoint clearances. There is no electron-arrow label-gap mask in this version. Hollow and angled head modes retain their native shaft.

`electron_arrow_color`, `reaction_arrow_color`, `condition_text_color`, `title_text_color`: six-digit `#RRGGBB` strings, each default `#000000`. Colour validators still reject any arrow whose exported paint differs from the requested value. Conditions and panel titles remain native editable captions.

`electron_arrow_line_width_pt`: positive finite number in points; omitted/default `null` inherits `line_width_pt` (explicit JSON null is invalid). It changes only electron shafts. Head length remains independent of this width: setting width to 1.3 times the bond line and head scale to 2 doubles the original head without a further 1.3 multiplier. Native CDXML stores LineWidth and compensated HeadSize.

