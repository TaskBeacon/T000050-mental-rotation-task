# Task Plot Review

- Flow: Practice trials show a 250 ms blank, a 7500 ms mental-rotation response display, and practice-only feedback. Scored trials show the same blank and response display, then advance without feedback.
- Conditions: Diagram covers practice trials plus two scored blocks. Scored trials vary angular disparity 0 / 50 / 100 / 150 degrees and same versus different trial type.
- Timing: Diagram uses 250 ms blank and 7500 ms response window from `references/task_logic_audit.md`.
- Keys: Diagram shows `B` for same and `N` for different.
- README embed: `README.md` already contains `![Task Flow](task_flow.png)` under `## 2. Task Flow`.
- Logo/header: Raw model output leaves blank header space; final `task_flow.png` is produced by `apply_taskbeacon_watermark.ps1`.
- Consistency note: `README.md`, `config/config.yaml`, `src/run_trial.py`, and the removed legacy plot spec contain Matrix Reasoning content copied from T000049. The updated task-flow artifact follows `taskbeacon.yaml` and `references/task_logic_audit.md` for the Mental Rotation task.
