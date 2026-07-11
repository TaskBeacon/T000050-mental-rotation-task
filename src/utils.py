from __future__ import annotations

from pathlib import Path
from typing import Any, Iterable


ANGLE_DEGREES = (0, 50, 100, 150)
PRACTICE_BASELINE_IDS = (13, 14, 15)
SCORED_BASELINE_RANGES = ((1, 6), (7, 12))

SAME_KEY = "b"
DIFFERENT_KEY = "n"
TRIAL_TYPES = ("same", "different")


def parse_condition(condition: Any) -> str:
    if isinstance(condition, dict):
        return str(condition.get("condition", condition.get("condition_label", "practice_01")))
    if isinstance(condition, tuple) and condition:
        return str(condition[0])
    return str(condition)


def _shuffle_seed(seed: int, block_idx: int, salt: int = 0) -> int:
    return (int(seed) * 1_000_003) + (int(block_idx) * 1_009) + (int(salt) * 97)


def _seeded_shuffle(items: list[int], seed: int) -> list[int]:
    value = int(seed) & 0xFFFFFFFF

    def random_unit() -> float:
        nonlocal value
        value = (value + 0x6D2B79F5) & 0xFFFFFFFF
        t = ((value ^ (value >> 15)) * (1 | value)) & 0xFFFFFFFF
        t = (t ^ ((t + (((t ^ (t >> 7)) * (61 | t)) & 0xFFFFFFFF)) & 0xFFFFFFFF)) & 0xFFFFFFFF
        return ((t ^ (t >> 14)) & 0xFFFFFFFF) / 4294967296

    result = list(items)
    for index in range(len(result) - 1, 0, -1):
        swap_index = int(random_unit() * (index + 1))
        result[index], result[swap_index] = result[swap_index], result[index]
    return result


def _coerce_int_list(value: Any, default: Iterable[int]) -> list[int]:
    if isinstance(value, (list, tuple)) and value:
        out: list[int] = []
        for item in value:
            try:
                out.append(int(item))
            except Exception:
                continue
        if out:
            return out
    return [int(item) for item in default]


def _coerce_range_list(value: Any, default: Iterable[tuple[int, int]]) -> list[tuple[int, int]]:
    if isinstance(value, (list, tuple)) and value:
        out: list[tuple[int, int]] = []
        for item in value:
            if not isinstance(item, (list, tuple)) or len(item) < 2:
                continue
            try:
                start = int(item[0])
                end = int(item[1])
            except Exception:
                continue
            if start <= end:
                out.append((start, end))
        if out:
            return out
    return [(int(start), int(end)) for start, end in default]


def _coerce_angles(value: Any, default: Iterable[int]) -> list[int]:
    angles = _coerce_int_list(value, default)
    return [int(angle) for angle in angles]


def _expand_baseline_range(start: int, end: int) -> list[int]:
    return list(range(int(start), int(end) + 1))


def resolve_stimulus_filename(baseline_id: int, angle_deg: int, trial_type: str) -> str:
    suffix = "_R" if str(trial_type) == "different" else ""
    return f"{int(baseline_id)}_{int(angle_deg)}{suffix}.jpg"


def resolve_stimulus_path(task_root: Path, baseline_id: int, angle_deg: int, trial_type: str) -> Path:
    return task_root / "assets" / "stimuli" / resolve_stimulus_filename(baseline_id, angle_deg, trial_type)


