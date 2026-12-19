# Exploratory analysis

Of 60 fictional notes, 56 contained all four headings. The observed headings always followed the expected order. Each patient appeared once. This limits analysis of repeated observations.

To examine author-specific wording, the exploration compared mean Jaccard similarity within and across six doctors. Repeated normalized trigrams gave 54.60% within and 55.31% across doctors. Nine optional phrases gave 22.05% and 22.96%. Neither comparison showed higher within-doctor similarity. The [script](../../scripts/explore.py) uses 9,999 permutations with seed 42.

The baseline matched 17 of 30 outcomes. Seven rules matched all 30 outcomes and 210 criterion labels. All labels informed exploration, so these are development results. Independent validation would require unseen examples. See the [evaluation summary](../../README.md#results-on-the-30-supplied-labels).
