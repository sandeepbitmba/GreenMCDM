# A Prospect–Regret Theory-Based MCDM Framework under a q-Rung Orthopair Fuzzy Z-Number Environment for Green Supplier Selection

## Project Overview

This repository contains the research materials, illustrative dataset, computational outputs and supporting resources for a multi-criteria decision-making (MCDM) framework developed for green supplier selection.

The proposed framework combines q-Rung Orthopair Fuzzy (q-ROF) representation with prospect-theoretic evaluation and pairwise regret modelling. A reliability-inspired adjustment is incorporated to represent the confidence associated with the assessment information.

The study demonstrates how fuzzy information, reference-dependent preferences and comparative regret can be integrated into a computational supplier-selection framework.

## Research Objectives

The study aims to:

1. Develop a q-ROF-based framework for representing uncertain supplier evaluation information.
2. Incorporate prospect-theoretic preferences into supplier assessment.
3. Integrate pairwise regret to account for comparative differences among alternatives.
4. Demonstrate the proposed framework through an illustrative green supplier-selection problem.
5. Examine the resulting supplier rankings and the behaviour of the model under alternative parameter settings.

## Dataset Description

The computational demonstration uses a **synthetic dataset consisting of 12 supplier alternatives and 10 evaluation criteria**.

The criteria represent different dimensions of supplier assessment, including environmental and non-environmental considerations. The environmental criteria (C1–C5) collectively account for 58% of the illustrative criterion weights, while the remaining criteria (C6–C10) account for 42%.

The dataset is generated for methodological demonstration and computational evaluation. It does not represent actual supplier records, observed procurement transactions, or verified performance measurements from any organisation or geographical region.

The C8 criterion is supplied as an already-normalised, higher-is-better desirability score. No raw procurement cost observations or cost-transformation records are claimed.

## Methodological Framework

The framework combines the following components:

- **q-Rung Orthopair Fuzzy representation:** Used to represent assessment information under uncertainty.
- **Reliability-inspired adjustment:** Incorporates an assessment-confidence component.
- **Prospect theory:** Models reference-dependent evaluation of supplier performance.
- **Pairwise regret:** Represents comparative evaluation between supplier alternatives.
- **Hybrid aggregation:** Combines the prospect and regret components to derive an overall supplier evaluation score.

The regret component is implemented as a bounded pairwise comparative proxy. The reliability adjustment is an operational, Z-number-inspired treatment rather than a claim of implementing a complete formal Z-number algebra.

## Illustrative Model Parameters

| Parameter | Value |
|---|---:|
| q-Rung parameter (q) | 3 |
| Reference point (r0) | 0.65 |
| Prospect gain parameter (α) | 0.88 |
| Prospect loss parameter (β) | 0.88 |
| Loss-aversion parameter (λ) | 2.25 |
| Pairwise regret sensitivity (θ) | 0.60 |

These values represent the illustrative model configuration. Parameter sensitivity results should be interpreted only after confirming that each parameter is correctly propagated through the relevant computational functions.

## Computational Workflow

The general research workflow comprises:

1. Preparation of the synthetic supplier evaluation dataset.
2. Representation and processing of the evaluation information.
3. Application of the q-ROF-based assessment procedure.
4. Calculation of prospect-theoretic evaluation components.
5. Calculation of pairwise regret components.
6. Aggregation of the evaluation components.
7. Generation of supplier rankings.
8. Comparative assessment and parameter sensitivity analysis.

## Repository Contents

The repository is intended to contain the following research materials, where available:

- Synthetic input dataset.
- Python implementation and computational scripts.
- Supplier evaluation and ranking outputs.
- Parameter configuration files.
- Comparative analysis tables.
- Generated figures and visualisations.
- Supporting documentation.

Please refer to the actual files and folders in this repository for the available implementation and outputs.

## Software and Reproducibility

The computational work is designed for implementation in Python. The precise Python and package versions should be taken from the verified execution environment rather than inferred from the archived outputs.

For reproducibility, users should retain the input data, parameter configuration, executable source code and generated output files together. Archived results should not be treated as independently reproducible unless the corresponding executable implementation and environment are available.

## Research Limitations

The study is a computational and methodological demonstration based on synthetic data. Consequently, the resulting supplier rankings should not be interpreted as evidence of the actual performance or competitiveness of real suppliers.

The framework requires further validation using observed procurement data and assessments from domain experts. Additional testing across different supplier populations, industries and parameter configurations would help establish its practical applicability.

## Intended Use

The repository is intended for academic research, methodological examination, computational experimentation and further development of fuzzy MCDM approaches for green supplier selection.

Researchers may use the materials for non-commercial academic and research purposes with appropriate acknowledgement of the original study.

## Citation

Please cite the associated research article when using or discussing this framework:

Bhattacharjee, S. (2026). *A Prospect–Regret Theory-Based MCDM Framework under a q-Rung Orthopair Fuzzy Z-Number Environment for Green Supplier Selection*. [Journal name and publication details to be added after publication].

## Disclaimer

All supplier observations and evaluation inputs used in the illustrative computational demonstration are synthetic. The rankings are model-generated outputs and should not be interpreted as actual supplier recommendations or empirical procurement findings.
