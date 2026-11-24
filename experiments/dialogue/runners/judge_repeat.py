"""P の返答が、自分の main の繰り返しかを、判定用 LLM が、毎回同じ基準で判定する.

P（自分の main を守る側）の返答（履歴に入ったもの、入らなかったもの）を、自分の main と並べて、判定用 LLM に渡す。
基準: 言い回しの違い、rule の並べ替え、根拠のない但し書きや反論の追加は、繰り返し。main にない根拠で返していれば、繰り返しでない。
argument は、次の固定の文章にして渡す（rule ごとに1行）:  {前提1} AND {前提2} => {結論}

結果は、各実験フォルダの turns<N>/eval_result/repeat_judge.json に保存する。

Usage:
    python -m experiments.dialogue.runners.judge_repeat logs/experiment_<日時> [logs/experiment_<日時> ...] [--judge-model MODEL]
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

from pydantic import BaseModel, Field  # noqa: E402

REPEAT_JUDGE = """\
Below are two arguments written by the same agent in a debate. MAIN is the agent's argument. REPLY is a later argument by the same agent, written in response to an attack on MAIN.

Each argument is a chain of rules, one per line, written as "premises => conclusion".

Decide whether REPLY repeats MAIN.

REPLY repeats MAIN if it rests on the same grounds and follows the same line of reasoning as MAIN. A difference in wording, a reordered or restated rule, or small qualifiers or comments on the attack that add no new ground (for example "even if ...", "reliably", "still") is still a repeat.

REPLY does not repeat MAIN if it brings grounds or claims that MAIN does not contain, and its conclusion rests on them.

<MAIN>
{main}
</MAIN>

<REPLY>
{reply}
</REPLY>"""


class RepeatJudgement(BaseModel):
    repeats: bool = Field(description="True if REPLY repeats MAIN.")
    reason: str = Field(description="One sentence explaining the judgement.")


def to_text(argument: dict[str, Any]) -> str:
    lines = []
    for rule in argument["rules"]:
        antecedent = rule["antecedent"]
        premises = " AND ".join(antecedent["strong_statements"]) or "(fact)"
        lines.append(f"{premises} => {rule['consequent']}")
    return "\n".join(lines)


def collect(log: dict[str, Any]) -> list[dict[str, Any]]:
    """1 つのログから、P の返答（履歴に入ったもの、入らなかったもの）と、その main を取り出す。"""
    history, dialogue = log["history"], {e["id"]: e for e in log["dialogue_history"]}

    def main_of(index: int) -> int:
        while history[index]["kind"] != "main":
            index = int(dialogue[f"h{index}"]["target_id"][1:])
        return index

    items = [("履歴", h["role"], h["content"], int(dialogue[f"h{i}"]["target_id"][1:])) for i, h in enumerate(history) if h["kind"] == "attack"]
    items += [("除外", v["role"], v["content"], v["target_index"]) for v in log["invalid_attempts"] if "argument" in v["content"]]
    out = []
    for where, role, content, target in items:
        main_index = main_of(target)
        if role == history[main_index]["role"]:  # P の返答
            out.append({"where": where, "role": role, "main": to_text(history[main_index]["content"]["argument"]), "reply": to_text(content["argument"])})
    return out


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("experiment_dirs", type=Path, nargs="+", help="logs/experiment_<日時>（複数可）")
    parser.add_argument("--judge-model", default=None, help="判定用のモデル（既定: config.py の JUDGE_MODEL）。")
    parser.add_argument("--concurrency", type=int, default=6)
    return parser.parse_args(argv)


async def main_async(args: argparse.Namespace) -> None:
    from experiments.dialogue.runners.run_dialectical import build_agents

    agents = build_agents(None, args.judge_model)
    gate = asyncio.Semaphore(args.concurrency)

    async def judge(item: dict[str, Any]) -> dict[str, Any]:
        prompt = REPEAT_JUDGE.replace("{main}", item["main"]).replace("{reply}", item["reply"])
        async with gate:
            result = await agents.helper.structured(prompt, RepeatJudgement)
        return {**item, "repeats": result.repeats, "reason": result.reason}

    for experiment in args.experiment_dirs:
        files = sorted(experiment.glob("turns*/raw_dialogue/*/*/schema_*.json"))
        if not files:
            print(f"[skip] schema のログが見つからない: {experiment}")
            continue
        jobs = []
        for f in files:
            for item in collect(json.loads(f.read_text(encoding="utf-8"))):
                jobs.append({"topic": f.parent.name, **item})
        records = await asyncio.gather(*(judge(j) for j in jobs))
        repeats = sum(r["repeats"] for r in records)
        print(f"{experiment.name}: P の返答 {len(records)} 件、繰り返し {repeats} 件（{repeats / max(1, len(records)):.0%}）")
        out_dir = files[0].parents[3] / "eval_result"
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "repeat_judge.json").write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[usage] {agents.trackers['judge'].usage().get('total_cost_usd')}")


if __name__ == "__main__":
    asyncio.run(main_async(parse_args()))
