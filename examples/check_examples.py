#!/usr/bin/env python3
"""Check a MolDraft with JAI installation against the reproducible examples of this folder.

Usage:
    python check_examples.py [MOLDRAFT_FOLDER] [--only E01,E08] [--tol 0.1] [--out comparison.csv]

MOLDRAFT_FOLDER is the unzipped MolDraft folder (the one that holds MolDraft.exe and jai-moldraft/). By default the script
looks for a folder named MolDraft next to this script, then in its parent folder.

For every compound the script sends the molfile and its solvent to the JAI engine of that installation twice: once with the
Conformers (3D) mode requested for the four families J(H,F), J(C,F), J(H,P) and J(C,P), and once with the Fast (2D) mode.
For every published coupling (one row of examples.csv) it compares:
  * |J| in both modes, and the half-widths of the 68 % and 90 % intervals of the Conformers request:
    "exact" when within 0.005 Hz (the engine gives two decimals), "agrees" when within --tol (default 0.1 Hz);
  * the effective mode of the Conformers request (conformers, or fast when the cost cap applies): identical;
  * the sign emitted, or the abstention: identical.
The expected values in examples.csv were computed with the reference implementation (Python); the engine in MolDraft is the
C++ port of the same models, and the two differ by a few hundredths of a hertz in a few couplings.

Every compound counts towards the usage limits of JAI in MolDraft (different molecules per day and in all): a full run uses
20 of them.

Exit status 0 when every row agrees, 1 otherwise. Only the Python standard library is needed (Python 3.8 or later).
"""
import argparse
import csv
import json
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
FAMILIES = ("HF", "CF", "HP", "CP")
EXACT = 0.005
ENGINE = "jai-engine-moldraft.exe"


def find_installation(arg):
    candidates = [pathlib.Path(arg)] if arg else [HERE / "MolDraft", HERE.parent / "MolDraft"]
    for folder in candidates:
        for engine_dir in (folder / "jai-moldraft", folder):
            if (engine_dir / ENGINE).is_file():
                return engine_dir
    sys.exit("MolDraft installation not found; give the unzipped MolDraft folder as the first argument")


class Engine:
    def __init__(self, folder):
        args = [str(folder / ENGINE), "--package", "models"]
        if (folder / "models-fp").is_dir():
            args += ["--fp-package", "models-fp"]
        self.proc = subprocess.Popen(args, cwd=str(folder), stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                     text=True, encoding="utf-8")
        self.info = json.loads(self.proc.stdout.readline())

    def predict_x(self, molblock, solvent, mode):
        request = {"cmd": "predict_x", "mol": molblock, "solvent": solvent or None, "modes": {f: mode for f in FAMILIES}}
        self.proc.stdin.write(json.dumps(request) + "\n")
        self.proc.stdin.flush()
        answer = json.loads(self.proc.stdout.readline())
        if not answer.get("ok"):
            raise RuntimeError(answer.get("error", "engine error"))
        result = answer["result"]
        if result.get("status") != "ok":
            raise RuntimeError(result.get("status", "no result"))
        return {frozenset((p["a_input"], p["b_input"])): p for p in result.get("pairs", [])}

    def close(self):
        self.proc.stdin.close()
        self.proc.wait()


