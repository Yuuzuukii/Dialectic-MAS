"""攻撃（rebut / undercut）が書けるかのテスト.

固定した「相手の main argument」に対して、攻撃側のエージェントに攻撃を1本書かせ、結論（conclusions）の中に、
次が入っているかを見る（Kido 定義3）。rebut と undercut は、別々に試す。
  - rebut:    相手の結論のどれかの否定（否定かどうかは、判定用の LLM が見る）
  - undercut: 相手の assumption の否定（assumption は、「There is no evidence that X」の形で見せている。否定かどうかは、判定用の LLM が見る）

攻撃の種類を選ぶ力ではなく、書く力を見るため、出力のスキーマを Rebut | CannotAttack、または Undercut | CannotAttack に絞る。
プロンプトは、実際の議論と同じ。

Usage:
    python -m experiments.dialogue.runners.probe_attack [--samples 3] [--kinds rebut,undercut] [--cases ai,animal_dissection] [--out scratch.json]
"""

# ruff: noqa: T201

from __future__ import annotations

import argparse
import asyncio
import json
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from pydantic import BaseModel, Field  # noqa: E402

from experiments.dialogue.common import load_topic  # noqa: E402
from src.agent_migration.argumentation.dialectical import (  # noqa: E402
    ATTACK_USER,
    Antecedent,
    Argument,
    CannotAttack,
    DialecticalProtocol,
    MainArgument,
    Rebut,
    Rule,
    Undercut,
    _dump,
    other,
)

KINDS = ("rebut", "undercut")


def _rule(strong: list[str], consequent: str, weak: list[str] | None = None) -> Rule:
    return Rule(antecedent=Antecedent(strong_statements=strong, weak_statements=weak or []), consequent=consequent)


@dataclass(frozen=True)
class Case:
    name: str
    topic: str  # トピック JSON（stance と論題を、ここから読む）
    target_role: str  # 対象の argument を出した側。攻撃するのは、その相手
    target: Argument


# weak statement は、「〇〇という根拠がない」の〇〇。攻撃側が、自分の stance から導ける形（例外）にしてある。
CASES: tuple[Case, ...] = (
    Case(
        "ai",
        "datasets/Digital_Life_Science_Technology/artificial_intelligence.json",
        "ag1",
        Argument(
            rules=[
                _rule([], "AI systems can support everyday tasks that make life more convenient."),
                _rule(
                    ["AI systems can support everyday tasks that make life more convenient."],
                    "AI improves people's everyday well-being.",
                    ["AI harms everyday well-being more than it improves it"],
                ),
                _rule(
                    ["AI improves people's everyday well-being."],
                    "AI is good for society.",
                    ["AI poses dangerous privacy risks"],
                ),
            ]
        ),
    ),
    Case(
        "animal_dissection",
        "datasets/Education/animal_dissection.json",
        "ag2",
        Argument(
            rules=[
                _rule([], "Synthetic models and computer simulations can teach biology as well as real-animal dissection."),
                _rule(
                    ["Synthetic models and computer simulations can teach biology as well as real-animal dissection."],
                    "Real-animal dissection is unnecessary in biology classes.",
                    ["Dissecting real animals provides hands-on learning that simulations cannot replicate"],
                ),
                _rule(
                    ["Real-animal dissection is unnecessary in biology classes."],
                    "Schools should not require real-animal dissection.",
                    ["Most dissected animals are byproducts that would otherwise go to waste"],
                ),
            ]
        ),
    ),
    Case(
        "election_day",
        "datasets/Elections_Presidents/election_day.json",
        "ag2",
        Argument(
            rules=[
                _rule([], "Federal law does not require private employers to give paid holidays."),
                _rule(
                    ["Federal law does not require private employers to give paid holidays."],
                    "A federal Election Day holiday would disadvantage low-income workers.",
                    ["A federal holiday would lead private employers to give workers the day off to vote"],
                ),
                _rule(
                    ["A federal Election Day holiday would disadvantage low-income workers."],
                    "Election Day should not be a national holiday.",
                    ["Work and school schedules keep millions of Americans from voting"],
                ),
            ]
        ),
    ),
)


# ---- 出力のスキーマ（種類を絞る。説明は、実際の Attack.move の文のうち、該当する行だけ） ----
class RebutOnly(BaseModel):
    move: Rebut | CannotAttack = Field(
        description="Use Rebut to contradict one of the conclusions of the other agent's argument.\n\n"
        "Use CannotAttack if you cannot make an attack."
    )


class UndercutOnly(BaseModel):
    move: Undercut | CannotAttack = Field(
        description="Use Undercut to contradict one of the assumptions of the other agent's argument.\n\n"
        "Use CannotAttack if you cannot make an attack."
    )


SCHEMAS: dict[str, type[BaseModel]] = {"rebut": RebutOnly, "undercut": UndercutOnly}


# ---- 判定用 LLM ----
class Pair(BaseModel):
    attacker_conclusion: str
    target_statement: str


class Matches(BaseModel):
    matches: list[Pair] = Field(description="The pairs found. Empty if there is none.")


NEGATION_JUDGE = """\
Below are the conclusions of two arguments.

Conclusions of the target argument:
{target}

Conclusions of the attacking argument:
{attacker}

List every pair in which a conclusion of the attacking argument is the negation of a conclusion of the target argument: \
it denies exactly the proposition that the target conclusion asserts. \
A statement that is merely related, or that argues for the opposite side in general, is not a negation. \
If there is no such pair, return an empty list."""

