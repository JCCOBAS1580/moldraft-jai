# Sample data for the JAI-FP article: measured signs and isomer pairs

This folder holds samples of two data sets used in the article on the prediction of J(H,F), J(C,F), J(H,P) and J(C,P): 60 of the
464 couplings with a measured sign, and 160 couplings of 53 of the 743 pairs of isomers taken from the literature. They show the content
and format of the data and the out-of-fold predictions; they are not enough to reproduce the statistics of the article. The samples were
drawn at random with a fixed seed, by strata (coupling family and sign; set, isomer class and nucleus), and include the three pairs of
Section 4.9. All values were taken from the published literature (journal articles, their Supporting Information, one book and one
doctoral thesis); no value from the licensed commercial database used to train the predictor is included.

| File | Rows | Content |
|---|---:|---|
| `measured_signs_sample.csv` | 60 | Couplings with an experimentally determined sign, used to test the sign rules (SI Sections S8.1 and S8.6) |
| `isomer_pairs_sample.csv` | 160 | Couplings measured in both members of a pair of stereoisomers (SI Section S12; main text Section 4.9) |

Licence: Creative Commons Attribution-NonCommercial 4.0 International (CC BY-NC 4.0),
https://creativecommons.org/licenses/by-nc/4.0/. The values are facts reported in the cited sources; the licence covers this
compilation (selection, matching and the added predictions). Please cite those sources and the article. For commercial use, contact
the author.

## Common conventions

- `smiles`: isomeric SMILES (RDKit canonical) of the compound; `inchikey`: standard InChIKey computed from it.
- Couplings are in Hz. `coupling_type` is written nJ(X,Y), e.g. `3J(H,F)` = three-bond coupling between H and F; `1J(P,H)` is the
  one-bond P–H coupling. `n_bonds` is the number of bonds between the coupled nuclei.
- Coupled atoms are identified through a SMILES with atom-map numbers (see each file). Equivalent atoms (for example the three F atoms
  of a CF3 group or the H atoms of a CH3 group) carry the same map number; the coupling is that to any one of them.
- `solvent` is given as reported in the source (`not stated` when the source does not give it).
- `doi` is given when the source has one; otherwise `reference` holds the bibliographic citation. Several DOIs separated by `;`
  mean that the same value was reported in several sources.

## measured_signs_sample.csv

A sample of 60 of the 464 couplings of at least 0.5 Hz whose sign was determined experimentally and is taken as reliable (the full set
has 143 J(C,F), 141 J(H,F), 116 J(C,P) and 64 J(H,P); 367 positive and 97 negative; 153 compounds): 15 per family, with positive and
negative signs in about the proportion of the full set. Signs quoted in compilations were replaced by those of the primary source
when it could be consulted.

