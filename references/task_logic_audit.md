# Task Logic Audit

## 1. Paradigm Intent

- Task: Mental Rotation Task
- Primary construct: spatial transformation / visuospatial mental rotation
- Manipulated factors:
  - angular disparity: 0, 50, 100, 150 degrees
  - trial type: same versus different
  - practice versus scored trials
  - block membership: block 1 versus block 2
- Dependent measures:
  - accuracy
  - response time
  - timeout rate
  - angle-by-trial-type performance slope
- Key citations:
  - W1999320264, validation of a 384-item 3D mental-rotation stimulus set with a 96-item behavioral subset
  - W4248194214, meta-analysis/review showing linear RT and error growth with angular disparity
  - W2749977569, psychometric discussion of what the mental rotation test measures
  - W2011534632, related spatial/object visualization construct evidence

## 2. Block/Trial Workflow

### Block Structure

- Total blocks: 2 scored blocks, plus 12 practice trials before block 1
- Trials per scored block: 48
- Practice trials: 12
- Randomization/counterbalancing:
  - each scored block contains 6 baseline objects
  - each scored block contains all 4 angular disparities
  - each scored block contains both same and different trials
  - baseline, angle and trial type are enumerated before shuffling the complete label list of each block
  - Python Random and the browser-compatible shuffle use 2026 for practice and 2027 and 2028 for scored blocks
  - this implementation choice removes a deterministic answer cue but does not prohibit chance runs of repeated responses
- Condition weight policy:
  - no weighted generation
  - `task.condition_weights` is left null
  - block balance is handled by a custom generator, not by weighted labels
- Condition generation method:
  - custom generator
  - label-only generation is insufficient because the protocol requires a fixed 6-object partition per block and balanced same/different and angle counts
  - generated data shape: list of dicts with `baseline_id`, `angle_deg`, `trial_type`, `practice`, `block_idx`, `stimulus_filename`, `stimulus_path`, and `correct_key`
- Runtime-generated trial values:
  - `stimulus_path` is derived from the figshare JPG archive naming convention
  - `correct_key` is derived from `trial_type`
  - block order is deterministic from `overall_seed` plus `block_idx`
  - practice trial selection is deterministic from reserved baseline-object IDs

### Trial State Machine

1. State name: instruction screen
   - Onset trigger: `exp_onset`
   - Stimuli shown: task instructions and key mapping
   - Valid keys: `space`
   - Timeout behavior: wait for `space`
   - Next state: pre-trial blank

2. State name: pre-trial blank
   - Onset trigger: `blank_onset`
   - Stimuli shown: blank black screen for 250 ms
   - Valid keys: none
   - Timeout behavior: fixed duration
   - Next state: stimulus display

3. State name: stimulus display
   - Onset trigger: `stimulus_onset`
   - Stimuli shown: one full mental-rotation JPG stimulus pair from the figshare archive
   - Valid keys: `b`, `n`
   - Timeout behavior: 7500 ms response window, then timeout
   - Next state: practice feedback if practice trial, otherwise next trial / block summary

4. State name: practice feedback
   - Onset trigger: `practice_feedback_onset`
   - Stimuli shown: correctness feedback only for practice trials
   - Valid keys: none
   - Timeout behavior: fixed short feedback duration
   - Next state: next trial or block summary

5. State name: block summary
   - Onset trigger: `block_break_onset`
   - Stimuli shown: block-level accuracy and mean correct RT summary
   - Valid keys: `space`
   - Timeout behavior: wait for `space`
   - Next state: next scored block. The last scored trial proceeds directly to the final summary.

6. State name: final summary
   - Onset trigger: `exp_end`
   - Stimuli shown: final accuracy, mean RT, timeout count, and exit prompt
   - Valid keys: `space`
   - Timeout behavior: wait for `space`
   - Next state: quit

## 3. Condition Semantics

Condition families are expanded into concrete trial instances at runtime from the figshare archive:

- Condition ID: `practice`
  - Participant-facing meaning: training trials using unused mental-rotation stimuli
  - Concrete stimulus realization: 3D object-pair JPGs drawn from reserved baseline objects outside the scored blocks
  - Outcome rules: practice responses are followed by correctness feedback

- Condition ID: `same_0`
  - Participant-facing meaning: identical object pair with 0-degree angular disparity
  - Concrete stimulus realization: left baseline object and right object that can be aligned by vertical-axis rotation with no disparity
  - Outcome rules: `b` is correct

- Condition ID: `same_50`
  - Participant-facing meaning: same pair at 50 degrees
  - Concrete stimulus realization: same object pair rotated by 50 degrees
  - Outcome rules: `b` is correct

- Condition ID: `same_100`
  - Participant-facing meaning: same pair at 100 degrees
  - Concrete stimulus realization: same object pair rotated by 100 degrees
  - Outcome rules: `b` is correct

- Condition ID: `same_150`
  - Participant-facing meaning: same pair at 150 degrees
  - Concrete stimulus realization: same object pair rotated by 150 degrees
  - Outcome rules: `b` is correct

- Condition ID: `different_0`
  - Participant-facing meaning: mirror-incompatible pair at 0 degrees
  - Concrete stimulus realization: pseudo-mirror target object that cannot be aligned by vertical-axis rotation
  - Outcome rules: `n` is correct

- Condition ID: `different_50`
  - Participant-facing meaning: mirror-incompatible pair at 50 degrees
  - Concrete stimulus realization: pseudo-mirror target object inherited from the 50-degree same trial
  - Outcome rules: `n` is correct

- Condition ID: `different_100`
  - Participant-facing meaning: mirror-incompatible pair at 100 degrees
  - Concrete stimulus realization: pseudo-mirror target object inherited from the 100-degree same trial
  - Outcome rules: `n` is correct

