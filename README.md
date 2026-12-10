# Behavioral and Component failure patterns in driver-assistance complaint narratives

Code, annotation protocol and labels for the paper

> M. Z. Younas, "Explainable Knowledge Discovery from Vehicle Complaint Narratives: Learning Behavioral and
> Component Failure Patterns in Advanced Driver-Assistance Systems." Manuscript under review.

The study classifies consumer complaints about advanced driver-assistance systems (ADAS), filed with the NHTSA
Office of Defects Investigation, as a **Behavioral** failure (the automated function takes a wrong driving action
or fails to act) or a **Component** failure (a driver-assistance part stops working, shows a warning, or becomes
unavailable).

## Contents

| Path | Description |
|---|---|
| `complaint_failure_type_pipeline.ipynb` | The full analysis, from annotator labels to corpus-level case studies |
| `scripts/01_screen_raw_complaints.py` | First keyword screening of the public NHTSA complaint file |
| `scripts/02_build_clean_corpus.py` | Filters, text cleaning and duplicate removal that produce the corpus |
| `scripts/03_draw_annotation_sample.py` | Stratified sample of 2,000 complaints for annotation |
| `data/annotation_labels.csv` | The 2,000 reviewed complaints: ODI number and the relevance and failure-type label of each of the five annotators (A1 to A5) |
| `data/annotation_sample.csv` | Narrative and structured fields of the 2,000 reviewed complaints |
| `data/clean_corpus.csv` | The 14,384-complaint corpus |
| `docs/Annotation_Protocol.pdf` | The written protocol given to the annotators (Appendix A of the paper) |
| `requirements.txt` | Python packages |

The label file holds the two decisions used in the paper, relevance and primary failure type. The allowed values
are those listed in the protocol: `Relevant` or `NotRelevant`, and `Behavioral`, `Component` or `Both`
(blank when the complaint was marked not relevant).

## Quick start

```
pip install -r requirements.txt
jupyter notebook complaint_failure_type_pipeline.ipynb
```

Start Jupyter from the repository root and run the cells in order. All paths are relative to that folder, and
results are written to `results/` (`tables`, `figures`, `predictions`). The data files needed by the notebook are
included, so the three scripts do not have to be run first.

The lexical models run on a laptop CPU in a few minutes. The sentence-embedding models and the fine-tuned
transformer (Section 6 of the notebook) need `sentence-transformers`, `torch` and `transformers`. They run
automatically when these packages are installed, and the transformer only when a GPU is available.

## Where each result of the paper is produced

| Paper | Notebook section | Output file in `results/` |
|---|---|---|
| Table 1, Algorithm 1 (consensus labels, dataset composition) | 2 | `tables/reviewed_sample_outcomes.csv`, `tables/vote_margins_labeled_set.csv` |
| Table 2 (inter-annotator agreement) | 3 | `tables/inter_annotator_agreement.csv` |
| Table B1 (pairwise Cohen's kappa) | 3 | `tables/pairwise_cohen_kappa_failure_type.csv` |
| Table 3, Fig. 2 (model comparison on the same five folds) | 5 and 6 | `tables/model_comparison.csv`, `figures/model_performance.png` |
| Fig. 3 (confusion matrix) | 12 | `figures/confusion_matrix_leading_model.png` |
| McNemar tests with Holm correction (Section 6.1) | 7 | `tables/paired_tests_vs_leading_model.csv` |
| Tables 4 and 5 (lexical cues) | 8 | `tables/lexical_cues_chi_square.csv` |
| Table 6 (robustness checks) | 9 | `tables/robustness_checks.csv` |
| Table 7, Fig. 4 (corpus composition) | 10 | `tables/corpus_composition.csv`, `figures/corpus_composition.png` |
| Table 8, Figs. 5 to 7 (case studies) | 11 and 12 | `tables/case_study_summary.csv`, `tables/case_study_trend_by_year.csv`, `figures/case_study_*.png` |

## Rebuilding the corpus from the NHTSA file

```
python scripts/01_screen_raw_complaints.py     # downloads FLAT_CMPL.zip if needed
python scripts/02_build_clean_corpus.py
python scripts/03_draw_annotation_sample.py
```

Step 2 prints the number of records after each filter. For the file retrieved on July 24, 2026:

| Step | Records |
|---|---|
| Matching the screening keywords | 51,889 |
| Failure year 2015 or later and a strict ADAS term | 29,942 |
| Narrative of at least 40 characters | 29,912 |
| After removing duplicate narratives | 14,384 |

The NHTSA file is updated continuously, so a later download gives a larger corpus. The included
`data/clean_corpus.csv` is the version used in the paper.

## Adapting the notebook to other data

Everything specific to this study is defined in Section 1 (Configuration) of the notebook: file locations,
column names, annotator names, label names, the number of votes needed for a consensus label, model settings,
the manufacturer list, and the keyword patterns that define the case studies. To use the pipeline on another
corpus, provide the three input files with the columns listed at the top of the notebook and edit that section.

## Notes on reproducibility

Random seeds are fixed. Scores of the Random Forest and of the fine-tuned transformer can still differ in the
third decimal between library versions and hardware. The notebook writes the package versions of each run to
`results/tables/software_versions.csv`.

## Data source

Complaint narratives come from the public NHTSA Office of Defects Investigation complaint file:
https://static.nhtsa.gov/odi/ffdd/cmpl/FLAT_CMPL.zip

## License

Copyright (c) 2026 Muhammad Zeeshan Younas. Released under the [MIT License](LICENSE). You may use, modify, and redistribute this code provided the copyright notice is kept. If you use this work, please cite it. The NHTSA complaint data is not covered by this license and keeps its own terms.
