# Artist's book: editorial prototype

This workspace is separate from the downloadable complete catalog. Source artworks are never overwritten.

`reproductions/source-copies/` contains byte-for-byte copies of selected public gallery images. Stable filenames map back to source paths and SHA-256 checksums in `selection-and-reproduction-manifest.json`.

`reproductions/corrected/` is reserved for approved reproduction adjustments. Nothing is corrected automatically. An adjusted file uses the same stable filename as its source copy; the build then uses it. Each adjustment must also be recorded with its exact parameters, reason, before/after review, and approval status.

The first proof groups work by visual compatibility. Pale horizons, pencil sketches, flower forms, figures, and animal studies have distinct page rhythms. Page groupings and their source records are in the manifest. It deliberately keeps the existing photographed paper tones pending a non-generative correction trial.

Build with the bundled Python runtime: `python scripts/build_editorial_prototype.py`. Requires Pillow, ReportLab, pypdf and the bundled Liberation font files. The output is `output/pdf/anna-parfenenkova-editorial-prototype.pdf`.

The opening letter and connective headings are editorial drafts. Quoted artwork descriptions come from the artist's existing metadata. The artist should review the opening letter before final publication.

Canva draft: https://www.canva.com/d/Qsak9ZtTLK2Dqzo . Design ID `DAHXiYQmt-Q`; editing transaction `8181307184455862363`. Draft edits need explicit approval before being committed through Canva. The PDF cover is a sharp reconstruction of that composition from originals, not a Canva export.
