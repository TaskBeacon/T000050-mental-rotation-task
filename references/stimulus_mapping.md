# Stimulus Mapping

Map each implemented condition/stimulus to the selected literature source.
All unresolved markers must be removed before publish.

## Mapping Table

| Condition | Stage/Phase | Stimulus IDs | Participant-Facing Content | Source Paper ID | Evidence (quote/figure/table) | Implementation Mode | Asset References | Notes |
|---|---|---|---|---|---|---|---|---|
| instruction screen | instruction | `instruction_text` | Instructions explaining the same/different mental-rotation judgment and `B`/`N` response mapping | `W1999320264` | Mental rotation validation procedure uses same/different object-pair judgments. | `psychopy_builtin` | `config/config.yaml`; mode-specific configs | Config-defined static text. |
| pre-trial blank | blank_screen | `blank_screen` | Black blank screen before each object-pair stimulus | `W1999320264` | Brief pre-stimulus interval before object-pair display. | `psychopy_builtin` | `config/*.yaml` | 0.25 s fixed duration. |
| `practice` | response_window; practice_feedback | `stimulus_image`, `practice_feedback_correct`, `practice_feedback_incorrect`, `practice_feedback_timeout` | Reserved object-pair JPGs from baseline IDs 13-15; practice feedback follows response or timeout | `W1999320264` | Practice stimuli should be separate from the actual experiment and may provide feedback. | `licensed_external_asset` | `assets/stimuli/13_*`; `assets/stimuli/14_*`; `assets/stimuli/15_*` | Concrete practice labels are `practice_01` through `practice_12`. |
| `same_0` | response_window | `stimulus_image` | Two-object JPG where both objects are the same object at 0 degrees | `W1999320264`; `W4248194214` | Mental rotation manipulates angular disparity and same/different status. | `licensed_external_asset` | `assets/stimuli/*_0.jpg` | Correct key is `b`. |
| `different_0` | response_window | `stimulus_image` | Two-object JPG where objects are different mirror-image objects at 0 degrees | `W1999320264`; `W4248194214` | Mental rotation manipulates angular disparity and same/different status. | `licensed_external_asset` | `assets/stimuli/*_0_R.jpg` | Correct key is `n`. |
| `same_50` | response_window | `stimulus_image` | Same-object pair at 50 degrees angular disparity | `W1999320264`; `W4248194214` | Mental rotation manipulates angular disparity and same/different status. | `licensed_external_asset` | `assets/stimuli/*_50.jpg` | Correct key is `b`. |
| `different_50` | response_window | `stimulus_image` | Different mirror-image pair at 50 degrees angular disparity | `W1999320264`; `W4248194214` | Mental rotation manipulates angular disparity and same/different status. | `licensed_external_asset` | `assets/stimuli/*_50_R.jpg` | Correct key is `n`. |
| `same_100` | response_window | `stimulus_image` | Same-object pair at 100 degrees angular disparity | `W1999320264`; `W4248194214` | Mental rotation manipulates angular disparity and same/different status. | `licensed_external_asset` | `assets/stimuli/*_100.jpg` | Correct key is `b`. |
| `different_100` | response_window | `stimulus_image` | Different mirror-image pair at 100 degrees angular disparity | `W1999320264`; `W4248194214` | Mental rotation manipulates angular disparity and same/different status. | `licensed_external_asset` | `assets/stimuli/*_100_R.jpg` | Correct key is `n`. |
| `same_150` | response_window | `stimulus_image` | Same-object pair at 150 degrees angular disparity | `W1999320264`; `W4248194214` | Mental rotation manipulates angular disparity and same/different status. | `licensed_external_asset` | `assets/stimuli/*_150.jpg` | Correct key is `b`. |
| `different_150` | response_window | `stimulus_image` | Different mirror-image pair at 150 degrees angular disparity | `W1999320264`; `W4248194214` | Mental rotation manipulates angular disparity and same/different status. | `licensed_external_asset` | `assets/stimuli/*_150_R.jpg` | Correct key is `n`. |
| practice transition | practice_break | `practice_break` | Text screen marking the transition from practice to scored blocks | `W1999320264` | Practice precedes scored trials. | `psychopy_builtin` | `config/*.yaml` | Waits for `SPACE`. |
| scored block summary | block_break | `block_break` | Block accuracy, mean correct RT, and timeout count | `W1999320264` | Block-level pacing and progress feedback. | `psychopy_builtin` | `config/*.yaml` | Shown only between scored blocks. |
| final summary | good_bye | `good_bye` | Final trial count, accuracy, mean correct RT, and timeout count | `W1999320264` | End-of-task summary screen. | `psychopy_builtin` | `config/*.yaml` | Waits for `SPACE` before exit. |

Accepted implementation modes:
- `psychopy_builtin`
- `generated_reference_asset`
- `licensed_external_asset`

Decision rule:
- Participant-facing text should be configured in `config/*.yaml` stimuli and referenced via stimulus IDs.
