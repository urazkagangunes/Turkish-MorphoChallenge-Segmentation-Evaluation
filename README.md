# Turkish Morpho Challenge Segmentation Evaluation

This repository contains scripts, evaluation inputs, and result files used for the Turkish Morpho Challenge 2010 intrinsic segmentation experiments in the paper:

**Turkish Subword Segmentation: A Unified Intrinsic--Extrinsic Analysis**

The repository includes:
- Morpho Challenge 2010 Turkish evaluation inputs
- Semi-supervised Morfessor baseline comparison files
- BPE and S-BPE segmentation files for the Morpho Challenge word list
- RandomSegmenter and MorphoLex-TR evaluation files
- Gold-noise audit sample and manual annotation file
- Scripts for preparing evaluation inputs and computing F1-style results

This repository is intended to support reproducibility and transparency. Some baseline results and evaluation settings follow Behrooznia et al. (2024), and the corresponding paper should be cited when using these materials.

## Main files

- make_eval_inputs.py: prepares evaluation inputs
- make_bpe_sbpe_mc.py: prepares BPE/S-BPE segmentations for Morpho Challenge words
- un_table4_eval.py: runs/evaluates table-style intrinsic results
- sample_gold_noise_audit.py: samples entries for manual gold-noise inspection
- gold_noise_audit_100.csv: manually inspected 100-entry audit sample

## Citation

If you use this repository, please cite the related paper and the original Morpho Challenge / Morfessor baseline work.
