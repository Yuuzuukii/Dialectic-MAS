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


def selection(accepted, meaning):
    return S.Selection(
        shared_conditions=["is a camera"],
        conclusion="we should buy it",
        accepted=[S.Accepted(number=n, condition=c, reason="why") for n, c in accepted],
        meaning=meaning,
    )


def test_assemble_makes_all_pairs_and_drops_shared_conditions():
    rules = S.assemble(selection([(1, "is a camera"), (3, "has long battery life"), (2, "has high image quality")], ["is user-friendly"]))
    assert [r.antecedent.strong_statements for r in rules] == [
        ["is a camera", "has long battery life", "is user-friendly"],
        ["is a camera", "has high image quality", "is user-friendly"],
    ]
    assert all(r.consequent == "we should buy it" and r.antecedent.weak_statements == [] for r in rules)
    assert S.assemble(selection([(1, "is a camera")], ["is user-friendly"])) == []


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
        selections=[selection([(1, "has long battery life")], ["is user-friendly"])],
        main=[main(camera("a")), CANNOT_ARGUE],
        attack=[CANNOT_ATTACK, rebut(camera("x"))],
        from_rule=[main(camera("c"))],
    )
    ag2 = SelectAgent(main=[main(camera("b"))], attack=[rebut(camera("y")), CANNOT_ATTACK])
    p, r = run(ag1, ag2)
    kinds = [m.kind for m in r.history]
    i = kinds.index("integrate")
    assert r.history[i].content.rules[0].antecedent.strong_statements == ["is a camera", "has long battery life", "is user-friendly"]
    assert r.history[i + 1].argument == camera("c") and r.statuses[i + 1] == "justified"
    select_call = next(c for c in ag1.calls if c["schema"] is S.Selection)
    assert '"1. b is a camera"' in select_call["prompt"] and "a is a camera" in select_call["prompt"]
    assert "Choose the conditions of the other agent's warrant that you can accept" in select_call["prompt"]
    from_call = next(c for c in ag1.calls if c["schema"] is S.Phase1FromRule)
    assert "has long battery life" in from_call["prompt"] and "Do not present a main argument that has substantially the same content" in from_call["prompt"]
    # 選んだ理由は trace に残し、エージェントに見せる履歴には入れない
    assert any("理由: why" in t for t in p.trace) and "why" not in from_call["system"]
    assert json.loads(p._history_json())[i]["content"]["rules"]


def test_no_candidate_means_no_main_and_no_extra_call():
    ag1 = SelectAgent(selections=[selection([(1, "is a camera")], ["is user-friendly"])], main=[main(camera("a"))])
    ag2 = SelectAgent(main=[main(camera("b"))])
    p = S.SelectIntegrationProtocol(ag1, ag2, issue="ISSUE", theory1="T1", theory2="T2", max_turns=10)
    p._record(AG1, main(camera("a")), "main", camera("a"))
    p._record(AG2, main(camera("b")), "main", camera("b"))
    assert asyncio.run(p._integrate(AG1, evaluate=True)) is False
    assert [c["schema"] for c in ag1.calls] == [S.Selection]
    assert any("候補の rule がない" in t for t in p.trace)
