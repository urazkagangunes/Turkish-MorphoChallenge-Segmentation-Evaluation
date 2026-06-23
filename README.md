# Turkish Morpho Challenge Segmentation Evaluation

This repository contains scripts, evaluation files, notebooks, and result
materials used for the intrinsic and extrinsic evaluation experiments in the
paper:

**Turkish Subword Segmentation: A Unified Intrinsic--Extrinsic Analysis**

The repository supports reproducibility for the Turkish Morpho Challenge 2010
intrinsic segmentation experiments and the WMT18 Turkish--English NMT
evaluation diagnostics.

## Repository contents

### Morpho Challenge 2010 evaluation files

The `morphochal10data/` directory contains the Turkish Morpho Challenge 2010
evaluation files, segmentation outputs, and scripts used for comparing
Morfessor, RandomSegmenter, MorphoLex-TR, BPE, and S-BPE under intrinsic
segmentation metrics.

Main files include:

* `run_table4_eval.py`: runs the intrinsic evaluation script and reports table-style results.
* `make_eval_inputs.py`: prepares evaluation inputs.
* `make_bpe_sbpe_mc.py`: prepares BPE and S-BPE segmentations for the Morpho Challenge word list.
* `sample_gold_noise_audit.py`: samples entries for manual gold-noise inspection.
* `gold_noise_audit_100.csv`: manually inspected 100-entry gold-noise audit sample.
* `eval_morphemes_v2.pl`: Morpho Challenge-style evaluation script.

### Vilar--Federico-style F1 evaluation notebook

The directory `notebooks/vilar_federico_protocol_f1/` contains the notebook used
for the Vilar--Federico-style intrinsic evaluation. This notebook computes
Boundary F1, Morpheme-pair F1, and strict Segmentation F1 for the Turkish
Morpho Challenge 2010 word list.

These percentage-format results are reported separately from the official
Morpho Challenge script outputs.

### WMT18 Turkish--English BLEU evaluation notebook

The directory `notebooks/nmt_bleu_evaluation/` contains the notebook used for
the WMT18 Turkish--English NMT evaluation. It computes checkpoint-wise
SacreBLEU scores for the BPE, S-BPE, MorphoLex-TR, Morfessor, and
RandomSegmenter conditions reported in the paper.

This notebook corresponds to the extrinsic translation evaluation and supports
the BLEU results reported for the fixed-epoch Transformer experiments.

## Notes

The intrinsic and extrinsic evaluations are intentionally kept in separate
subdirectories. The Morpho Challenge files and Vilar--Federico-style notebook
support morphology-oriented intrinsic evaluation, while the BLEU notebook
supports downstream NMT evaluation.

Large training data and external papers are not included unless they are
necessary for reproducibility. External resources should be downloaded or cited
from their original sources.

## Citation

If you use this repository, please cite the related paper and the original
resources used for Morpho Challenge 2010, Morfessor, BPE/S-BPE, and WMT18
Turkish--English evaluation.
