"""統合を「受け入れる条件を選ばせ、コードが候補の rule を組み立てる」形にした版（architecture.md の「選択式の統合」。独自）。

統合のほかは、DialecticalProtocol と同じ。両者の warrant の結論が同じ向きの争点（カメラの例）だけを対象にする。
結論が反対になる争点（賛否を問う争点）には、まだ対応していない。
"""

from __future__ import annotations

import json
from typing import Any, Literal

from pydantic import BaseModel, Field

from src.agent_migration.argumentation.dialectical import (
    Argument,
    CannotArgue,
    DialecticalProtocol,
    IntegrationAntecedent,
    IntegrationRule,
    MainArgument,
    Rule,
    _dump,
    norm,
)

# ---- 統合（rule の候補を作る） ----
SELECT_INTEGRATE_USER = """\
Now it is phase 1.

You can make no argument not yet presented. Create a new strict rule C from the two warrants.

Your warrant:
{mine}

The other agent's warrant:
{other}

When you face a conflict, you try to search for a solution that takes into account your intentions as much as possible and does not take into account unintentional considerations. Further, if you and the other agent show willingness to compromise, you meet each other halfway.

Choose the conditions of the other agent's warrant that you can accept, and state what your own conditions mean according to your stance."""


class Accepted(BaseModel):
    number: int = Field(description="Give the number of a condition of the other agent's warrant that your warrant does not have and that you accept.")
    condition: str = Field(description="Write that condition as a single statement, without naming what it is about.")
    reason: str = Field(description="Explain how this condition serves what you want.")


class Selection(BaseModel):
    shared_conditions: list[str] = Field(
        description="List the conditions that both warrants have. Write each of them without naming what it is about."
    )
    conclusion: str = Field(description="Write the conclusion that both warrants give, referring to what it is about as 'it'.")
    accepted: list[Accepted]
    meaning: list[str] = Field(
        description="According to your stance, what else can be said about something that meets the conditions of your warrant? "
        "Write each answer as a single statement, without naming what it is about. "
        "Do not write what should be done about it."
    )


class IntegrationCandidates(BaseModel):
    """履歴に入れる形。選んだ条件と理由は、エージェントには見せず、trace に残す。"""

    rules: list[IntegrationRule]


def accepted_new(selection: Selection) -> list[Accepted]:
    """受け入れる条件のうち、共通の条件ではないもの。"""
    shared = {norm(c) for c in selection.shared_conditions}
    return [a for a in selection.accepted if norm(a.condition) not in shared]


def assemble(selection: Selection) -> list[IntegrationRule]:
    """候補の rule = 共通の条件 + 受け入れる条件 1 つ + 自分の条件の意味 1 つ ⇒ 結論（すべての組。weak は空）。"""
    out: list[IntegrationRule] = []
    seen: set[frozenset[str]] = set()
    for a in accepted_new(selection):
        for m in selection.meaning:
            conditions = list({norm(c): c for c in [*selection.shared_conditions, a.condition, m]}.values())
            key = frozenset(norm(c) for c in conditions)
            if key not in seen:
                seen.add(key)
                out.append(
                    IntegrationRule(
                        antecedent=IntegrationAntecedent(strong_statements=conditions, weak_statements=[]),
                        consequent=selection.conclusion,
                    )
                )
    return out


# ---- 候補の rule から main を作る ----
MAIN_ARGUMENT_FROM_CANDIDATES_USER = """\
Now it is phase 1.

You created these new strict rules by applying the proposed reasoning method:
{rules}

Based on one of them, make your new main argument whose warrant is a specific instance of that rule and whose conclusions give a specific answer to the issue.

Do not present a main argument that has substantially the same content as one you have already presented. If you cannot make a main argument without repeating one you have already presented, you cannot argue."""


# クラス名は、エージェントに見える。テストで確かめた形（本体の MainArgumentFromRule と同じ名前）にする。
class MainArgumentFromRule(BaseModel):
    argument_type: Literal["main_argument"]
    premises: list[Rule] = Field(description="Write the rules from your theory that derive the strong statements of the warrant.")
    warrant: Rule = Field(description="Write the specific instance of the new strict rule you chose, naming what it is about.")


class Phase1FromRule(BaseModel):
    move: MainArgumentFromRule | CannotArgue = Field(
        description="Use MainArgumentFromRule to make a main argument.\n\n"
        "Use CannotArgue if you cannot make a main argument."
    )


class SelectIntegrationProtocol(DialecticalProtocol):
    async def _ask_integrate(self, role: str, mine: Any, theirs: Any) -> Any:
        others = theirs.antecedent.strong_statements
        numbered = theirs.model_dump()
        numbered["antecedent"]["strong_statements"] = [f"{i}. {c}" for i, c in enumerate(others, 1)]
        user = SELECT_INTEGRATE_USER.replace("{mine}", _dump(mine)).replace("{other}", _dump(numbered))
        selection = await self.agents[role].structured(user, Selection, system=self._system(role))
        rules = assemble(selection)
        self._log(f"  共通の条件 {selection.shared_conditions} / 結論 {selection.conclusion}")
        for a in selection.accepted:
            original = others[a.number - 1] if 1 <= a.number <= len(others) else "番号が範囲外"
            dropped = "" if a in accepted_new(selection) else "（共通の条件なので除外）"
            self._log(f"  受け入れる [{a.number}] {original} → {a.condition}{dropped} / 理由: {a.reason}")
        self._log(f"  自分の条件の意味 {selection.meaning} / 候補の rule {len(rules)} 個")
        return IntegrationCandidates(rules=rules)

    async def _ask_main_from_rule(self, role: str, rule: Any) -> tuple[Any, Any]:
        if not rule.rules:  # 候補がないときは、呼ばない
            return CannotArgue(argument_type="cannot_argue", reason="候補の rule がない"), None
        rules = json.dumps([r.model_dump() for r in rule.rules], ensure_ascii=False, indent=2)
        user = MAIN_ARGUMENT_FROM_CANDIDATES_USER.replace("{rules}", rules)
        move = (await self.agents[role].structured(user, Phase1FromRule, system=self._system(role))).move
        if not isinstance(move, MainArgumentFromRule):
            return move, None
        argument = Argument(rules=[*move.premises, move.warrant])
        return MainArgument(argument_type="main_argument", argument=argument), argument
