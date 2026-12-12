from collections import Counter
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace

import pytest
import yaml
from PIL import Image

from src.utils import build_session_plan, build_trial_bank, summarize_trials

ROOT = Path(__file__).resolve().parents[1]


def settings(profile="config"):
    task = yaml.safe_load((ROOT / "config" / (profile + ".yaml")).read_text("utf8"))["task"]
    return SimpleNamespace(**task, trials_per_block=task["trial_per_block"])


@pytest.mark.parametrize("profile", ["config", "config_qa", "config_scripted_sim", "config_sampler_sim"])
def test_complete_factor_cells_and_files(profile):
    cfg = settings(profile)
    bank = build_trial_bank(ROOT, cfg)
    blocks = build_session_plan(cfg)
    assert len(blocks) == 1 + cfg.total_blocks
    seen = set()
    for block in blocks:
        idx = block["block_idx"]
        rows = [bank[k] for k in block["trials"]]
        assert len(rows) == (cfg.trials_per_block if idx else cfg.practice_trials)
        for row in rows:
            assert row["block_idx"] == idx
            assert row["practice"] == (idx == 0)
            assert row["correct_key"] == ("b" if row["trial_type"] == "same" else "n")
            filename = f'{row["baseline_id"]}_{row["angle_deg"]}' + ("_R" if row["trial_type"] == "different" else "") + ".jpg"
            assert filename == row["stimulus_filename"]
            with Image.open(ROOT / "assets" / "stimuli" / filename) as picture:
                picture.verify()
        bases = {r["baseline_id"] for r in rows}
        assert seen.isdisjoint(bases)
        seen.update(bases)
        if idx:
            expected = Counter((b, a, t) for b in bases for a in [0, 50, 100, 150] for t in ["same", "different"])
            assert Counter((r["baseline_id"], r["angle_deg"], r["trial_type"]) for r in rows) == expected


def test_order_matches_browser():
    cfg = settings()
    original = build_session_plan(cfg)
    labels = "|".join(key for b in original for key in b["trials"])
    assert sha256(labels.encode()).hexdigest() == "8e8e5467b6d7fdc23de8a0d65ede6a70ca5fd392469ea321e5285d050852f719"
    cfg.overall_seed += 1
    assert build_session_plan(cfg) != original


def test_duplicate_keys_rejected():
    cfg = settings()
    cfg.different_key = cfg.same_key
    with pytest.raises(ValueError):
        build_session_plan(cfg)


def test_scored_denominators_and_missing_rt():
    rows = [
        dict(practice=True, response_correct=True, response_rt=.2),
        dict(practice=False, timed_out=True),
        dict(practice=False, response_correct=False, response_rt=.1),
    ]
    assert summarize_trials(rows)["mean_correct_rt_ms"] is None
    rows.append(dict(practice=False, response_correct=True, response_rt=.7))
    summary = summarize_trials(rows)
    assert summary["n_trials"] == 3 and summary["timeout_count"] == 1
    assert summary["accuracy"] == 1 / 3
    assert summary["mean_correct_rt_ms"] == 700
