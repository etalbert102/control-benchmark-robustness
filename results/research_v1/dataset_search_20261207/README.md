# Candidate demonstration dataset audit

Read `docs/demonstration_dataset_search.md`. `artifact_audit.json` reports checks on actual downloaded data, while `candidate_inventory.csv` distinguishes those checks from author-reported release counts and inaccessible leads. This is dataset triage, not another robustness result or exact baseline reproduction.

Run `PYTHONPATH=src .venv/bin/python scripts/audit_demonstration_datasets.py` from the repository root. Add `--retrieve` to restore the ten required checked original artifacts (about 40 MB), subject to checksum validation. Optional search metadata are recorded in the manifest but need not be downloaded to rerun the audit. Original participant text and large exports stay in the ignored local raw cache; public source URLs and checksums are tracked.

The immediate recommendation is a LinuxArena adapter and baseline gate, followed by the existing sensitivity specification. Human calibration remains blocked by Scale MRT's missing join field; no matching based on guesswork, derived human cost function or new trajectory generation is supplied.