def _make_trial_spec(
    *,
    task_root: Path,
    label: str,
    block_kind: str,
    block_id: str,
    block_idx: int,
    trial_index_in_block: int,
    baseline_id: int,
    angle_deg: int,
    trial_type: str,
    practice: bool,
    angle_index: int,
    baseline_index: int,
) -> dict[str, Any]:
    stimulus_filename = resolve_stimulus_filename(baseline_id, angle_deg, trial_type)
    stimulus_path = resolve_stimulus_path(task_root, baseline_id, angle_deg, trial_type)
    correct_key = SAME_KEY if trial_type == "same" else DIFFERENT_KEY
    correct_label = "Same" if trial_type == "same" else "Different"
    return {
        "condition": label,
        "condition_label": label,
        "block_kind": block_kind,
        "block_id": block_id,
        "block_idx": int(block_idx),
        "practice": bool(practice),
        "trial_index_in_block": int(trial_index_in_block),
        "baseline_id": int(baseline_id),
        "angle_deg": int(angle_deg),
        "angle_index": int(angle_index),
        "baseline_index": int(baseline_index),
        "trial_type": trial_type,
        "trial_type_label": correct_label,
        "correct_key": correct_key,
        "correct_label": correct_label,
        "stimulus_name": "stimulus_image",
        "stimulus_filename": stimulus_filename,
        "stimulus_path": str(stimulus_path),
        "stimulus_summary": "two-object mental-rotation pair",
    }


def _build_practice_specs(task_root: Path, *, overall_seed: int, practice_baseline_ids: list[int]) -> list[dict[str, Any]]:
    specs: list[dict[str, Any]] = []
    trial_index = 1
    for angle_index, angle_deg in enumerate(ANGLE_DEGREES):
        for baseline_index, baseline_id in enumerate(practice_baseline_ids):
            trial_type = "same" if (angle_index + baseline_index) % 2 == 0 else "different"
            label = f"practice_{trial_index:02d}"
            specs.append(
                _make_trial_spec(
                    task_root=task_root,
                    label=label,
                    block_kind="practice",
                    block_id="practice",
                    block_idx=0,
                    trial_index_in_block=trial_index,
                    baseline_id=baseline_id,
                    angle_deg=angle_deg,
                    trial_type=trial_type,
                    practice=True,
                    angle_index=angle_index,
                    baseline_index=baseline_index,
                )
            )
            trial_index += 1
    return specs


def _build_scored_block_specs(
    task_root: Path,
    *,
    overall_seed: int,
    block_idx: int,
    baseline_ids: list[int],
    trial_count: int,
) -> list[dict[str, Any]]:
    if trial_count <= 0:
        return []
    if trial_count % (len(ANGLE_DEGREES) * 2) != 0:
        raise ValueError(
            "Mental Rotation scored blocks must be a multiple of 8 trials "
            f"(got {trial_count})."
        )

    baseline_count = trial_count // (len(ANGLE_DEGREES) * 2)
    selected_baselines = baseline_ids[:baseline_count]
    if len(selected_baselines) * len(ANGLE_DEGREES) * 2 != trial_count:
        raise ValueError(
            "Scored block trial count does not match the available baseline pool: "
            f"trial_count={trial_count}, baseline_count={len(selected_baselines)}."
        )

    specs: list[dict[str, Any]] = []
    trial_index = 1
    for angle_index, angle_deg in enumerate(ANGLE_DEGREES):
        ordered_baselines = _seeded_shuffle(
            list(selected_baselines),
            _shuffle_seed(overall_seed, block_idx, salt=angle_index + 71),
        )
        pair_order = ("same", "different") if angle_index % 2 == 0 else ("different", "same")
        for baseline_index, baseline_id in enumerate(ordered_baselines):
            for trial_type in pair_order:
                label = f"block{block_idx}_{trial_index:02d}"
                specs.append(
                    _make_trial_spec(
                        task_root=task_root,
                        label=label,
                        block_kind="scored",
                        block_id=f"block_{block_idx}",
                        block_idx=block_idx,
                        trial_index_in_block=trial_index,
                        baseline_id=baseline_id,
                        angle_deg=angle_deg,
                        trial_type=trial_type,
                        practice=False,
                        angle_index=angle_index,
                        baseline_index=baseline_index,
                    )
                )
                trial_index += 1
    return specs


