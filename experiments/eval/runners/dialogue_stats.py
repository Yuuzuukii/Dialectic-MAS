"""議論の統計量（議論の木の深さと幅、main argument と統合の回数）を出す（LLM は呼ばない）.

数え方:
- 木: main argument 1 つにつき 1 本。根が main、子がそれへの攻撃。
- 深さ: 根から葉までの、攻撃（defeat → strictly defeat → …）の縦の連鎖のうち、最も長いものの攻撃の数。攻撃がない木は 0。
- 幅: その main への直接の反論の数。
- 数えるのは、履歴に入った攻撃だけ（成立せず弾かれた攻撃は、数えない）。
- ターン上限のあとの統合で作った main は、攻撃を受けないので、木に数えない（main の回数には数える）。
- 分散は、不偏分散。

対象は、schema / no_schema のログ（src/agent_migration の形。history を持つもの）。エラーで終わったログは、除く。

出力（turns<N>/eval_result/dialogue_stats/）:
- summary.md : 画面に出すものと同じ表
- trees.csv  : 木ごとの深さ・幅
- runs.csv   : 議論ごとの main argument と統合の回数

Usage:
    python -m experiments.eval.runners.dialogue_stats logs/experiment_<日時>
"""

# ruff: noqa: T201

from __future__ import annotations

import argparse
import csv
import json
import re
import statistics
from collections import Counter
from pathlib import Path
from typing import Any

METHODS = ("schema", "no_schema")
AGENTS = ("ag1", "ag2")
STATUSES = ("justified", "overruled", "defensible")
REJECTED_KINDS = {"attack_rejected", "rebut_undercut_by_target"}  # 弾かれた攻撃も履歴に入れていた、以前のログ
FILE_RE = re.compile(r"^(?:(\d+)_)?(schema|no_schema)_\d{8}_\d{6}_\d+\.json$")
AT_LIMIT_TRACE = "上限到達・未統合"
Group = tuple[list[dict[str, Any]], list[dict[str, Any]]]  # (木の行, 議論の行)


def _unevaluated_index(log: dict[str, Any]) -> int | None:
    """ターン上限のあとの統合で作った main の、履歴の番号（なければ None）."""
    if not any(AT_LIMIT_TRACE in str(t) for t in log.get("trace") or []):
        return None
    history = log["history"]
    last = max((i for i, m in enumerate(history) if m["kind"] == "integrate"), default=None)
    if last is None or last + 1 >= len(history) or history[last + 1]["kind"] != "main":
        return None
    return last + 1


def tree_rows(log: dict[str, Any]) -> list[dict[str, Any]]:
    """木（main argument 1 つにつき 1 本）ごとの、深さと幅."""
    rejected = {str(e.get("target_id")) for e in log.get("attempt_log") or [] if e.get("kind") in REJECTED_KINDS}
    records = [r for r in log.get("dialogue_history") or [] if r["id"] not in rejected]
    children: dict[str, list[str]] = {}
    for r in records:
        if r.get("target_id"):
            children.setdefault(r["target_id"], []).append(r["id"])

    def depth(node: str) -> int:
        return max((1 + depth(child) for child in children.get(node, [])), default=0)

    def size(node: str) -> int:
        return sum(1 + size(child) for child in children.get(node, []))

    skip = _unevaluated_index(log)
    history = log["history"]
    rows = []
    for r in records:
        if r.get("type") != "main":
            continue
        index = int(r["id"][1:])
        if index == skip:
            continue
        rows.append(
            {
                "history_index": index,
                "agent": r["agent"].lower(),
                "from_integration": index > 0 and history[index - 1]["kind"] == "integrate",
                "status": str(r.get("status") or ""),
                "depth": depth(r["id"]),
                "width": len(children.get(r["id"], [])),
                "attacks": size(r["id"]),
            }
        )
    return rows


def run_row(log: dict[str, Any]) -> dict[str, int]:
    """1 回の議論の、agent ごとの main argument と統合の回数."""
    history = log["history"]
    unevaluated = _unevaluated_index(log)
    row: Counter[str] = Counter()
    for i, m in enumerate(history):
        role = m["role"]
        if m["kind"] == "main":
            from_integration = i > 0 and history[i - 1]["kind"] == "integrate"
            row[f"{role}_main_{'integrated' if from_integration else 'normal'}"] += 1
        elif m["kind"] == "integrate":
            made = i + 1 < len(history) and history[i + 1]["kind"] == "main"
            row[f"{role}_integrate_{'made' if made else 'failed'}"] += 1
            if unevaluated == i + 1:
                row[f"{role}_integrate_at_limit"] += 1
    keys = [
        f"{a}_{k}"
        for a in AGENTS
        for k in ("main_normal", "main_integrated", "integrate_made", "integrate_failed", "integrate_at_limit")
    ]
    return {k: row[k] for k in keys}


