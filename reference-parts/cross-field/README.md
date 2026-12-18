# Reference parts across fields: one catalog, summary views and anchors for the next wave

Work in progress for [issue 569](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/569). This folder
merges the seven field catalogs from the issue's child threads (#574 to #580) with the aerospace catalog from
[aerospace-am-reference-parts](https://github.com/vertical-cloud-lab/aerospace-am-reference-parts) into
[`cross_field_catalog.csv`](cross_field_catalog.csv). The column check is in [`column_check.md`](column_check.md).
Summary views, the gallery of candidate anchors and `ANCHORS_NEXT.md` follow.

Rebuild:

    python build_cross_field.py --aero-repo /path/to/aerospace-am-reference-parts
