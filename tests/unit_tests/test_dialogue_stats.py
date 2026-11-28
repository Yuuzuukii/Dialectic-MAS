"""議論の統計量（experiments/eval/runners/dialogue_stats.py）の数え方."""

from experiments.eval.runners.dialogue_stats import (
    describe,
    run_row,
    run_stats,
    stats_table,
    tree_rows,
)


def _log(at_limit: bool = False) -> dict:
    # h0: main（反論 2 本。1 本目は 2 段）、h4: 統合の rule、h5: 統合から作った main
    history = [
        {"role": "ag1", "kind": "main"},
        {"role": "ag2", "kind": "attack"},
        {"role": "ag1", "kind": "attack"},
        {"role": "ag2", "kind": "attack"},
        {"role": "ag2", "kind": "integrate"},
        {"role": "ag2", "kind": "main"},
        {"role": "ag1", "kind": "integrate"},
    ]
    dialogue = [
        {"id": "h0", "agent": "AG1", "type": "main", "status": "overruled"},
        {"id": "h1", "agent": "AG2", "type": "defeat", "target_id": "h0"},
        {"id": "h2", "agent": "AG1", "type": "counter", "target_id": "h1"},
        {"id": "h3", "agent": "AG2", "type": "defeat", "target_id": "h0"},
        {"id": "h5", "agent": "AG2", "type": "main", "status": "defensible"},
    ]
    trace = ["上限到達・未統合 → ag1 が統合（評価しない）"] if at_limit else []
    return {"history": history, "dialogue_history": dialogue, "trace": trace}


def test_tree_depth_is_longest_chain_and_width_is_direct_attacks():
    first, second = tree_rows(_log())
    assert (first["depth"], first["width"], first["attacks"]) == (2, 2, 3)
    assert (second["depth"], second["width"], second["from_integration"]) == (0, 0, True)


def test_run_row_counts_mains_and_integrations_per_agent():
    row = run_row(_log())
    assert (row["ag1_main_normal"], row["ag2_main_integrated"]) == (1, 1)
    assert (row["ag2_integrate_made"], row["ag1_integrate_failed"]) == (1, 1)


def test_main_made_after_turn_limit_is_not_a_tree():
    log = _log(at_limit=True)
    log["history"] = log["history"][:6]
    assert [r["history_index"] for r in tree_rows(log)] == [0]
    assert run_row(log)["ag2_integrate_at_limit"] == 1


def test_describe_uses_unbiased_variance():
    assert describe([1, 3]) == ["2.00", "2.00", "1", "3"]
    assert describe([1]) == ["1.00", "-", "1", "1"]


def test_stats_table_has_a_row_per_run_a_column_mean_and_a_pooled_row():
    one = {"depth": [2, 0], "width": [2, 0], "main": [1, 1], "integrate": [1, 0]}
    two = {"depth": [1], "width": [1], "main": [1, 0], "integrate": [0, 0]}
    table = stats_table([(1, one), (2, two), (3, run_stats({"error": "x"}))])

    assert table["rows"][0]["cells"] == ["2", "1.00", "2.00", "0", "2", "1.00", "2.00", "0", "2", "1", "1", "1", "0"]
    assert table["rows"][2]["cells"] is None
    mean, pooled = table["summary"]
    assert mean["cells"][:3] == ["1.50", "1.00", "2.00"]  # 分散がない run は、平均に入れない
    assert pooled["cells"] == ["3", "1.00", "1.00", "0", "2", "1.00", "1.00", "0", "2", "2", "1", "1", "0"]