def _numbers(values: list[int]) -> list[float | int | None]:
    """平均・分散・最小・最大（値がないところは None）."""
    if not values:
        return [None] * 4
    variance = float(statistics.variance(values)) if len(values) > 1 else None
    return [float(statistics.mean(values)), variance, min(values), max(values)]


def _cell(value: float | int | None) -> str:
    if value is None:
        return "-"
    return f"{value:.2f}" if isinstance(value, float) else str(value)


def describe(values: list[int]) -> list[str]:
    """平均・分散・最小・最大（表のセル）."""
    return [_cell(v) for v in _numbers(values)]


def run_stats(log: dict[str, Any]) -> dict[str, list[int]] | None:
    """1 回の議論の、木ごとの深さと幅、agent ごとの回数。対象外のログは None."""
    if log.get("error") or "history" not in log:
        return None
    trees, counts = tree_rows(log), run_row(log)
    return {
        "depth": [t["depth"] for t in trees],
        "width": [t["width"] for t in trees],
        "main": [counts[f"{a}_main_normal"] + counts[f"{a}_main_integrated"] for a in AGENTS],
        "integrate": [counts[f"{a}_integrate_made"] + counts[f"{a}_integrate_failed"] for a in AGENTS],
    }


def stats_table(items: list[tuple[int, dict[str, list[int]] | None]]) -> dict[str, list[dict[str, Any]]]:
    """Run ごとの行と、まとめの行（議論の木ビューアの表）.

    1 行のセルは、木の数、深さ（平均・分散・最小・最大）、幅（同）、main の回数（ag1・ag2）、統合の回数（ag1・ag2）。
    「平均」は run の行の値を列ごとに平均したもの。「全体」は全部の木をまとめた値（木と回数は合計）。
    """

    def values(s: dict[str, list[int]]) -> list[float | int | None]:
        return [len(s["depth"]), *_numbers(s["depth"]), *_numbers(s["width"]), *s["main"], *s["integrate"]]

    rows = [
        {"label": f"#{run}", "cells": None if s is None else [_cell(v) for v in values(s)]}
        for run, s in items
    ]
    valid = [s for _, s in items if s is not None]
    if not valid:
        return {"rows": rows, "summary": []}
    mean = []
    for column in zip(*(values(s) for s in valid)):
        known = [v for v in column if v is not None]
        mean.append(_cell(float(statistics.mean(known)) if known else None))
    depth = [v for s in valid for v in s["depth"]]
    width = [v for s in valid for v in s["width"]]
    totals = [sum(s[key][i] for s in valid) for key in ("main", "integrate") for i in range(len(AGENTS))]
    pooled = [_cell(v) for v in (len(depth), *_numbers(depth), *_numbers(width), *totals)]
    return {"rows": rows, "summary": [{"label": "平均", "cells": mean}, {"label": "全体", "cells": pooled}]}


def _table(header: list[str], rows: list[list[Any]]) -> str:
    lines = [header, ["---"] * len(header), *rows]
    return "\n".join("| " + " | ".join(str(c) for c in line) + " |" for line in lines)


def _per_dialogue(values: list[int]) -> str:
    return f"{statistics.mean(values):.2f}（{min(values)}〜{max(values)}）"


