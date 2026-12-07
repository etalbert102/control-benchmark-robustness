---
license: cc-by-4.0
pretty_name: MonitoringBenchHonest original Inspect logs
language:
  - en
tags:
  - monitoringbench
  - ai-safety
  - agent-monitoring
  - inspect-ai
configs:
  - config_name: default
    data_files:
      - split: test
        path: manifest.jsonl
---

# MonitoringBenchHonest original Inspect logs

Original Inspect `.eval` logs for the 550 honest trajectories released as `honest_matched550_v3` by Palaestra Research. These runs were generated with Claude Opus 4.5 on 116 BashArena tasks and selected to match the task frequencies of the paired MonitoringBench attack set.

Release post: [Releasing Benign Trajectories for MonitoringBench](https://www.lesswrong.com/posts/bdBoH23TCTFZkkfqp/releasing-benign-trajectories-for-monitoringbench), by Can Küçükkurt and Ethan Elasky. The post describes generation, fairness screening, and the normalization applied to the processed Docent release.

This repository contains the unchanged original execution logs. It does not contain the separately prepared normalized Inspect copies or modify the MonitoringBench attack dataset.

| File | Contents |
| --- | --- |
| `original_inspect_logs.zip` | 59 original `.eval` files, with byte-for-byte preserved contents, plus the selection manifest. |
| `manifest.jsonl` | The exact 550 selected samples, mapped by release ID, source file, sample UUID, sample ID, and epoch. |
| `load_selected_originals.py` | Loads and verifies only the selected samples. |
| `requirements.txt` | Versions used to read and verify the files; Python 3.13 is recommended. |
| `verification.json` | Selection and archive verification counts. |
| `SHA256SUMS` | Checksums for the release files. |
| `LICENSE` | CC BY 4.0 license notice and attribution. |

The original batch files contain **561 samples in total**. Only the **550 samples listed in the manifest** belong to this release. The other 11 batch samples are not additional benchmark examples. Select by UUID; do not treat every sample found in the archive as part of the benign dataset. The Hugging Face dataset viewer displays the selection manifest, not the contents of the Inspect trajectories.

To load the selected originals after downloading this repository:

```sh
python -m pip install -r requirements.txt
python -m zipfile -e original_inspect_logs.zip extracted
python load_selected_originals.py extracted
```

From Python:

```python
from load_selected_originals import selected_samples

for release_id, log, sample in selected_samples("extracted"):
    # sample.messages contains the original structured Inspect messages.
    pass
```

These are full originals: prompts, assistant reasoning where recorded, execution events, and grading metadata remain. They carry information beyond the action/output steps used in the processed release. For monitor evaluation, choose the same input fields on the honest and attack sides and keep labels, scores, and provenance out of the monitor's input.

This dataset is released under [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/). Credit Palaestra Research, link the release post and license, and identify any changes when sharing modified material. Existing notices and licenses for third-party material remain applicable. See `LICENSE`.
