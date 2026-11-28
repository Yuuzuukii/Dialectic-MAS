"""選択式の統合（select_integration.py）を、LLM なしで確認するテスト。"""

from __future__ import annotations

from src.agent_migration.argumentation import select_integration as S
from tests.unit_tests.test_protocol_flow import (
    AG1,
    AG2,
    CANNOT_ARGUE,
    CANNOT_ATTACK,
    A,
    FakeAgent,
    R,
    asyncio,
    json,
    main,
    rebut,
)


def selection(from_mine, from_other, my_meaning=("is user-friendly",), other_meaning=()):
    return S.Selection(
        shared_conditions=["is a camera"],
        conclusion="we should buy it",
        my_meaning=list(my_meaning),
        other_meaning=list(other_meaning),
        from_mine=list(from_mine),
        from_other=list(from_other),
    )


MINE = ["a is a camera", "a is compact"]
OTHER = ["b is a camera", "b has long battery life", "b has high image quality"]


def strong(rules):
    return [r.antecedent.strong_statements for r in rules]


def test_assemble_pairs_one_statement_from_each_side():
    rules = S.assemble(selection(["is user-friendly"], ["has long battery life", "has high image quality"]), MINE, OTHER)
    assert strong(rules) == [
        ["is a camera", "is user-friendly", "has long battery life"],
        ["is a camera", "is user-friendly", "has high image quality"],
    ]
    assert all(r.consequent == "we should buy it" and r.antecedent.weak_statements == [] for r in rules)


def test_either_side_can_use_a_meaning_or_a_condition():
    sel = S.Selection(
        shared_conditions=[], conclusion="we should eat it", my_meaning=["It is curry."], other_meaning=["is noodles"],
        from_mine=["is curry"], from_other=["It is noodles.", "is Chinese noodles"],
    )
    rules = S.assemble(sel, ["a is curry rice"], ["b is Chinese noodles"])
    assert strong(rules) == [["is curry", "It is noodles."], ["is curry", "is Chinese noodles"]]


def test_shared_conditions_must_be_in_both_warrants():
    sel = S.Selection(
        shared_conditions=["is a dish", "is curry rice", "It is a menu."], conclusion="we should eat it",
        my_meaning=["is curry"], other_meaning=["is noodles"], from_mine=["is curry"], from_other=["is noodles"],
    )
    mine, other = ["a is a menu", "a is curry rice"], ["b is a menu", "b is Chinese noodles"]
    assert S.in_both(sel.shared_conditions, mine, other) == ["It is a menu."]
    assert strong(S.assemble(sel, mine, other)) == [["It is a menu.", "is curry", "is noodles"]]


def test_statements_that_are_neither_a_condition_nor_a_meaning_are_dropped():
    rules = S.assemble(selection(["is user-friendly", "is cheap"], ["has long battery life", "is spicy"]), MINE, OTHER)
    assert strong(rules) == [["is a camera", "is user-friendly", "has long battery life"]]
    # 相手の条件は自分の側としては使えない。長い文の末尾だけの一致は、条件とみなさない
    assert S.assemble(selection(["has long battery life"], ["has long battery life"]), MINE, OTHER) == []
    assert S.grounded(["is compact"], ["it is definitely not the case that a is compact"], []) == []
    assert S.assemble(selection([], ["has long battery life"]), MINE, OTHER) == []


class SelectAgent(FakeAgent):
    """統合（Selection）と、候補からの main（Phase1FromRule）に答える FakeAgent。"""

    def __init__(self, selections=(), **kw):
        super().__init__(**kw)
        self.selections = list(selections)

    async def structured(self, prompt, schema, system=None):
        if schema is S.Selection:
            self.calls.append({"prompt": prompt, "schema": schema, "system": system})
            return self.selections.pop(0)
        if schema is S.Phase1FromRule:
            self.calls.append({"prompt": prompt, "schema": schema, "system": system})
            m = self._next("from_rule", CANNOT_ARGUE)
            if hasattr(m, "argument"):
                *premises, warrant = m.argument.rules
                m = S.MainArgumentFromRule(argument_type="main_argument", premises=premises, warrant=warrant)
            return S.Phase1FromRule(move=m)
        return await super().structured(prompt, schema, system)


def camera(tag):
    return A(R([], f"{tag} is a camera"), R([f"{tag} is a camera"], f"we should buy {tag}"))


def run(ag1, ag2):
    p = S.SelectIntegrationProtocol(ag1, ag2, issue="ISSUE", theory1="T1", theory2="T2", max_turns=10)
    return p, asyncio.run(p.run())


def test_integration_builds_candidates_and_the_main_is_made_from_them():
    ag1 = SelectAgent(
        selections=[selection(["is user-friendly", "is cheap"], ["is a camera"])],
        main=[main(camera("a")), CANNOT_ARGUE],
        attack=[CANNOT_ATTACK, rebut(camera("x"))],
        from_rule=[main(camera("c"))],
    )
    ag2 = SelectAgent(main=[main(camera("b"))], attack=[rebut(camera("y")), CANNOT_ATTACK])
    p, r = run(ag1, ag2)
    kinds = [m.kind for m in r.history]
    i = kinds.index("integrate")
    assert r.history[i].content.rules[0].antecedent.strong_statements == ["is a camera", "is user-friendly"]
    assert r.history[i + 1].argument == camera("c") and r.statuses[i + 1] == "justified"
    select_call = next(c for c in ag1.calls if c["schema"] is S.Selection)
    assert "b is a camera" in select_call["prompt"] and "a is a camera" in select_call["prompt"]
    assert "choose what the new rule should require from each side" in select_call["prompt"]
    from_call = next(c for c in ag1.calls if c["schema"] is S.Phase1FromRule)
    assert "is user-friendly" in from_call["prompt"] and "Do not present a main argument that has substantially the same content" in from_call["prompt"]
    # 意味と除外した文は trace に残し、エージェントに見せる履歴には入れない
    assert any("除外 ['is cheap']" in t for t in p.trace) and "is cheap" not in from_call["system"]
    assert json.loads(p._history_json())[i]["content"]["rules"]


def test_no_candidate_means_no_main_and_no_extra_call():
    ag1 = SelectAgent(selections=[selection(["is user-friendly"], [])], main=[main(camera("a"))])
    ag2 = SelectAgent(main=[main(camera("b"))])
    p = S.SelectIntegrationProtocol(ag1, ag2, issue="ISSUE", theory1="T1", theory2="T2", max_turns=10)
    p._record(AG1, main(camera("a")), "main", camera("a"))
    p._record(AG2, main(camera("b")), "main", camera("b"))
    assert asyncio.run(p._integrate(AG1, evaluate=True)) is False
    assert [c["schema"] for c in ag1.calls] == [S.Selection]
    assert any("候補の rule がない" in t for t in p.trace)
