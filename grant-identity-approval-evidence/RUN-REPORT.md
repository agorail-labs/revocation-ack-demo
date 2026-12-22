# RUN REPORT — grant identity vs approved revision (author-run, synthetic)

- Date: 22 December 2026. Runner: Arjun Garg's agent, author-run only.
  No other party has run this module; no interoperability is claimed.
- Command: `python3 run_tests.py` (Python 3, standard library only),
  run from a clean state in the prepared change set.
- Result: **23/23 checks passed, 0 failed.** Cases: 8 matched histories
  (H1–H8, H8 split a/b) + controls C1 (negative, tampered digest),
  C2 (negative, approver mismatch), C3 (positive, canonicalisation).
- Finding beyond the frozen table: a terms-digest mismatch, on its own,
  cannot distinguish a tampered artefact from evidence honestly bound to
  a different (earlier) revision. Q-APP for the presented revision is
  NOT_ESTABLISHED in both cases; Q-EFF is INDETERMINATE in both cases.
  EXPECTATIONS.md was corrected pre-run to record this.
- Publication status: **BLOCKED / NOT PUBLISHED.** The existing local
  clone route tripped an environment execution-risk check on first
  inspection in this session, and no git operations were performed in
  the clone afterwards. The complete change set is preserved in this
  folder (`evaluation/`) with exact commit instructions in
  `COMMIT-INSTRUCTIONS.md`. No branch, commit, or immutable URL exists;
  none is claimed.
