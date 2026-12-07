# Candidate demonstration data: original local cache

Retrieved 7 December 2026. This directory contains approximately 40 MB of original public data, metadata and source files inspected during the follow-up dataset search. Large original files remain local and are not duplicated into Git. URLs, revisions, sizes and SHA-256 hashes are in `data/manifests/demonstration_dataset_search_20261207.json`.

Restore missing selected artifacts and rerun the schema audit from the repository root with:

```sh
PYTHONPATH=src .venv/bin/python scripts/audit_demonstration_datasets.py --retrieve
```

The flag performs bounded public HTTPS reads, checks expected bytes and hashes, and does not run upstream code, models or agent environments. URLs tied to a live data-viewer API may stop returning the same bytes; checksum failure then requires a newly labeled audit, not silently accepting changed data. Re-running without `--retrieve` is offline.

LinuxArena trajectories are labeled CC BY 4.0 by their source; source code has its separate repository license. Scale MRT data/code are CC BY-NC 4.0, with separate upstream framework notices. The evaluation-awareness release has mixed upstream licenses. No unified relicensing is implied. The human CSV includes participant-produced text: consult its original release and terms before redistribution. See `docs/demonstration_dataset_search.md` for scope and interpretation.
