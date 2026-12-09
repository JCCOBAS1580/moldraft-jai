# MolDraft with JAI

MolDraft is a chemical structure editor for Windows. This version comes with **JAI**, neural-network predictors of
NMR parameters. For the structure you draw it gives:

- **Scalar coupling constants**: J(H,H) between protons bound to carbon, J(H,F), J(C,F), J(H,P) and J(C,P), up to five
  bonds, each with its sign (or a warning when the sign is not reliable) and its 68 % and 90 % intervals.
- **77Se chemical shifts** (new in version 0.2.0): the shift of every selenium atom, metal complexes included, with
  its 68 % and 90 % intervals (the mean of eight networks; the interval grows with their spread and is calibrated per
  chemical class).

For the couplings, JAI has two modes:

- **Fast (2D)**, from the structure alone, in tens of milliseconds per molecule;
- **Conformers (3D)**, which generates conformers and averages the couplings over them, in about a second for most
  molecules. Very flexible molecules fall back to the fast mode.

This program accompanies the articles describing the predictor of the couplings to fluorine and phosphorus and the
predictor of 77Se chemical shifts (references below, when published).

## Download and install

1. Go to [Releases](https://github.com/JCCOBAS1580/moldraft-jai/releases) and download
   `MolDraft-JAI-0.2.0-win64.zip` (Windows 10/11, 64-bit).
2. Unzip the whole folder anywhere and run `MolDraft\MolDraft.exe`. Nothing is installed and no administrator rights
   are needed.
3. The program is not signed, so Windows may warn about an unknown publisher the first time
   (More info > Run anyway).

SHA-256 of the zip of version 0.2.0:
`d3c2b4e30d0cc1c5a680f687c1ba71963baf52d2aefdb16bd59d9909cb33043c`

Version 0.1.0 (couplings only, without the 77Se shifts) stays available on the Releases page, unchanged; its
couplings are the same as in 0.2.0. SHA-256 of its zip:
`29a23c089d54b22a248d137dc15b39c8dda978f4b1e67149f201c3eb905ea2b2`

## Usage

Draw a molecule or open a file (MOL, SDF, SMILES and other formats), choose the mode and the solvent, and press
**Calculate**. The couplings appear in a table and on the structure; values are given to 0.01 Hz.

The **77Se shifts** panel needs no button: it follows the drawing. Choose the solvent; each row gives the Se atoms
(equivalent ones together), δ in ppm, the half-width of the 68 % interval, the 90 % interval and the chemical class
whose calibration sets it. The panel takes the whole drawing, counter-ions and metals included; draw metal–ligand
bonds as covalent or dative (coordinate arrow) bonds, as you would write them.

The 77Se panel reads a few drawings the way the training data were written, and says so in the Notes column
("read as: …"): deuterium and tritium count as hydrogen (PhSe–CD3 gives the shift of PhSe–CH3); charge-separated
resonance forms become the neutral form (Ph3P+–Se− as Ph3P=Se, R2Se+–O− as R2Se=O, an N-heterocyclic carbene
selone or a selenourea drawn as C–Se− next to N+ as C=Se); and a neutral phosphine, amine, ether or sulfide joined
to a metal by a single bond gets no extra hydrogen (Me3P–W is PMe3, not HPMe3). A drawing that is not a valid Lewis
structure gets a warning that starts with "CHECK THE DRAWING": a neutral Se with three or five bonds (a bridging
SeR drawn with two plain bonds to metals: draw one of them dative), a metal–Se triple bond (draw M=Se), or a metal
whose oxidation state from the drawing is impossible (below zero d electrons, above +8, or, for a single metal centre,
an odd d-electron count, e.g. CO drawn as M–C≡O with no charges or arrows: draw it as a dative bond or as M–C≡O
with C− and O+). The shift is still given, for what was drawn.

## Examples

The `examples` folder of the zip holds 20 molecules (`E01.mol` … `E20.mol`) with 101 published J(H,F), J(C,F), J(H,P)
and J(C,P) from 13 journal articles, all from compounds that were held out from training. `examples.csv` gives, for
each coupling, the atom numbers, the published value, its source (DOI) and the output of the reference predictor;
`README.txt` describes what each example shows. The first time you use File > Open, the dialog starts in this folder.

## Limits of this version

- JAI predictions work until **30 June 2027**. After that date MolDraft keeps working as an editor, but JAI does not.
- Up to **100 different molecules per day** and **200 different molecules in all**.
- The couplings are for neutral organic molecules in solution; charged species, unusual elements or environments
  without training examples are flagged in the output. The 77Se shifts also cover salts and metal complexes; each
  value carries the chemical class that sets its interval.

## Licences

- **JAI** (engine and models) is covered by `EULA-JAI.txt`, included in the zip: it may not be redistributed, and its
  predictions may not be used to develop other models.
- **MolDraft** is MIT or Apache-2.0 (`LICENSE` in the zip). It is a Python port of
  [ReShiki](https://github.com/Ameyanagi/reshiki).
- The licences of the other components (Qt, RDKit, Python and others) are in the zip, and open from
  About MolDraft > Third-party licences. Qt is used under the LGPL.

## How to cite

If you use these predictions, please cite the articles (references to be added on publication).

