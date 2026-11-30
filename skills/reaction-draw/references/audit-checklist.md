# Finished-figure audit

Compare the final figure with the source paper and its legend:

- [ ] Species, charges, and protonation states match the source; every step, including catalyst/cofactor regeneration, is shown. [features: always]
- [ ] Each curved arrow runs from the donor atom/bond to the target atom/bond, and its head matches one- or two-electron movement. [features: curved]
- [ ] All stereocenters and specified double-bond geometries match the source; the drawing is not inverted into its mirror image. [features: stereo]
- [ ] Residue names, numbers, and chain identifiers match the source and use a single consistent code style. [features: residues]
- [ ] All radicals, coordination bonds, oxidation states, and isotopes from the source are shown; explicit H atoms match the source and the input's `keep_h` settings. [features: radicals,metals,isotopes,explicit_h]

## Source-to-mechanism ledger

For paper-based, image-based, or multistep mechanisms, make a short ledger before drawing and use it for the final comparison. Add one row per panel and one row per reaction step; cite a page, scheme, figure, or text passage for each source-derived claim.

| Panel or step | Source location | Species, charges, and stereochemistry | Bond or proton changes | Curved arrows: source → target | Reviewed |
|---|---|---|---|---|---|
|  |  |  |  |  |  |

Mark facts the source does not specify as unresolved. Do not treat a passing drawing check as evidence that the mechanism matches the source. In the handoff, report drawing-check status separately from chemistry review: use `SOURCE-CHECKED` only after comparing every ledger row with the cited source; otherwise use `REVIEW-INCOMPLETE` or `NO-SOURCE` and identify what remains unchecked.