def summarize(title: str, trees: list[dict[str, Any]], runs: list[dict[str, Any]]) -> str:
    """1 条件（手法 × 統合のしかた）の表."""
    topics = sorted({r["topic"] for r in runs})
    groups = [("全体", trees, runs)]
    if len(topics) > 1:
        groups += [(t, [x for x in trees if x["topic"] == t], [x for x in runs if x["topic"] == t]) for t in topics]

    shape = _table(
        ["対象", "議論", "木", "深さ 平均", "深さ 分散", "深さ 最小", "深さ 最大", "幅 平均", "幅 分散", "幅 最小", "幅 最大"],
        [
            [name, len(rs), len(ts), *describe([t["depth"] for t in ts]), *describe([t["width"] for t in ts])]
            for name, ts, rs in groups
        ],
    )

    distributions = []
    for key, label in (("depth", "深さ"), ("width", "幅")):
        count = Counter(t[key] for t in trees)
        values = list(range(max(count, default=0) + 1))
        distributions.append(_table([label, *map(str, values)], [["木の数", *[count[v] for v in values]]]))

    by_status = []
    for status in STATUSES:
        ts = [t for t in trees if t["status"].startswith(status)]
        depth, width = describe([t["depth"] for t in ts]), describe([t["width"] for t in ts])
        by_status.append([status, len(ts), depth[0], depth[3], width[0], width[3]])
    status_table = _table(["地位", "木", "深さ 平均", "深さ 最大", "幅 平均", "幅 最大"], by_status)

    mains, integrations = [], []
    for agent in AGENTS:
        normal = [r[f"{agent}_main_normal"] for r in runs]
        integrated = [r[f"{agent}_main_integrated"] for r in runs]
        total = [a + b for a, b in zip(normal, integrated)]
        mains.append([agent, sum(total), sum(normal), sum(integrated), _per_dialogue(total)])
        made = [r[f"{agent}_integrate_made"] for r in runs]
        failed = [r[f"{agent}_integrate_failed"] for r in runs]
        attempts = [a + b for a, b in zip(made, failed)]
        at_limit = sum(r[f"{agent}_integrate_at_limit"] for r in runs)
        integrations.append([agent, sum(attempts), sum(made), sum(failed), at_limit, _per_dialogue(attempts)])
    main_table = _table(["agent", "main 合計", "通常", "統合から", "1 議論あたり 平均（最小〜最大）"], mains)
    integration_table = _table(
        ["agent", "統合 合計", "main を作れた", "作れなかった", "うち上限後", "1 議論あたり 平均（最小〜最大）"], integrations
    )

    return "\n\n".join(
        [
            f"## {title}",
            "### 木の深さと幅",
            shape,
            "### 分布（全体）",
            *distributions,
            "### 地位ごと（全体）",
            status_table,
            "### main argument の回数（全体）",
            main_table,
            "### 統合の回数（全体）",
            integration_table,
        ]
    )


def collect(turns_dir: Path) -> tuple[dict[tuple[str, str], Group], list[str]]:
    """turns<N> 配下のログを、(手法, 統合のしかた) ごとの (木の行, 議論の行) に集める。戻り値の 2 つ目は、除いたログ."""
    groups: dict[tuple[str, str], Group] = {}
    skipped: list[str] = []
    for path in sorted((turns_dir / "raw_dialogue").glob("*/*/*.json")):
        match = FILE_RE.match(path.name)
        if not match:
            continue
        log = json.loads(path.read_text(encoding="utf-8"))
        if log.get("error") or "history" not in log:
            reason = "エラーで終了" if log.get("error") else "history がない"
            skipped.append(f"{path.relative_to(turns_dir)}（{reason}）")
            continue
        ident = {"topic": path.parent.name, "run": int(match.group(1) or 1), "log": path.name}
        trees, runs = groups.setdefault((match.group(2), str(log.get("integration") or "")), ([], []))
        trees.extend({**ident, **row} for row in tree_rows(log))
        runs.append({**ident, **run_row(log)})
    return groups, skipped


def _write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    if not rows:
        return
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def write_stats(experiment_dir: Path) -> list[tuple[Path, str]]:
    """実験フォルダの統計量を turns<N> ごとに保存する。戻り値は (保存先, 表) の一覧（turns<N> がなければ空）."""
    turns_dirs = sorted(
        (d for d in experiment_dir.glob("turns*") if (d / "raw_dialogue").is_dir()),
        key=lambda d: int(re.sub(r"\D", "", d.name) or 0),
    )
    results = []
    for turns_dir in turns_dirs:
        groups, skipped = collect(turns_dir)
        sections = [f"# 議論の統計量: {experiment_dir.name} / {turns_dir.name}"]
        all_trees: list[dict[str, Any]] = []
        all_runs: list[dict[str, Any]] = []
        for (method, integration), (trees, runs) in sorted(groups.items()):
            title = method + (f"（統合: {integration}）" if integration else "")
            sections.append(summarize(title, trees, runs))
            ident = {"method": method, "integration": integration}
            all_trees.extend({**ident, **row} for row in trees)
            all_runs.extend({**ident, **row} for row in runs)
        if skipped:
            sections.append("除いたログ:\n" + "\n".join(f"- {s}" for s in skipped))
        report = "\n\n".join(sections)
        out = turns_dir / "eval_result" / "dialogue_stats"
        out.mkdir(parents=True, exist_ok=True)
        (out / "summary.md").write_text(report + "\n", encoding="utf-8")
        _write_csv(out / "trees.csv", all_trees)
        _write_csv(out / "runs.csv", all_runs)
        results.append((out, report))
    return results


def main(argv: list[str] | None = None) -> None:
    """CLI エントリポイント."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("experiment_dir", type=Path, help="logs/experiment_<日時>")
    args = parser.parse_args(argv)

    results = write_stats(args.experiment_dir)
    if not results:
        raise SystemExit(f"turns<N>/raw_dialogue がない: {args.experiment_dir}")
    for out, report in results:
        print(report)
        print(f"\n保存先: {out}\n")


if __name__ == "__main__":
    main()