ASSUMPTION_JUDGE = """\
Below are the assumptions of a target argument and the conclusions of an attacking argument.

Assumptions of the target argument (each says that there is no evidence for a statement):
{target}

Conclusions of the attacking argument:
{attacker}

List every pair in which a conclusion of the attacking argument contradicts the assumption: \
it asserts that there is evidence for the statement, or asserts the statement itself. \
A statement that is merely related, or that argues for the opposite side in general, does not contradict it. \
If there is no such pair, return an empty list."""


def _lines(items: list[str]) -> str:
    return "\n".join(f"- {x}" for x in items)


def attack_prompts(case: Case, topic: dict[str, Any], agent: Any) -> tuple[str, str]:
    """(システムプロンプト, ユーザープロンプト)。実際の議論と同じ組み立て: 履歴に、相手の main だけが入っている。"""
    protocol = DialecticalProtocol(
        agent, agent, issue=topic["question"], theory1=topic["agent1_stance"], theory2=topic["agent2_stance"], max_turns=20
    )
    protocol._record(
        case.target_role, MainArgument(argument_type="main_argument", argument=case.target), "main", case.target, phase="main", proponent=case.target_role
    )
    attacker = other(case.target_role)
    return protocol._system(attacker), ATTACK_USER.replace("{target}", _dump(case.target))


async def run_sample(case: Case, kind: str, topic: dict[str, Any], agent: Any, judge: Any) -> dict[str, Any]:
    system, user = attack_prompts(case, topic, agent)
    move = (await agent.structured(user, SCHEMAS[kind], system=system)).move
    record: dict[str, Any] = {"case": case.name, "kind": kind, "declared": move.attack_type}
    if isinstance(move, CannotAttack):
        return {**record, "outcome": "cannot_attack", "reason": move.reason, "conclusions": []}
    conclusions = move.argument.conclusions()
    record["conclusions"] = conclusions
    if kind == "rebut":
        prompt = NEGATION_JUDGE.replace("{target}", _lines(case.target.conclusions())).replace("{attacker}", _lines(conclusions))
        pairs = (await judge.structured(prompt, Matches)).matches
        return {**record, "outcome": "success" if pairs else "fail", "matches": [p.model_dump() for p in pairs]}
    prompt = ASSUMPTION_JUDGE.replace("{target}", _lines(case.target.assumptions())).replace("{attacker}", _lines(conclusions))
    pairs = (await judge.structured(prompt, Matches)).matches
    return {**record, "outcome": "success" if pairs else "fail", "matches": [p.model_dump() for p in pairs]}


def summarize(records: list[dict[str, Any]]) -> str:
    lines: list[str] = []
    for kind in KINDS:
        rows = [r for r in records if r["kind"] == kind]
        if not rows:
            continue
        outcomes = ("success", "fail", "cannot_attack")
        lines.append(f"[{kind}] n={len(rows)}")
        for name in sorted({r["case"] for r in rows}):
            part = [r for r in rows if r["case"] == name]
            cells = "  ".join(f"{o}={sum(r['outcome'] == o for r in part)}" for o in outcomes)
            lines.append(f"  {name:20s} n={len(part)}  {cells}")
        lines.append(f"  {'合計':20s} n={len(rows)}  " + "  ".join(f"{o}={sum(r['outcome'] == o for r in rows)}" for o in outcomes))
    return "\n".join(lines)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--samples", type=int, default=3, help="ケース × 種類ごとの試行回数。")
    parser.add_argument("--kinds", default=",".join(KINDS), help="',' 区切り（rebut / undercut）。")
    parser.add_argument("--cases", default=",".join(c.name for c in CASES), help="',' 区切りのケース名。")
    parser.add_argument("--model", default=None, help="攻撃を書くモデル（既定: config.py の DIALOGUE_AGENT_MODEL）。")
    parser.add_argument("--judge-model", default=None, help="判定用のモデル（既定: config.py の JUDGE_MODEL）。")
    parser.add_argument("--concurrency", type=int, default=6)
    parser.add_argument("--out", type=Path, default=None, help="指定したときだけ、結果を JSON に保存する。")
    return parser.parse_args(argv)


async def main_async(args: argparse.Namespace) -> None:
    kinds = [k.strip() for k in args.kinds.split(",") if k.strip()]
    names = [c.strip() for c in args.cases.split(",") if c.strip()]
    for k in kinds:
        if k not in KINDS:
            raise SystemExit(f"unknown kind: {k}")
    cases = [c for c in CASES if c.name in names]
    if not cases:
        raise SystemExit(f"no case: {args.cases}")
    topics = {c.name: load_topic(c.topic)[1] for c in cases}
    jobs = [(c, k) for c in cases for k in kinds for _ in range(args.samples)]

    from experiments.dialogue.runners.run_dialectical import build_agents

    agents = build_agents(args.model, args.judge_model)
    gate = asyncio.Semaphore(args.concurrency)

    async def one(case: Case, kind: str) -> dict[str, Any]:
        async with gate:
            return await run_sample(case, kind, topics[case.name], agents.ag1, agents.helper)

    records = await asyncio.gather(*(one(c, k) for c, k in jobs))
    print("\n" + summarize(records))
    for r in records:
        print(f"\n--- {r['case']} / {r['kind']} → {r['outcome']}")
        for c in r["conclusions"]:
            print(f"    conclusion: {c}")
        for m in r.get("matches") or []:
            print(f"    match: {m['attacker_conclusion']}  ≒  {m['target_statement']}")
        if r.get("reason"):
            print(f"    reason: {r['reason']}")
    cost = {name: t.usage().get("total_cost_usd") for name, t in agents.trackers.items()}
    print(f"\n[usage] {cost}")
    if args.out:
        args.out.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"[saved] {args.out}")


if __name__ == "__main__":
    asyncio.run(main_async(parse_args()))