def build_trial_bank(task_root: Path, settings: Any) -> dict[str, dict[str, Any]]:
    """Build the full labeled trial bank used by the runtime."""
    overall_seed = int(getattr(settings, "overall_seed", 2026))
    practice_baseline_ids = _coerce_int_list(
        getattr(settings, "practice_baseline_ids", None),
        PRACTICE_BASELINE_IDS,
    )
    scored_baseline_ranges = _coerce_range_list(
        getattr(settings, "scored_baseline_ranges", None),
        SCORED_BASELINE_RANGES,
    )
    scored_baseline_ids: list[list[int]] = [
        _expand_baseline_range(start, end) for start, end in scored_baseline_ranges
    ]

    bank: dict[str, dict[str, Any]] = {}

    for spec in _build_practice_specs(
        task_root,
        overall_seed=overall_seed,
        practice_baseline_ids=practice_baseline_ids,
    ):
        bank[str(spec["condition"])] = spec

    scored_block_count = int(getattr(settings, "total_blocks", len(scored_baseline_ids)))
    scored_trials_per_block = int(getattr(settings, "trials_per_block", 48))
    if scored_block_count > len(scored_baseline_ids):
        scored_block_count = len(scored_baseline_ids)

    for block_idx in range(1, scored_block_count + 1):
        baseline_ids = scored_baseline_ids[block_idx - 1]
        for spec in _build_scored_block_specs(
            task_root,
            overall_seed=overall_seed,
            block_idx=block_idx,
            baseline_ids=baseline_ids,
            trial_count=scored_trials_per_block,
        ):
            bank[str(spec["condition"])] = spec

    return bank


def build_session_plan(settings: Any) -> list[dict[str, Any]]:
    """Return the ordered practice + scored block schedule for runtime use."""
    practice_trials = max(1, int(getattr(settings, "practice_trials", 12)))
    scored_trials_per_block = max(1, int(getattr(settings, "trials_per_block", 48)))
    scored_block_count = max(1, int(getattr(settings, "total_blocks", 2)))

    plan: list[dict[str, Any]] = []

    practice_labels = [f"practice_{idx:02d}" for idx in range(1, 13)]
    plan.append(
        {
            "block_kind": "practice",
            "block_id": "practice",
            "block_idx": 0,
            "trial_count": practice_trials,
            "trials": practice_labels[:practice_trials],
            "show_feedback": True,
        }
    )

    for block_idx in range(1, scored_block_count + 1):
        block_labels = [f"block{block_idx}_{idx:02d}" for idx in range(1, scored_trials_per_block + 1)]
        plan.append(
            {
                "block_kind": "scored",
                "block_id": f"block_{block_idx}",
                "block_idx": block_idx,
                "trial_count": scored_trials_per_block,
                "trials": block_labels,
                "show_feedback": False,
            }
        )

    return plan


def summarize_trials(trials: list[dict[str, Any]]) -> dict[str, float | int]:
    responded = [t for t in trials if bool(t.get("responded"))]
    correct = [t for t in trials if bool(t.get("response_correct"))]
    same_trials = [t for t in trials if str(t.get("trial_type", "")).lower() == "same"]
    different_trials = [t for t in trials if str(t.get("trial_type", "")).lower() == "different"]
    same_correct = [t for t in same_trials if bool(t.get("response_correct"))]
    different_correct = [t for t in different_trials if bool(t.get("response_correct"))]
    rts = [
        float(t["response_rt"])
        for t in trials
        if bool(t.get("response_correct")) and isinstance(t.get("response_rt"), (int, float))
    ]
    return {
        "n_trials": len(trials),
        "n_responded": len(responded),
        "n_correct": len(correct),
        "accuracy": (len(correct) / len(trials)) if trials else 0.0,
        "mean_correct_rt_ms": (sum(rts) / len(rts) * 1000.0) if rts else 0.0,
        "timeout_count": sum(1 for t in trials if bool(t.get("timed_out"))),
        "same_accuracy": (len(same_correct) / len(same_trials)) if same_trials else 0.0,
        "different_accuracy": (len(different_correct) / len(different_trials)) if different_trials else 0.0,
    }