| Column | Meaning |
|---|---|
| `id` | Row identifier (S001…) |
| `smiles`, `inchikey` | Compound |
| `mapped_smiles` | SMILES of the source record with atom-map numbers; the numbering follows the source (usually the article's atom numbering) |
| `nucleus_atom_map` | Map number of the F or P nucleus |
| `partner_atom_map` | Map number of the coupling partner: the C atom for J(C,X); for J(H,X), the heavy atom that carries the H |
| `partner_H` | For J(H,X), which H: e.g. `H on atom 3`, `H on atom 2 cis to atom 1` (cis/trans across a double bond or ring face relative to the atom with that map number), `pro-R H on atom 5`, or `diastereotopic H not assigned in the source` |
| `coupling_type`, `n_bonds` | Coupling type |
| `J_Hz` | Coupling constant with its measured sign |
| `sign` | `+` or `-` |
| `n_source_values` | Number of source values combined (median of the magnitudes when the same coupling was reported in more than one source with the same sign) |
| `solvent` | Solvent as reported |
| `doi`, `reference` | Source(s) |
| `location_in_source` | Page and/or table in the source |
| `as_printed` | How the value appears in the source (table label and printed value), when recorded |
| `compound_label_in_source` | Compound number or label in the source, when recorded |
| `article_group` | Group of articles treated as one unit in the cross-validation by article of the sign rules (A01–A44) |
| `in_nested_check` | Whether the coupling entered the partially nested, article-wise check of SI Section S8.6 (`yes`; otherwise the reason: reserved compound, or a structure the predictor does not accept) |
| `sign_out_of_fold_fast`, `sign_out_of_fold_conformer` | Sign given in that check by each mode, with the magnitude predicted out of fold: `+`, `-` or `no sign` (300 of 321 and 299 of 320 right) |
| `abs_J_pred_out_of_fold_fast_Hz`, `abs_J_pred_out_of_fold_conformer_Hz` | Magnitude predicted out of fold, mean of the three networks |

*Use in the article.* The sign rules (SI Section S8.4) were evaluated by cross-validation by article on these couplings: the rules
applied to the couplings of an article group were derived without that group (SI Section S8.5, Table S7).

## isomer_pairs_sample.csv

Couplings measured in both members of a pair of stereoisomers that are not enantiomers (same constitution, different full
InChIKey), taken from the same article, solvent and source, with each coupling matched between the two isomers through the
correspondence of the heavy-atom graphs. Only couplings whose partner is the same in all correspondences are included (this
excludes, for example, the two diastereotopic protons of a CH2 group), except for the four rows of Section 4.9 noted below.

| Column | Meaning |
|---|---|
| `pair_id` | Identifier of the pair of isomers (one pair can have several couplings) |
| `set` | `cross-validation`: compounds of the cross-validation (both isomers in the same fold); `held-out`: reserved compounds, evaluated once with the final networks |
| `isomer_class` | `E/Z` (a double bond changes), `stereocentres` (at least one stereocentre changes), `P stereocentre only` (only phosphorus centres change) |
| `coupling_type`, `n_bonds` | Coupling type |
| `smiles_A`, `inchikey_A`, `smiles_B`, `inchikey_B` | The two isomers |
| `mapped_smiles_A`, `mapped_smiles_B` | SMILES of each isomer with the F or P nucleus mapped `:1` and the coupling partner mapped `:2` (the H itself is written explicitly, `[H:2]`, for J(H,X)); stereochemistry from the reference structure of the data table |
| `J_A_Hz`, `J_B_Hz` | Magnitudes of the coupling in isomer A and isomer B (the analysis uses magnitudes) |
| `delta_abs_J_Hz` | abs(J_A) − abs(J_B) |
| `used_in_S12_metrics` | 1 if abs(delta) ≥ 1 Hz, the threshold of the metrics of SI Section S12 |
| `solvent`, `doi`, `reference` | Source |
| `compound_label_A`, `compound_label_B` | Internal record labels (they usually contain the compound number of the source) |
| `structure_check` | `ok` if the structure rebuilt from the reference geometry reproduces the InChIKey of the record (all rows) |
| `note` | Rows of the three pairs discussed in main text Section 4.9 (pairs 1/2, 3/4 and 5/6, all in the cross-validation set; pair 1/2 is P0079, 3-deoxy-3-fluoro-β-D-gluco- and allopyranose). Four rows of pairs 3/4 and 5/6 match diastereotopic H atoms through the published assignment; they are not part of the Section S12 analysis |
| `fold` | Fold of the cross-validation by article in which both isomers were predicted (0–4; empty for the held-out set, predicted by the final networks) |
| `abs_J_pred_conformer_A_Hz`, `abs_J_pred_conformer_B_Hz`, `abs_J_pred_fast_A_Hz`, `abs_J_pred_fast_B_Hz` | Predicted magnitude for isomer A and B in each mode, mean of the three networks; out of fold for the cross-validation set |

*Use in the article.* For each coupling, the measured difference between the isomers was compared with the difference predicted
out of fold (SI Section S12.2: slope b, error of the predicted difference and fraction with the right direction).

## What is not included

The complete tables of measured signs (464 couplings) and of isomer pairs (2419 couplings from the literature) are available from the
author upon reasonable request. The rest of the data used to train and evaluate the predictor is not publicly available.
