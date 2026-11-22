# Reproducible examples of JAI for couplings to F and P

A small benchmark that anyone can run with MolDraft with JAI (the release of this repository), from the structure to the final output: |J|, sign (or
abstention), 68 % and 90 % intervals and the effective mode. It covers 20 compounds and 101 published couplings: J(H,F), J(C,F), J(H,P) and
J(C,P).

Every compound comes from a journal article with a DOI. None of the couplings comes from a proprietary database. Every compound belongs to
the held-out sets of the model (F or P hold-out). No entry of these compounds, in any solvent, was used for training or model selection.

## Files

| File | Content |
|---|---|
| `examples.csv` | One row per published coupling: structure, atom pair, experimental value, source and expected predictor output |
| `molfiles/E01.mol` … `E20.mol` | 3D V2000 molfiles with all hydrogens explicit; the atom numbers in `examples.csv` refer to these files |
| `check_examples.py` | Runs the JAI engine of a MolDraft installation on the molfiles and compares its output with `examples.csv` |

## Compounds

| ID | Compound | Solvent given to the predictor | What it shows |
|---|---|---|---|
| E01, E02 | (Z)- and (E)-1-bromo-2-(2-bromo-2-fluorovinyl)benzene | CDCl3 | E/Z pair of a vinyl fluoride: ³J(H,F) 13.7 vs 31.7 Hz |
| E03 | 1-bromo-2-fluorobenzene | none (not stated) | Aromatic C–F couplings, ¹J to ⁴J |
| E04 | Trifluoroethylene | CDCl3 | =CF2 with two diastereotopic F (³J(H,F) cis 4 Hz, trans 13 Hz) |
| E05 | 1,1-Difluoroethane | CDCl3 | CH3 averaged ³J(H,F) |
| E06 | 4-(6-Deoxy-6-fluoro-β-D-galactopyranosyloxy)benzoic acid | DMSO-d6 | CH2F next to a stereocentre (diastereotopic H); solvent other than chloroform |
| E07 | Methyl cis-5-fluoropiperidine-2-carboxylate | CDCl3 | Ring ³J(H,F) to the axial and equatorial H of a CH2 |
| E08 | Trimethylphosphine | none (neat) | P(III); measured signs: sign emitted for ¹J(C,P), abstention for ²J(H,P) |
| E09, E10 | 1,2,5-Trimethyl-3-phospholene, isomers A and B | none (neat) | Ring diastereomers at P; measured signs, including a negative ²J(H,P) |
| E11, E12 | 2-Methoxy-4-methyl-1,3,2-dioxaphosphorinane 2-oxide, trans (1a) and cis (1b) | CDCl3 | Ring diastereomers with ³J(H,P) |
| E13 | Same as E11 | C6H6 | Same compound in benzene |
| E14 | Diethyl (4-fluorophenyl)phosphonate | CDCl3 | P(V) phosphonate (aryl F present) |
| E15, E16 | Diethyl (E)- and (Z)-2-(4-chlorophenyl)vinylphosphonate | CDCl3 | E/Z pair at P(V) |
| E17 | 3-Methyl-1-phenyl-2-phospholene 1-oxide | CDCl3 | P(V) phosphine oxide, ¹J to ⁴J(C,P) |
| E18 | Protected (Rp)-phosphorodiamidate morpholino dinucleotide 24 | CDCl3 | Large flexible molecule: the 10 s cost cap sends the conformer request to the fast mode |
| E19, E20 | Methyl 2,4,6-tri-O-acetyl-3-deoxy-3-fluoro-β- and α-D-glucopyranoside | CDCl3 | Ring anomers with ³J(H,F), ¹J to ⁵J |

## How to run

You need the unzipped MolDraft folder of the release (Windows, 64-bit) and Python 3.8 or later; the script uses only the standard
library.

```
python check_examples.py C:\path\to\MolDraft
python check_examples.py C:\path\to\MolDraft --only E08,E18 --out comparison.csv
```

Without a folder, the script looks for `MolDraft` next to itself and then in its parent folder. For each compound it sends the molfile and
its solvent to the engine of that installation twice: once with the Conformers (3D) mode requested for the four families, and once with
the Fast (2D) mode. `--out` writes the comparison pair by pair. A full run takes well under a minute.

Every compound counts towards the usage limits of JAI in MolDraft (different molecules per day and in all), so a full run uses 20 of them.

## What is compared

