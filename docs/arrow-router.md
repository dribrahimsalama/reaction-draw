<!-- Modified by Codex for Ibrahim Salama, 2026-12-07. SPDX-License-Identifier: Apache-2.0 -->
# Deterministic electron-arrow router (experimental)

Enable with `"style": {"electron_arrow_router": true}`. It defaults to false. Existing arrow-style colour, stroke and continuous-shaft options remain available. No service, model, random seed or external image generator is used at runtime.

`scripts/octet/arrow_router.ts` implements pure geometry: exact source seats, label-edge targets, cubic controls, ordered side/curvature candidates, a 0.6-bond minimum chord, chord/bond/export-dependent head length, and species/plus seats. The adapter supplies measured glyph, bond, mark, caption and previously routed arrow obstacles. Candidate ties retain enumeration order. Curvatures are selected from 0.35, 0.40, 0.45 and 0.50. Label-facing end tangents retain the requested maximum normal displacement through a deterministic scalar solve.

The adapter rotates reacting species in 30-degree increments using the free valence direction, aligns reactive atoms, separates full bounding boxes, and seats plus signs within the native checker's common-height band. It lays connected panels left to right, reserves horizontal reaction-arrow/condition space, and wraps whole connected groups when their combined width exceeds the double-column limit. A group wider than the limit is not squeezed into a vertical reaction arrow. A bounded collision-triggered spacing search uses factors 1.25 and 1.5; persistent collisions are returned as backend problems. Receiving atoms are labelled automatically by the compiler; this is reflected in the resolved chemical display, not added as hand-written input hints.

Cubic electron arrows are saved using Octet's native editable pen-curve representation with `HalfLeft`/`HalfRight` or full heads. Straight reaction arrows remain native CDXML `arrow` objects. Electron arrows are CDXML `curve` objects, not circular `arrow` objects; consumers requiring every electron arrow to be an XML `arrow` must account for this representation difference. Their controls survive CDXML save/reload. SVG/PNG use the same cubic geometry. The semantic backend report classifies these headed curves as fishhooks or electron-pair arrows for the existing validators.

The new path owns its spacing search. It does not invoke the legacy short-hook/per-input layout retry system. All native checks still run after drawing. `check_rules.py`, its thresholds, overlap rules and warning conditions are unchanged.

## Known constraints and failure reporting

The exact-anchor requirements can conflict with the existing strict overlap checks. Two homolysis arrows share the exact bond-midpoint tail and therefore touch. A tail beginning at the centre of a drawn radical dot necessarily overlaps that dot. The native checker has no exception for these contacts. This implementation does not remove them from the checked SVG, add exemptions or lower thresholds. Such results must be reported as failures.

If no permitted target seat gives a 0.6-bond chord, the adapter retains an inspectable best-effort cubic and records `R-2 NOT MET` plus its measured chord. This is an explicit rule failure, not a successful route. Nonzero collision costs likewise remain in `report.routes`/`report.problems`. This branch is a review prototype; consult the pilot report for measured outcomes and all remaining findings before using its figures.

The pilot still has native endpoint-direction findings in addition to the exact-anchor overlap conflicts. Those are unresolved limitations of the current candidate grid, not proven impossibilities. Passing the 47 legacy tests and 16 new geometry/compiler tests does not establish that the four new mechanism figures pass their native checks. The local pilot retains all failed outputs and native findings; it uses no hand-edited layout inputs.

## Tests and build

Run the existing Python unit/lock tests and `python tests/run_regression.py --out OUTPUT -j 4` as before. The existing suite comprises 36 rendering cases, 10 style tests and one lock test (47 cases total).

The new compiler tests run with `python -m unittest discover -s tests -p test_arrow_router_metadata.py -v`.

Run pure router tests with:

```
node tests/run_arrow_router.mjs --node-modules PATH_TO_NODE_MODULES --out PATH_TO_TEMP_ROUTER_TESTS.mjs
```

Rebuild the shipped backend using the existing `scripts/octet/build.mjs` command and its pinned Octet checkout. No Octet upstream source or installed plugin is modified.
