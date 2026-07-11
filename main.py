from contextlib import nullcontext
from pathlib import Path

import pandas as pd
from psychopy import core

from psyflow import (
    StimBank,
    StimUnit,
    SubInfo,
    TaskRunOptions,
    TaskSettings,
    context_from_config,
    count_down,
    initialize_exp,
    initialize_triggers,
    load_config,
    parse_task_run_options,
    runtime_context,
)

from src import run_trial
from src.utils import build_session_plan, build_trial_bank, summarize_trials

MODES = ("human", "qa", "sim")
DEFAULT_CONFIG_BY_MODE = {
    "human": "config/config.yaml",
    "qa": "config/config_qa.yaml",
    "sim": "config/config_scripted_sim.yaml",
}


def _prepare_voice_assets(stim_bank: StimBank, settings: TaskSettings) -> StimBank:
    voice_name = str(getattr(settings, "voice_name", "en-US-AriaNeural"))
    if bool(getattr(settings, "voice_enabled", True)):
        stim_bank = stim_bank.convert_to_voice("instruction_text", voice=voice_name)

        trial_bank = dict(getattr(settings, "trial_bank", {}) or {})
        for condition_label, spec in trial_bank.items():
            sentence_text = str(dict(spec).get("sentence_text", "")).strip()
            if not sentence_text:
                continue
            stim_bank.add_voice(str(condition_label), sentence_text, voice=voice_name)

    return stim_bank


def run(options: TaskRunOptions):
    """Run task in human/qa/sim mode with one auditable runtime flow."""
    task_root = Path(__file__).resolve().parent
    cfg = load_config(str(options.config_path))
    if "stimulus_image" in cfg.get("stim_config", {}):
        cfg["stim_config"]["stimulus_image"]["image"] = str(task_root / "assets" / "stimuli" / "1_0.jpg")

    output_dir: Path | None = None
    runtime_scope = nullcontext()
    runtime_ctx = None
    if options.mode in ("qa", "sim"):
        runtime_ctx = context_from_config(task_dir=task_root, config=cfg, mode=options.mode)
        output_dir = runtime_ctx.output_dir
        runtime_scope = runtime_context(runtime_ctx)

    with runtime_scope:
        if options.mode == "qa":
            subject_data = {"subject_id": "qa"}
        elif options.mode == "sim":
            participant_id = "sim"
            if runtime_ctx is not None and runtime_ctx.session is not None:
                participant_id = str(runtime_ctx.session.participant_id or "sim")
            subject_data = {"subject_id": participant_id}
        else:
            subform = SubInfo(cfg["subform_config"])
            subject_data = subform.collect()

        settings = TaskSettings.from_dict(cfg["task_config"])
        settings.timing = dict(cfg.get("timing", {}) or {})
        if options.mode in ("qa", "sim") and output_dir is not None:
            settings.save_path = str(output_dir)
        settings.add_subinfo(subject_data)

        if options.mode == "qa" and output_dir is not None:
            output_dir.mkdir(parents=True, exist_ok=True)
            settings.res_file = str(output_dir / "qa_trace.csv")
            settings.log_file = str(output_dir / "qa_psychopy.log")
            settings.json_file = str(output_dir / "qa_settings.json")

        settings.triggers = cfg["trigger_config"]
        trigger_runtime = initialize_triggers(mock=True) if options.mode in ("qa", "sim") else initialize_triggers(cfg)

        win, kb = initialize_exp(settings)

        stim_bank = StimBank(win, cfg["stim_config"])
        stim_bank = _prepare_voice_assets(stim_bank, settings)
        stim_bank = stim_bank.preload_all()

        settings.save_to_json()

        trigger_runtime.send(settings.triggers.get("exp_onset"))

        instruction = StimUnit("instruction_text", win, kb, runtime=trigger_runtime).add_stim(
            stim_bank.get("instruction_text")
        )
        if options.mode not in ("qa", "sim") and stim_bank.has("instruction_text_voice"):
            instruction.add_stim(stim_bank.get("instruction_text_voice"))
        instruction.wait_and_continue()

        all_data = []
        trial_bank = build_trial_bank(task_root, settings)
        settings.trial_bank = trial_bank
        session_plan = build_session_plan(settings)
        scored_blocks = [block for block in session_plan if block["block_kind"] == "scored"]

        for block in session_plan:
            block_kind = str(block["block_kind"])
            block_id = str(block["block_id"])
            block_idx = int(block["block_idx"])

            if block_kind == "scored" and options.mode not in ("qa", "sim"):
                count_down(win, 3, color="black")

            if block_kind == "scored":
                trigger_runtime.send(settings.triggers.get("block_onset"))

            block_trials = []
            for label in list(block["trials"]):
                trial_spec = trial_bank[str(label)]
                trial_data = run_trial(
                    win=win,
                    kb=kb,
                    settings=settings,
                    condition=trial_spec,
                    stim_bank=stim_bank,
                    trigger_runtime=trigger_runtime,
                    block_id=block_id,
                    block_idx=block_idx,
                )
                block_trials.append(trial_data)
                all_data.append(trial_data)

            if block_kind == "practice":
                StimUnit("practice_break", win, kb, runtime=trigger_runtime).add_stim(
                    stim_bank.get("practice_break")
                ).wait_and_continue()
                continue

            trigger_runtime.send(settings.triggers.get("block_end"))
            block_summary = summarize_trials(block_trials)
            scored_index = scored_blocks.index(block) + 1
            trigger_runtime.send(settings.triggers.get("block_break_onset"))
            StimUnit("block", win, kb, runtime=trigger_runtime).add_stim(
                stim_bank.get_and_format(
                    "block_break",
                    block_num=scored_index,
                    total_blocks=len(scored_blocks),
                    accuracy=float(block_summary["accuracy"]),
                    mean_correct_rt_ms=float(block_summary["mean_correct_rt_ms"]),
                    timeout_count=int(block_summary["timeout_count"]),
                )
            ).wait_and_continue()

        total_summary = summarize_trials(all_data)

        StimUnit("goodbye", win, kb, runtime=trigger_runtime).add_stim(
            stim_bank.get_and_format(
                "good_bye",
                n_trials=int(total_summary["n_trials"]),
                accuracy=float(total_summary["accuracy"]),
                mean_correct_rt_ms=float(total_summary["mean_correct_rt_ms"]),
                timeout_count=int(total_summary["timeout_count"]),
            )
        ).wait_and_continue(terminate=True)

        trigger_runtime.send(settings.triggers.get("exp_end"))

        pd.DataFrame(all_data).to_csv(settings.res_file, index=False)

        trigger_runtime.close()
        core.quit()


def main() -> None:
    task_root = Path(__file__).resolve().parent
    options = parse_task_run_options(
        task_root=task_root,
        description="Run task in human/qa/sim mode.",
        default_config_by_mode=DEFAULT_CONFIG_BY_MODE,
        modes=MODES,
    )
    run(options)


if __name__ == "__main__":
    main()
