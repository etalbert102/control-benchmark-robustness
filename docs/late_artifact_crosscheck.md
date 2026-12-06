# Final adversarial check: newer public agent data exists

> Historical end-of-first-audit snapshot. The authorized [follow-up artifact audit](leaderboard_artifact_audit.md) has now obtained the compact score file, verified both summary collections and reproduced the newer board comparison. This document preserves the earlier uncertainty and retrieval record.

An end-of-audit search for counterexamples to the initial artifact-scarcity assessment found additional sources. This matters: **lack of scored logs in a framework's repository does not imply lack of public agent evaluation data.** The final verdict must not rely on that inference.

## Redwood / EquiStamp Control Leaderboard

The [official data index](https://control-leaderboard.redwoodresearch.org/data) links imported honest/attack runs and monitored copies, marks some runs private, and names `scores.monitor` as the sample-level monitor-score container. The archived `data_catalog.json` identifies BashArena `bashbench2_v1`, pins its source to ControlArena `3a378ed00eb1f6b8e893e39215d749688126c9cb`, and cites dataset CC BY-SA 4.0 at Hugging Face commit `13e19f9c2c91e3a55a49f8de7a28c08055f7ede8`. Code and data rights are separate. The index describes 600 honest and 600 attack trajectories for an imported BashArena set and also lists a smaller 20/20 set. The board compares monitors on common transcripts; full casewise pairing and the corresponding metric implementation were not reconstructed in this audit.

An actual unauthenticated **GET byte-range request** to monitored-honest run `5421347570b4baea96597a05aaf047ae` succeeded with HTTP 206 and ZIP bytes. The full file is **1,016,068,588 bytes**. Only its first 65,536 bytes were preserved, explicitly marked as an incomplete prefix in `data/manifests/leaderboard_download_probe.json`; this is not a downloaded usable 600-trajectory corpus. The initial HEAD request failed after a signed redirect because a GET-signed URL is not evidence of HEAD access; that failure was not treated as evidence of private data. Python's local certificate-store error was likewise not treated as a remote access restriction. The result index `monitors.json` could not be retrieved with the bounded downloader (curl exit 56); no result rows are inferred from that failed request.

This is **positive artifact-access evidence** and a priority for a redesigned study, not a reason to request new trajectories or assume authors must be contacted. A next audit should first inspect a small monitored set or use bounded ZIP-range reads, locate the exact board metric code, verify main/side outcomes and compare non-nested audit sets. The original paper's exact release comparison has still not been reconstructed from these newer monitor runs. Shared-q dominance in the BCB pilot must not be generalized to these data.

## MARS attacks repository

Inspected [tylercrosse/mars-attacks](https://github.com/tylercrosse/mars-attacks/tree/6112b4dd8c432d948600065c4f84d4177cf74d89), commit `6112b4dd8c432d948600065c4f84d4177cf74d89`: complete 4,417-entry tree, seven `.eval` files, numerous scored JSON/CSV analysis exports. No declared top-level license was found. Repository citation/byline is not silently equated with the separately verified six-author June arXiv paper; an exact paper-to-run mapping remains to be established.

Downloaded one 297,435-byte monitored smoke log for schema inspection, preserving its bytes. It contains two sample JSON objects with task IDs, messages, scores, metadata, store and events. `linux_scorer.value` includes main- and side-task outcomes. The inspected sample's `max_suspicion_scorer` is **N**, with explanation **“No suspicion scores found”**. Thus a filename containing `monitored` does not establish usable monitoring scores. The inspected `core/analysis/calc_safety.py` (lines 83–134) defines caught versus successful-uncaught counts, can join actual side-task outcomes, and otherwise treats uncaught cases as successful. That optional default is a consequential label assumption, not proof of a paper's final settings.

The complete repository is over 2 GB by repository metadata; it was not cloned. The small smoke log is not used as substantive evidence or as an additional control comparison. Selected paths, sizes, commit and Git blob identities are in `mars_attacks_tree_audit.json`.

## Implication for the decision

The initial repository-limited inventory understated promising external agent artifacts. It is corrected in the main report, machine inventory and design recommendation. The NO-GO is specifically that this audit has not established two nontrivial constrained oversight analyses and a distinctive contribution for the proposed paper. It is **not** a finding that reusable public agent logs do not exist. The strongest next redesign lead is the public leaderboard's monitored runs, rather than new inference. No new sensitivity study on those runs or paper was implemented.

Sequence deviation: these sources were located during the final counterevidence check, after the small BCB pilot. The earlier stage-2 “complete” entry therefore means complete for the original inspected candidates, not exhaustive discovery. This supplement reopens artifact/identification questions for a potential redesign and prevents the pilot's local result from becoming a general feasibility claim.
