from __future__ import annotations

from functools import partial
from pathlib import Path
from typing import Any

from psyflow import StimUnit, next_trial_id, set_trial_context

from .utils import DIFFERENT_KEY, SAME_KEY


def _duration(settings: Any, name: str, fallback: float) -> float:
    timing = dict(getattr(settings, "timing", {}) or {})
    value = timing.get(name, getattr(settings, name, fallback))
    try:
        duration = float(value)
    except Exception:
        return float(fallback)
    return duration / 1000.0 if duration > 100.0 else duration


def _trial_spec(condition: Any, settings: Any) -> dict[str, Any]:
    if isinstance(condition, dict):
        return dict(condition)

    label = str(condition)
    bank = dict(getattr(settings, "trial_bank", {}) or {})
    if label not in bank:
        raise KeyError(f"Mental Rotation trial condition {label!r} is not defined in the trial bank.")
    return dict(bank[label])


def _configured_keys(settings: Any) -> tuple[str, str, list[str]]:
    same_key = str(getattr(settings, "same_key", SAME_KEY)).lower()
    different_key = str(getattr(settings, "different_key", DIFFERENT_KEY)).lower()
    response_keys = [str(key).lower() for key in list(getattr(settings, "response_keys", [same_key, different_key]))]
    if same_key not in response_keys:
        response_keys.append(same_key)
    if different_key not in response_keys:
        response_keys.append(different_key)
    return same_key, different_key, response_keys


def run_trial(
    win,
    kb,
    settings,
    condition,
    stim_bank,
    trigger_runtime,
    block_id=None,
    block_idx=None,
):
    """Run one Mental Rotation trial."""
    trial_id = int(next_trial_id())
    spec = _trial_spec(condition, settings)
    condition_label = str(spec["condition_label"])
    block_id_val = str(block_id if block_id is not None else spec.get("block_id", "block_1"))
    block_idx_val = int(block_idx if block_idx is not None else spec.get("block_idx", 1))

    blank_duration = _duration(settings, "blank_duration", 0.25)
    response_deadline = _duration(settings, "response_deadline", 7.5)
    feedback_duration = _duration(settings, "practice_feedback_duration", 0.8)

    same_key, different_key, response_keys = _configured_keys(settings)
    trial_type = str(spec["trial_type"]).lower()
    correct_key = same_key if trial_type == "same" else different_key
    correct_label = "Same" if trial_type == "same" else "Different"
    stimulus_path = Path(str(spec["stimulus_path"]))
    if not stimulus_path.exists():
        raise FileNotFoundError(f"Mental Rotation stimulus asset not found: {stimulus_path}")

    make_unit = partial(StimUnit, win=win, kb=kb, runtime=trigger_runtime)

    trial_data: dict[str, Any] = {
        "trial_id": trial_id,
        "block_id": block_id_val,
        "block_idx": block_idx_val,
        "block_kind": str(spec["block_kind"]),
        "condition": condition_label,
        "condition_label": condition_label,
        "condition_id": f"{condition_label}_{trial_id}",
        "practice": bool(spec["practice"]),
        "baseline_id": int(spec["baseline_id"]),
        "angle_deg": int(spec["angle_deg"]),
        "angle_index": int(spec["angle_index"]),
        "baseline_index": int(spec["baseline_index"]),
        "trial_type": trial_type,
        "correct_key": correct_key,
        "correct_label": correct_label,
        "stimulus_filename": str(spec["stimulus_filename"]),
        "stimulus_summary": str(spec["stimulus_summary"]),
    }

    blank_unit = make_unit(unit_label="blank_screen").add_stim(stim_bank.get("blank_screen"))
    set_trial_context(
        blank_unit,
        trial_id=trial_id,
        phase="blank_screen",
        deadline_s=blank_duration,
        valid_keys=[],
        block_id=block_id_val,
        condition_id=trial_data["condition_id"],
        task_factors={
            "stage": "blank_screen",
            "condition": condition_label,
            "block_kind": trial_data["block_kind"],
            "trial_type": trial_type,
            "angle_deg": trial_data["angle_deg"],
        },
        stim_id="blank_screen",
    )
    blank_unit.show(
        duration=blank_duration,
        onset_trigger=settings.triggers.get("blank_onset"),
    ).to_dict(trial_data)

    stimulus = stim_bank.rebuild("stimulus_image", image=str(stimulus_path))
    response_unit = make_unit(unit_label="response_window").add_stim(stimulus)
    set_trial_context(
        response_unit,
        trial_id=trial_id,
        phase="response_window",
        deadline_s=response_deadline,
        valid_keys=response_keys,
        block_id=block_id_val,
        condition_id=trial_data["condition_id"],
        task_factors={
            "stage": "response_window",
            "condition": condition_label,
            "block_kind": trial_data["block_kind"],
            "baseline_id": trial_data["baseline_id"],
            "angle_deg": trial_data["angle_deg"],
            "trial_type": trial_type,
            "correct_key": correct_key,
        },
        stim_id=trial_data["stimulus_filename"],
    )
    response_unit.capture_response(
        keys=response_keys,
        correct_keys=[correct_key],
        duration=response_deadline,
        onset_trigger=settings.triggers.get("stimulus_onset"),
        response_trigger={
            same_key: settings.triggers.get("response_b"),
            different_key: settings.triggers.get("response_n"),
        },
        timeout_trigger=settings.triggers.get("response_timeout"),
    ).to_dict(trial_data)

    response_key_raw = response_unit.get_state("response", None)
    response_key = str(response_key_raw).lower() if response_key_raw is not None else ""
    response_rt_raw = response_unit.get_state("rt", None)
    response_rt = float(response_rt_raw) if isinstance(response_rt_raw, (int, float)) else None
    response_correct = bool(response_key and response_key == correct_key)
    timed_out = response_key == ""

    trial_data.update(
        {
            "responded": bool(response_key),
            "response_key": response_key,
            "selected_label": "Same" if response_key == same_key else "Different" if response_key == different_key else "",
            "response_rt": response_rt,
            "response_correct": response_correct,
            "timed_out": timed_out,
        }
    )

    if trial_data["practice"]:
        if timed_out:
            feedback_name = "practice_feedback_timeout"
        elif response_correct:
            feedback_name = "practice_feedback_correct"
        else:
            feedback_name = "practice_feedback_incorrect"

        feedback_unit = make_unit(unit_label="practice_feedback").add_stim(stim_bank.get(feedback_name))
        set_trial_context(
            feedback_unit,
            trial_id=trial_id,
            phase="practice_feedback",
            deadline_s=feedback_duration,
            valid_keys=[],
            block_id=block_id_val,
            condition_id=trial_data["condition_id"],
            task_factors={
                "stage": "practice_feedback",
                "condition": condition_label,
                "block_kind": trial_data["block_kind"],
                "trial_type": trial_type,
                "correct_key": correct_key,
                "response_key": response_key,
                "feedback_name": feedback_name,
            },
            stim_id=feedback_name,
        )
        feedback_unit.show(
            duration=feedback_duration,
            onset_trigger=settings.triggers.get("practice_feedback_onset"),
        ).to_dict(trial_data)

    return trial_data
