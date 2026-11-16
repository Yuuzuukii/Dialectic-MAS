"""対話のログ（schema）の、各攻撃が成功条件を満たすかを確認する.

攻撃側の conclusions の中に、宣言した種類に応じて、次が入っているかを見る（probe_attack と同じ）。
  - rebut:    対象の argument の結論のどれかの否定（否定かどうかは、判定用の LLM が見る）
  - undercut: 対象の assumption の否定（assumption は、「There is no evidence that X」の形で見せている。否定かどうかは、判定用の LLM が見る）

対象は、履歴に入った攻撃と、履歴に入らなかった攻撃（invalid_attempts）の、両方。

Usage:
    python -m experiments.dialogue.runners.check_attacks logs/experiment_<日時> [--out scratch.json]
"""

# ruff: noqa: T201

from __future__ import annotations

import argparse
import asyncio
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from experiments.dialogue.runners.probe_attack import ASSUMPTION_JUDGE, NEGATION_JUDGE, Matches, _lines  # noqa: E402
from src.agent_migration.argumentation.dialectical import Argument  # noqa: E402


def _item(role: str, content: dict[str, Any], target: dict[str, Any], where: str) -> dict[str, Any]:
    return {
        "role": role,
        "declared": content["attack_type"],
        "where": where,
        "attack": Argument.model_validate(content["argument"]),
        "target": Argument.model_validate(target["argument"]),
    }


def collect(log: dict[str, Any]) -> list[dict[str, Any]]:
    """1 つのログから、攻撃（履歴に入ったもの、入らなかったもの）と、その対象の argument を取り出す。"""
    history, dialogue = log["history"], {e["id"]: e for e in log["dialogue_history"]}
    items = []
    for i, h in enumerate(history):
        if h["kind"] == "attack":
            target_index = int(dialogue[f"h{i}"]["target_id"][1:])
            items.append(_item(h["role"], h["content"], history[target_index]["content"], "履歴"))
    for v in log["invalid_attempts"]:
        if "argument" in v["content"]:
            items.append(_item(v["role"], v["content"], history[v["target_index"]]["content"], "除外"))
    return items


async def check(item: dict[str, Any], judge: Any) -> dict[str, Any]:
    attack: Argument = item["attack"]
    if item["declared"] == "undercut":
        prompt = ASSUMPTION_JUDGE.replace("{target}", _lines(item["target"].assumptions())).replace("{attacker}", _lines(attack.conclusions()))
    else:
        prompt = NEGATION_JUDGE.replace("{target}", _lines(item["target"].conclusions())).replace("{attacker}", _lines(attack.conclusions()))
    pairs = (await judge.structured(prompt, Matches)).matches
    return {"success": bool(pairs), "matches": [p.model_dump() for p in pairs]}


def summarize(records: list[dict[str, Any]]) -> str:
    lines = []
    for kind in ("rebut", "undercut"):
        rows = [r for r in records if r["declared"] == kind]
        lines.append(f"[{kind}] n={len(rows)}  success={sum(r['success'] for r in rows)}  fail={sum(not r['success'] for r in rows)}")
    return "\n".join(lines)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("experiment_dir", type=Path, help="logs/experiment_<日時>")
    parser.add_argument("--judge-model", default=None, help="判定用のモデル（既定: config.py の JUDGE_MODEL）。")
    parser.add_argument("--concurrency", type=int, default=6)
    parser.add_argument("--out", type=Path, default=None, help="指定したときだけ、結果を JSON に保存する。")
    return parser.parse_args(argv)


async def main_async(args: argparse.Namespace) -> None:
    files = sorted(args.experiment_dir.glob("turns*/raw_dialogue/*/*/schema_*.json"))
    if not files:
        raise SystemExit(f"schema のログが見つからない: {args.experiment_dir}")

    from experiments.dialogue.runners.run_dialectical import build_agents

    agents = build_agents(None, args.judge_model)
    gate = asyncio.Semaphore(args.concurrency)

    async def one(topic: str, item: dict[str, Any]) -> dict[str, Any]:
        async with gate:
            result = await check(item, agents.helper)
        return {
            "topic": topic,
            "role": item["role"],
            "declared": item["declared"],
            "where": item["where"],
            "conclusions": item["attack"].conclusions(),
            **result,
        }

    jobs = [(f.parent.name, item) for f in files for item in collect(json.loads(f.read_text(encoding="utf-8")))]
    records = await asyncio.gather(*(one(t, i) for t, i in jobs))
    print("\n" + summarize(records))
    for r in records:
        print(f"\n--- {r['topic']} / {r['role']} / {r['declared']}（{r['where']}）→ {'success' if r['success'] else 'fail'}")
        for c in r["conclusions"]:
            print(f"    conclusion: {c}")
        for m in r["matches"]:
            print(f"    match: {m['attacker_conclusion']}  ≒  {m['target_statement']}")
    print(f"\n[usage] {agents.trackers['judge'].usage().get('total_cost_usd')}")
    if args.out:
        args.out.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"[saved] {args.out}")


if __name__ == "__main__":
    asyncio.run(main_async(parse_args()))