def number(text):
    return float(text) if text not in ("", None) else None


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("moldraft", nargs="?", default="", help="unzipped MolDraft folder")
    ap.add_argument("--csv", default=str(HERE / "examples.csv"))
    ap.add_argument("--only", default="", help="comma-separated example_id list")
    ap.add_argument("--tol", type=float, default=0.1, help="tolerance in Hz for |J| and half-widths (default 0.1)")
    ap.add_argument("--out", default="", help="write the pair-by-pair comparison to this CSV file")
    a = ap.parse_args()

    csv_path = pathlib.Path(a.csv)
    rows = list(csv.DictReader(open(csv_path, encoding="utf-8")))
    only = {x.strip() for x in a.only.split(",") if x.strip()}
    by_example = {}
    for r in rows:
        if not only or r["example_id"] in only:
            by_example.setdefault(r["example_id"], []).append(r)

    folder = find_installation(a.moldraft)
    engine = Engine(folder)
    info = engine.info
    print(f"engine {info.get('engine')} | models {info.get('fp_package')} | RDKit {info.get('rdkit')} | "
          f"JAI until {info.get('expires')} | {folder}")
    if "predict_x" not in (info.get("capabilities") or []):
        sys.exit("this engine does not predict the couplings with F or P")

    table, n_exact, n_agree, n_rows = [], 0, 0, 0
    for example, rs in by_example.items():
        molblock = (csv_path.parent / rs[0]["molfile"]).read_text(encoding="utf-8")
        solvent = rs[0]["solvent"]
        try:
            conf = engine.predict_x(molblock, solvent, "2")
            fast = engine.predict_x(molblock, solvent, "1")
        except RuntimeError as err:
            print(f"{example}: engine error: {err}")
            n_rows += len(rs)
            continue
        bad = []
        for r in rs:
            n_rows += 1
            key = frozenset((int(r["atom_1"]) - 1, int(r["atom_2"]) - 1))   # examples.csv: 1-based molfile numbering
            q2, q1 = conf.get(key), fast.get(key)
            line = {"example_id": example, "pair_label": r["pair_label"], "coupling_type": r["coupling_type"]}
            if q2 is None or q1 is None:
                line["result"] = "pair not returned"
                bad.append(line)
                table.append(line)
                continue
            j = q2.get("J")
            got = {"conf": q2.get("J_abs"), "fast": q1.get("J_abs"), "hw68": q2.get("hw68"), "hw90": q2.get("hw90"),
                   "mode": "conformers" if str(q2.get("mode_used")) == "2" else "fast",
                   "sign": "abstain" if j is None else ("+" if j > 0 else "-")}
            want = {"conf": number(r["pred_absJ_conformer_Hz"]), "fast": number(r["pred_absJ_fast_Hz"]),
                    "hw68": number(r["hw68_Hz"]), "hw90": number(r["hw90_Hz"]),
                    "mode": r["effective_mode"], "sign": r["sign_emitted"]}
            worst, notes = 0.0, []
            for f in ("conf", "fast", "hw68", "hw90"):
                g, w = got[f], want[f]
                line[f + "_engine"], line[f + "_expected"] = g, w
                if (g is None) != (w is None):
                    notes.append(f"{f} missing")
                    worst = float("inf")
                elif g is not None:
                    worst = max(worst, abs(g - w))
            for f in ("mode", "sign"):
                line[f + "_engine"], line[f + "_expected"] = got[f], want[f]
                if got[f] != want[f]:
                    notes.append(f"{f} {got[f]} != {want[f]}")
            line["max_diff_Hz"] = round(worst, 4) if worst != float("inf") else ""
            if notes or worst > a.tol:
                line["result"] = "differs: " + ("; ".join(notes) if notes else f"max {worst:.3f} Hz")
                bad.append(line)
            elif worst <= EXACT + 1e-9:
                line["result"] = "exact"
                n_exact += 1
                n_agree += 1
            else:
                line["result"] = f"agrees (max {worst:.3f} Hz)"
                n_agree += 1
            table.append(line)
        print(f"{example}: {len(rs) - len(bad)}/{len(rs)} rows agree" + ("" if not bad else "  <-- DIFFERS"))
        for line in bad:
            print(f"    {line['coupling_type']} {line['pair_label']}: {line['result']}")
    engine.close()

    if a.out:
        fields = sorted({k for line in table for k in line}, key=lambda k: (k not in ("example_id", "pair_label",
                                                                                       "coupling_type", "result"), k))
        with open(a.out, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=fields)
            w.writeheader()
            w.writerows(table)
    print(f"\n{n_agree} of {n_rows} rows agree within {a.tol} Hz; {n_exact} of them exactly (within {EXACT} Hz); "
          f"{len(by_example)} compounds")
    return 0 if n_agree == n_rows else 1


if __name__ == "__main__":
    sys.exit(main())
