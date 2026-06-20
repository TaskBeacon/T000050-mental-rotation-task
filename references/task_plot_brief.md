# Task Plot Brief

- Task: Mental Rotation Task
- Figure title: Mental Rotation Task
- Subtitle: Construct: spatial transformation / visuospatial mental rotation
- Source priority: `taskbeacon.yaml`, `references/task_logic_audit.md`, stimulus assets, then runtime files.
- Note: `README.md`, `config/config.yaml`, and `src/run_trial.py` currently contain Matrix Reasoning content copied from T000049. The diagram follows the repository metadata and Mental Rotation task logic audit instead of that inconsistent copied content.

## Timeline Rows

1. Practice trials
2. Scored block 1
3. Scored block 2

## Trial Flow

Each practice trial:

1. Pre-trial blank, 250 ms.
2. Stimulus display, up to 7500 ms, showing a two-object mental-rotation pair.
3. Participant responds with `B` for same or `N` for different.
4. Practice feedback, brief fixed duration, showing correct / incorrect / timeout feedback.

Each scored trial:

1. Pre-trial blank, 250 ms.
2. Stimulus display, up to 7500 ms, showing a two-object mental-rotation pair.
3. Participant responds with `B` for same or `N` for different.
4. No trial feedback; advance to the next trial.

Block and session screens:

- Instructions require `SPACE`.
- Each scored block has 48 trials.
- The task uses 12 practice trials before scored block 1.
- Block summary screens require `SPACE`.
- Final summary screen requires `SPACE`.

## Conditions

- Practice trials use reserved baseline object IDs 13-15.
- Scored trials vary angular disparity: 0, 50, 100, and 150 degrees.
- Scored trials vary trial type: same versus different.
- Same trials are correct with `B`; different trials are correct with `N`.