For every published coupling (one row of `examples.csv`):

- |J| in both modes and the half-widths of the 68 % and 90 % intervals: **exact** when within 0.005 Hz (the engine gives two decimals),
  **agrees** when within `--tol` (default 0.1 Hz);
- the effective mode of the Conformers request and the emitted sign (or abstention): identical.

The exit status is 0 when every row agrees.

The expected values were computed with the reference implementation of the predictor (Python, jai-fp 0.15, models jai-fp-models 0.4,
RDKit 2026.03.3). MolDraft runs the C++ port of the same models with the same RDKit version, and the two differ by a few hundredths of a
hertz in a few couplings, because of floating-point arithmetic in the conformer search and the geometry. With MolDraft-JAI 0.1.0 (engine
1.3.7038261b2e) the result is:

```
101 of 101 rows agree within 0.1 Hz; 84 of them exactly (within 0.005 Hz); 20 compounds
```

The largest difference is 0.08 Hz; effective modes, signs and abstentions are identical in all 101 rows. The engine is deterministic: the
same installation gives the same output every time.

## Columns of `examples.csv`

| Column | Meaning |
|---|---|
| `example_id`, `compound_name`, `isomeric_smiles` | Compound; the SMILES carries the full relative and absolute stereochemistry of the molfile |
| `molfile` | Path of the input file |
| `solvent` | String passed to the predictor (empty = not stated or neat; the predictor then uses chloroform descriptors) |
| `solvent_reported` | Solvent as given in the source |
| `atom_1`, `atom_2` | Coupled atoms, **1-based numbering of the molfile** (`atom_1` is F or P) |
| `pair_label` | Readable label: atoms, carrier carbon of the H and how a diastereotopic H was chosen (see below) |
| `coupling_type` | ⁿJ(X,Y) with n = number of bonds |
| `J_exp_Hz`, `sign_measured` | Published value; it is signed only when the sign was measured |
| `source_doi`, `source_location` | Article and the place of the value in it (table, page or SI entry, with the printed text) |
| `dataset_record`, `reserve` | Internal record ID and held-out set (`F_holdout` or `P_holdout`) |
| `pred_absJ_conformer_Hz` | Predicted \|J\| when the Conformers mode is requested (the fast-mode value if the cap applies) |
| `pred_absJ_fast_Hz` | Predicted \|J\| in the fast mode |
| `effective_mode`, `fast_by_cap` | Mode actually used for the conformer request; `yes` when the 10 s predicted-cost cap sent it to the fast mode |
| `sign_emitted`, `sign_confidence`, `sign_accuracy_lb` | `+`, `-` or `abstain`; confidence of the sign rule (`high`, `medium` or `low`); lower 95 % Wilson bound of the accuracy of all emitted signs in an aggregate test, per mode (the same value for every emitted sign; not a per-coupling probability) |
| `J_pred_signed_Hz` | Signed J when a sign is emitted |
| `hw68_Hz`, `hw90_Hz`, `interval68_Hz`, `interval90_Hz` | Half-widths and intervals of \|J\| (lower bound clipped at 0) in the effective mode |
| `confidence` | Confidence label of the value (`high`, `medium` or `low`) |
| `flags` | Predictor flags, with the predictor's own codes: `uncertain_sign` = no sign emitted; `fast_mode_by_cap` = fast mode because of the cost cap; `averaged_by_identity` = averaged over symmetry-equivalent atoms (for example the three methyls of PMe3, or the ortho carbons of a phenyl) |

How the atom pairs were chosen:

- **Equivalent H** (CH3, or the ortho/meta H of a para-substituted ring): one representative H is given. The predictor returns the same
  value for all of them.
- **Diastereotopic H of a CH2:** the H is chosen as published, cis or trans to a named atom. The choice is made by the face of the ring at
  each atom (local normal) or by the side of the double bond. It is independent of the conformation of the file.
- **Values the source does not assign** to one of the two H of a CH2 (E06, E19): they are listed on the two H in order and should be
  compared as a set.

The 3D coordinates are a single ETKDGv3 conformer (fixed seed) relaxed with MMFF94s. Their only role is to carry the stereochemistry: the
predictor builds its own canonical form, geometry and conformers. E17 has a stereogenic P that the source leaves undefined; the molfile fixes
one enantiomer, which gives the same couplings as the other. E18 has 153 atoms, above the 150-atom size of the training set: the predictor
warns about it and still gives values.
