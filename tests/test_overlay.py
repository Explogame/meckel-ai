import json

from meckel.curation.overlay import commit_actions, index_actions, load_actions


def test_commit_and_index_last_wins(tmp_path):
    p = tmp_path / "actions.jsonl"
    commit_actions("train/a.jpg", [{"box": 0, "action": "drop"}], path=p)
    commit_actions("train/a.jpg", [{"box": 0, "action": "relabel:caries"}], path=p)
    idx = index_actions(load_actions(p))
    entry = idx["train/a.jpg"]
    assert entry["done"] is True
    assert entry["boxes"][0]["action"] == "relabel:caries"


def test_adjust_action_roundtrip(tmp_path):
    p = tmp_path / "actions.jsonl"
    commit_actions("train/b.jpg", [{"box": 2, "action": "adjust:0.4,0.6,0.1,0.2"}], path=p)
    rec = index_actions(load_actions(p))["train/b.jpg"]["boxes"][2]
    assert rec["action"].startswith("adjust:")
    assert [float(x) for x in rec["action"].split(":")[1].split(",")] == [0.4, 0.6, 0.1, 0.2]


def test_empty_overlay(tmp_path):
    p = tmp_path / "missing.jsonl"
    assert load_actions(p) == []
    assert index_actions([]) == {}
