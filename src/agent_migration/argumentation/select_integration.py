"""統合を「両側の条件の意味を書かせて選ばせ、コードが候補の rule を組み立てる」形にした版（architecture.md の「選択式の統合」。独自）。

統合のほかは、DialecticalProtocol と同じ。両者の warrant の結論が同じ向きの争点（カメラ、カレーの例）だけを対象にする。
結論が反対になる争点（賛否を問う争点）には、まだ対応していない。
"""

from __future__ import annotations

import json
import re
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

First, state what the conditions of your warrant and the conditions of the other agent's warrant mean according to your stance. Then, looking at both warrants as a whole, choose what the new rule should require from each side so that you and the other agent meet each other halfway. For each side, you can require a condition as it is, or what it means."""


_FORM = "Write each as a single statement, without naming what it is about."
_MEANING = (
    "According to your stance, what else can be said about something that meets the conditions of {whose}? "
    "Write each answer as a single statement, without naming what it is about. "
    "Do not write what should be done about it."
)


# 欄の順番は、エージェントが書く順番。意味を書いてから、選ぶ。
class Selection(BaseModel):
    shared_conditions: list[str] = Field(
        description="List the conditions that both warrants have. Write each of them without naming what it is about."
    )
    conclusion: str = Field(description="Write the conclusion that both warrants give, referring to what it is about as 'it'.")
    my_meaning: list[str] = Field(description=_MEANING.format(whose="your warrant"))
    other_meaning: list[str] = Field(description=_MEANING.format(whose="the other agent's warrant"))
    from_mine: list[str] = Field(
        description=f"Choose what the new rule should require from your side: a condition of your warrant, or what it means. {_FORM}"
    )
    from_other: list[str] = Field(
        description=f"Choose what the new rule should require from the other agent's side: a condition of their warrant, or what it means. {_FORM}"
    )


class IntegrationCandidates(BaseModel):
    """履歴に入れる形。意味と選んだ文は、エージェントには見せず、trace に残す。"""

    rules: list[IntegrationRule]


def plain(statement: str) -> str:
    """比べるための形: 空白、大文字、文末の . と、主語の代わりの it / something を除く。"""
    return re.sub(r"^(it|something)\s+", "", norm(statement))


def _is_from(chosen: str, conditions: list[str], meanings: list[str]) -> bool:
    """選んだ文が、元の条件か、書いた意味にあるか。

    条件は「b is Chinese noodles」のように対象の名前を含むので、名前（2 語まで）を除いた残りとも比べる。
    """
    target = plain(chosen)
    if target in {plain(m) for m in meanings}:
        return True
    for condition in map(plain, conditions):
        if condition == target:
            return True
        if condition.endswith(" " + target) and len(condition[: -len(target)].split()) <= 2:
            return True
    return False


def grounded(chosen: list[str], conditions: list[str], meanings: list[str]) -> list[str]:
    """選んだ文のうち、元の条件か、書いた意味にあるもの。"""
    return [c for c in chosen if _is_from(c, conditions, meanings)]


def in_both(shared: list[str], mine: list[str], other: list[str]) -> list[str]:
    """共通の条件として書かれた文のうち、両者の warrant の条件の両方にあるもの。"""
    return [c for c in shared if _is_from(c, mine, []) and _is_from(c, other, [])]


def assemble(selection: Selection, mine: list[str], other: list[str]) -> list[IntegrationRule]:
    """候補の rule = 共通の条件 + 自分の側の 1 つ + 相手の側の 1 つ ⇒ 結論（すべての組。weak は空）。

    mine / other は、両者の warrant の strong。共通の条件は、両方の warrant にあるものだけを使う。
    各側の 1 つは、元の条件にも意味にもない文は、使わない。
    """
    shared = in_both(selection.shared_conditions, mine, other)
    from_mine = grounded(selection.from_mine, mine, selection.my_meaning)
    from_other = grounded(selection.from_other, other, selection.other_meaning)
    out: list[IntegrationRule] = []
    seen: set[frozenset[str]] = set()
    for m in from_mine:
        for o in from_other:
            conditions = list({plain(c): c for c in [*shared, m, o]}.values())
            key = frozenset(plain(c) for c in conditions)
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
        user = SELECT_INTEGRATE_USER.replace("{mine}", _dump(mine)).replace("{other}", _dump(theirs))
        selection = await self.agents[role].structured(user, Selection, system=self._system(role))
        my_conditions, other_conditions = mine.antecedent.strong_statements, theirs.antecedent.strong_statements
        rules = assemble(selection, my_conditions, other_conditions)
        shared = in_both(selection.shared_conditions, my_conditions, other_conditions)
        not_shared = [c for c in selection.shared_conditions if c not in shared]
        self._log(f"  共通の条件 {shared} / 両方の warrant にないので除外 {not_shared} / 結論 {selection.conclusion}")
        for label, chosen, conditions, meanings in (
            ("自分の側", selection.from_mine, my_conditions, selection.my_meaning),
            ("相手の側", selection.from_other, other_conditions, selection.other_meaning),
        ):
            used = grounded(chosen, conditions, meanings)
            dropped = [c for c in chosen if c not in used]
            self._log(f"  {label}の意味 {meanings} / 選んだ {used} / 条件にも意味にもないので除外 {dropped}")
        self._log(f"  候補の rule {len(rules)} 個")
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