- Condition ID: `different_150`
  - Participant-facing meaning: mirror-incompatible pair at 150 degrees
  - Concrete stimulus realization: pseudo-mirror target object inherited from the 150-degree same trial
  - Outcome rules: `n` is correct

Participant-facing text and stimuli are defined as follows:

- Participant-facing text source: `config/config.yaml` and its mode-specific companions
- Why this source is appropriate for auditability: instructions, feedback text, and summary text remain centralized and can be localized without changing trial logic
- Localization strategy: all participant-facing wording stays in config; the runtime only selects the correct stimulus image and response key from condition metadata

## 4. Response and Scoring Rules

Practice rows remain in the export and are excluded from reported accuracy, latency and omission counts. The denominator is the scored trial count. Only correct responses with numeric RT enter mean RT. A timeout has no key or RT. The final summary displays a dash for an unavailable mean.

- Response mapping:
  - `b` = same
  - `n` = different
- Response key source:
  - config-defined response key list
- Missing-response policy:
  - record timeout after 7500 ms
  - on practice trials, show timeout feedback
  - on scored trials, advance without feedback
- Correctness logic:
  - correct if the pressed key matches the trial type
  - `same` trials require `b`
  - `different` trials require `n`
- Reward/penalty updates:
  - none
  - this task is a pure accuracy/RT task
- Running metrics:
  - overall accuracy
  - block accuracy
  - mean correct RT
  - timeout count
  - angle-stratified RT/error summaries can be derived from saved trial data

## 5. Stimulus Layout Plan

For every screen with multiple simultaneous options/stimuli:

- Screen name: instruction screen
  - Stimulus IDs shown together: `instruction_text`
  - Layout anchors (`pos`): centered text block
  - Size/spacing (`height`, width, wrap): 28 px height, wrap width ~1040 px
  - Readability/overlap checks: single text block only
  - Rationale: explains the response mapping and trial structure before task onset

- Screen name: mental-rotation trial display
  - Stimulus IDs shown together: one JPG stimulus image only
  - Layout anchors (`pos`): centered image
  - Size/spacing (`height`, width, wrap): fit to the archive aspect ratio; no overlapping text on the stimulus itself
  - Readability/overlap checks: image is shown alone so the pair is clearly visible
  - Rationale: the archive already contains the left/right object pair and black background

- Screen name: practice feedback
  - Stimulus IDs shown together: `practice_feedback_correct`, `practice_feedback_incorrect`, or `practice_feedback_timeout`
  - Layout anchors (`pos`): centered text block
  - Size/spacing (`height`, width, wrap): 30 px height, wrap width ~760 px
  - Readability/overlap checks: single text block only
  - Rationale: provides practice-only corrective feedback

- Screen name: block summary
  - Stimulus IDs shown together: `block_break`
  - Layout anchors (`pos`): centered text block
  - Size/spacing (`height`, width, wrap): 26 px height, wrap width ~1000 px
  - Readability/overlap checks: summary text should fit on one screen
  - Rationale: gives block-level progress before the next block

## 6. Trigger Plan

- `exp_onset`: experiment start
- `exp_end`: experiment end
- `block_onset`: scored block onset
- `block_end`: scored block end
- `blank_onset`: pre-trial blank onset
- `stimulus_onset`: mental-rotation image onset
- `response_b`: same response
- `response_n`: different response
- `response_timeout`: response deadline reached without a keypress
- `practice_feedback_onset`: practice feedback onset
- `block_break_onset`: block summary onset

## 7. Architecture Decisions (Auditability)

- `main.py` runtime flow style: simple mode-aware flow with a custom per-block trial generator and direct trial execution
- `utils.py` used? yes
- If yes, exact purpose:
  - figshare stimulus path resolution
  - deterministic block and practice trial generation
  - balanced same/different and angular-disparity scheduling
  - task-sampler difficulty profiling by angle and trial type
- Custom controller used? no
- If yes, why PsyFlow-native path is insufficient:
  - not applicable
- Custom condition generator used? yes
- If yes, why PsyFlow-native path is insufficient:
  - the task requires a fixed 6-object partition per scored block and a deterministic 96-trial validation-style sequence that preserves angle and same/different balance
- Legacy/backward-compatibility fallback logic required? no

## 8. Inference Log

- Decision: use the public figshare JPG archive as the stimulus source
  - Why inference was required: the paper describes the archive and file naming, but the runtime must still choose a concrete local asset directory
  - Citation-supported rationale: the paper states all 384 stimuli are freely available and that the 96-item validation subset is drawn from them

- Decision: split the 96 test trials into two 48-trial blocks using baseline objects 1-6 and 7-12
  - Why inference was required: the paper states that the 96-item subset can be divided into independent subsets, but the exact subset IDs are not directly text-extractable from the PDF
  - Citation-supported rationale: the paper explicitly says the stimulus set can be divided into 2 to 4 independent subsets and that each subset can preserve 24 trials per rotation level after collapsing same/different

- Decision: use reserved baseline objects 13-15 for practice
  - Why inference was required: the paper states that practice trials should use stimuli not used in the actual experiment, but it does not prescribe a specific practice subset in the text extract
  - Citation-supported rationale: the full archive contains 48 baseline objects, so reserving a small disjoint subset is consistent with the published structure

- Decision: use a 7500 ms response deadline and show a practice-only timeout feedback screen
  - Why inference was required: the paper gives the deadline but does not specify the exact timeout feedback behavior
  - Citation-supported rationale: the published validation procedure used a 7500 ms deadline and practice feedback on pretest trials

## Contract Note

- Participant-facing labels/instructions/options should be config-defined whenever possible.
- `src/run_trial.py` should not hardcode participant-facing text that would require code edits for localization.
