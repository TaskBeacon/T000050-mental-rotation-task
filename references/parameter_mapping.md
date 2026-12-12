# Parameter Mapping

## Mapping Table

| Parameter ID | Config Path | Implemented Value | Source Paper ID | Evidence (quote/figure/table) | Decision Type | Notes |
|---|---|---|---|---|---|---|
| `task_name` | `task.task_name` | `Mental Rotation Task` | `W1999320264` | Published 3D mental-rotation stimulus set and validation procedure. | `derived` | Aligns task identity with metadata and stimulus archive. |
| `total_blocks` | `task.total_blocks` | `2` | `W1999320264` | Validation subset can be split into independent subsets/blocks. | `inferred` | Human profile uses two scored blocks. |
| `total_trials` | `task.total_trials` | `96` | `W1999320264` | 96-item validation-style subset. | `inferred` | Represents scored trials; practice trials are configured separately. |
| `trial_per_block` | `task.trial_per_block` | `48` | `W1999320264` | Balanced block split of the 96 scored trials. | `inferred` | Each scored block has 6 baseline objects x 4 angles x same/different. |
| `practice_trials` | `task.practice_trials` | `12` | `W1999320264` | Practice/pretest trials use stimuli not used in the actual experiment. | `inferred` | Uses reserved baseline IDs 13-15. |
| `conditions` | `task.conditions` | `practice`, `same_0`, `different_0`, `same_50`, `different_50`, `same_100`, `different_100`, `same_150`, `different_150` | `W4248194214`; `W1999320264` | Mental rotation varies angular disparity and same/different judgment. | `derived` | Concrete trial labels are generated in `src/utils.py`. |
| `condition_weights` | `task.condition_weights` | `null` | `W1999320264` | Balance is enforced by the custom trial bank. | `derived` | Label-level weighting is not used. |
| `practice_baseline_ids` | `task.practice_baseline_ids` | `[13, 14, 15]` | `W1999320264` | Practice stimuli should be disjoint from scored stimuli. | `inferred` | Reserved local archive IDs. |
| `scored_baseline_ranges` | `task.scored_baseline_ranges` | `[1, 6]`, `[7, 12]` | `W1999320264` | Validation subsets can preserve rotation-level balance. | `inferred` | Produces two 48-trial scored blocks. |
| `angle_degrees` | `task.angle_degrees` | `[0, 50, 100, 150]` | `W1999320264`; `W4248194214` | Mental rotation effects are measured across angular disparity. | `derived` | Matches available local stimulus filenames. |
| `response_keys` | `task.response_keys` | `[b, n]` | `W1999320264` | Same/different keyboard decision. | `inferred` | `b` = Same, `n` = Different. |
| `same_key` | `task.same_key` | `b` | `W1999320264` | Same/different keyboard decision. | `inferred` | Used for response scoring and triggers. |
| `different_key` | `task.different_key` | `n` | `W1999320264` | Same/different keyboard decision. | `inferred` | Used for response scoring and triggers. |
| `overall_seed` | `task.overall_seed` | `2026` | `W1999320264` | Deterministic block construction is required for audit/replay. | `implementation` | Add the block index and shuffle all item labels within that block. |
| `blank_duration` | `timing.blank_duration` | `0.25` s | `W1999320264` | Brief pre-stimulus interval before object-pair display. | `inferred` | Matches task logic audit and task-flow figure. |
| `response_deadline` | `timing.response_deadline` | `7.5` s | `W1999320264` | Validation procedure used a 7500 ms deadline. | `derived` | Timeout records no response. |
| `practice_feedback_duration` | `timing.practice_feedback_duration` | `0.8` s | `W1999320264` | Practice feedback is provided before scored trials. | `inferred` | Scored trials have no trial-level feedback. |
| `blank_onset` | `triggers.map.blank_onset` | `21` | `W1999320264` | Pre-stimulus blank phase. | `implementation` | Sent via `StimUnit.show`. |
| `stimulus_onset` | `triggers.map.stimulus_onset` | `30` | `W1999320264` | Object-pair response display. | `implementation` | Sent via `StimUnit.capture_response`. |
| `response_b` | `triggers.map.response_b` | `41` | `W1999320264` | Same response. | `implementation` | Key-specific response trigger. |
| `response_n` | `triggers.map.response_n` | `42` | `W1999320264` | Different response. | `implementation` | Key-specific response trigger. |
| `response_timeout` | `triggers.map.response_timeout` | `45` | `W1999320264` | Response deadline timeout. | `implementation` | Sent on no response. |
| `practice_feedback_onset` | `triggers.map.practice_feedback_onset` | `50` | `W1999320264` | Practice-only correctness feedback. | `implementation` | Not used for scored trials. |
| `block_break_onset` | `triggers.map.block_break_onset` | `55` | `W1999320264` | Block-level progress screen. | `implementation` | Sent before scored block summary. |
