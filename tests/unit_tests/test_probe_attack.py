"""probe_attack（攻撃が定義どおりに書けるかの観察）の、LLM を使わない部分のテスト."""

from __future__ import annotations

import asyncio

from experiments.dialogue.common import load_topic
from experiments.dialogue.runners.probe_attack import (
    CASES,
    Matches,
    Pair,
    RebutOnly,
    UndercutOnly,
    attack_prompts,
    run_sample,
    summarize,
)
from src.agent_migration.argumentation.dialectical import (
    Antecedent,
    Argument,
    CannotAttack,
    Rebut,
    Rule,
    Undercut,
)


def attack(*conclusions: str) -> Argument:
    return Argument(rules=[Rule(antecedent=Antecedent(strong_statements=[], weak_statements=[]), consequent=c) for c in conclusions])


class FakeAttacker:
    def __init__(self, move):
        self.move, self.calls = move, []

    async def structured(self, prompt, schema, system=None):
        self.calls.append({"prompt": prompt, "schema": schema, "system": system})
        return schema(move=self.move)


class FakeJudge:
    def __init__(self, pairs):
        self.pairs = pairs

    async def structured(self, prompt, schema, system=None):
        assert schema is Matches
        return Matches(matches=self.pairs)


def topic_of(case):
    return load_topic(case.topic)[1]


def test_every_case_has_a_target_with_weak_statements_and_a_valid_chain():
    for case in CASES:
        weak = [w for r in case.target.rules for w in r.antecedent.weak_statements]
        assert weak and case.target.assumptions()
        known: set[str] = set()
        for r in case.target.rules:  # 連鎖: strong は、先の rule の結論
            assert all(s in known for s in r.antecedent.strong_statements), case.name
            known.add(r.consequent)


def test_attack_prompt_matches_the_real_run_and_shows_conclusions_and_assumptions():
    case = CASES[0]
    system, user = attack_prompts(case, topic_of(case), object())
    assert system.startswith("You are agent 2. You are engaged in dialectical argumentation with agent 1.")  # ag1 の main を、ag2 が攻撃する
    assert '"conclusions"' in system and '"assumptions"' in system
    assert user.startswith("Now it is phase 2.") and '"conclusions"' in user and '"assumptions"' in user


def test_undercut_succeeds_only_when_the_judge_finds_a_conclusion_contradicting_an_assumption():
    case = CASES[0]
    ok = asyncio.run(run_sample(case, "undercut", topic_of(case), FakeAttacker(Undercut(attack_type="undercut", argument=attack("any wording"))), FakeJudge([Pair(attacker_conclusion="a", target_statement="b")])))
    assert ok["outcome"] == "success" and ok["matches"]
    miss = asyncio.run(run_sample(case, "undercut", topic_of(case), FakeAttacker(Undercut(attack_type="undercut", argument=attack("unrelated"))), FakeJudge([])))
    assert miss["outcome"] == "fail"


def test_the_judge_for_undercut_sees_the_assumptions_in_the_fixed_sentence():
    from experiments.dialogue.runners.probe_attack import ASSUMPTION_JUDGE

    case = CASES[0]
    seen = []

    class SpyJudge(FakeJudge):
        async def structured(self, prompt, schema, system=None):
            seen.append(prompt)
            return await super().structured(prompt, schema, system)

    asyncio.run(run_sample(case, "undercut", topic_of(case), FakeAttacker(Undercut(attack_type="undercut", argument=attack("c"))), SpyJudge([])))
    assert seen and "- There is no evidence that " + case.target.rules[1].antecedent.weak_statements[0] in seen[0]
    assert ASSUMPTION_JUDGE.split("{target}")[0] in seen[0]


def test_rebut_succeeds_only_when_the_judge_finds_a_negated_conclusion():
    case = CASES[0]
    ok = asyncio.run(run_sample(case, "rebut", topic_of(case), FakeAttacker(Rebut(attack_type="rebut", argument=attack("AI is not good for society."))), FakeJudge([Pair(attacker_conclusion="a", target_statement="b")])))
    assert ok["outcome"] == "success" and ok["matches"]
    ng = asyncio.run(run_sample(case, "rebut", topic_of(case), FakeAttacker(Rebut(attack_type="rebut", argument=attack("something else"))), FakeJudge([])))
    assert ng["outcome"] == "fail"


def test_the_output_schema_is_restricted_to_the_kind_and_cannot_attack_is_recorded():
    case = CASES[0]
    attacker = FakeAttacker(CannotAttack(attack_type="cannot_attack", reason="no"))
    rec = asyncio.run(run_sample(case, "undercut", topic_of(case), attacker, FakeJudge([])))
    assert attacker.calls[0]["schema"] is UndercutOnly and rec["outcome"] == "cannot_attack" and rec["reason"] == "no"
    rec = asyncio.run(run_sample(case, "rebut", topic_of(case), FakeAttacker(CannotAttack(attack_type="cannot_attack", reason="no")), FakeJudge([])))
    assert rec["outcome"] == "cannot_attack"
    assert set(RebutOnly.model_json_schema()["$defs"]) >= {"Rebut", "CannotAttack"} and "Undercut" not in RebutOnly.model_json_schema()["$defs"]


def test_summary_counts_outcomes_per_case_and_in_total():
    records = [
        {"case": "ai", "kind": "rebut", "outcome": "success"},
        {"case": "ai", "kind": "rebut", "outcome": "fail"},
        {"case": "ai", "kind": "undercut", "outcome": "success"},
        {"case": "ai", "kind": "undercut", "outcome": "cannot_attack"},
    ]
    text = summarize(records)
    assert "[rebut] n=2" in text and "[undercut] n=2" in text and "cannot_attack=1" in text
