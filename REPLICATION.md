# Independent replication challenge

The most valuable contribution now is a result from another researcher who can reproduce or falsify a specific finding.

1. Clone this public repository and record the revision, OS and Python version.
2. Run the free unit tests and evidence verifier:
   ```sh
   python -m unittest discover -v
   python validate_publication.py
   ```
3. Report which benchmark regenerated, numeric discrepancies and any failure; do not simply mark a result as passed if you did not run it.
4. If you have a suitable legal R2024b MATLAB/Simulink environment, work in a disposable copy and run the independent reproduction scripts. Report exact toolboxes, output tables and error identifiers. Strip private paths and proprietary outputs before posting.
5. For a research extension, implement one evidence-backed comparison: grid impedance uncertainty, alternative harmonic controller, 60 Hz independent model, or native Simscape/independent solver cross-check. State limitations and failed cases.
6. Open an issue or PR with the revision, commands and actual evidence. We welcome negative results and corrections.

No star/fork solicitation in exchange for favors. Genuine reuse, learning, issues and reviews are more valuable than activity counts.

