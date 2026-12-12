# CHANGELOG

All notable development changes for `T000050-mental-rotation-task` are documented here.

## Unreleased (2026-12-12)

- Shuffle complete blocks after constructing balanced image cells so a paired answer does not always follow its counterpart.
- Run the resulting labels through BlockUnit and record session identity and the shuffle seed.
- Exclude practice from final scores, keep timeouts in accuracy and report missing correct RT explicitly.
- Add schedule, image, response mapping and summary tests for all four profiles.

## [v0.1.0-dev] - 2026-07-11

### Added

- Added canonical Mental Rotation task documentation and reference mappings for the repaired T000050 implementation.

### Changed

- Replaced stale copied runtime, config, README, changelog, asset notes, and reference mappings with the intended Mental Rotation task.
- Reconnected `main.py` to the deterministic Mental Rotation session plan and trial bank from `src/utils.py`.
- Rewrote `src/run_trial.py` around the canonical Mental Rotation flow: blank screen, image response window, and practice-only feedback.
- Aligned QA, scripted simulation, and sampler simulation configs with same/different `B`/`N` response semantics and short validation profiles.
- Updated the sampler responder to model practice status and angular disparity rather than matrix item difficulty.

### Fixed

- Fixed the T000050/H000050 drift where metadata and assets described Mental Rotation but runtime files still carried the previous task scaffold.

### Notes

- The generated task-flow figure already reflected the Mental Rotation design and remains embedded in `README.md`.
