"""弁証的議論（architecture.md の DialecticalProtocol の実装）。

スキーマ（設計書の「スキーマ」）、プロンプト（設計書の「プロンプト構成」）、議論の進め方（設計書の「全体」の run()）。
エージェントは Agent（agents.py）。スキーマ版は agent.structured() を使う。
no schema 版は、この流れを継承して、LLM を呼ぶ部分と判定だけを差し替える（no_schema.py）。
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from typing import Any, Literal

from pydantic import BaseModel, Field

from src.agent_migration.agents import Agent

# ---------------------------------------------------------------------------
# スキーマ
# ---------------------------------------------------------------------------

class Antecedent(BaseModel):
    strong_statements: list[str] = Field(
        description="List the statements saying that something is the case or that it definitely is not the case.\n\n"
        "Each of them must be the consequent of an earlier rule in the argument."
    )
    weak_statements: list[str] = Field(
        description="List the statements that there is no evidence for.\n\n"
        "Write each of them as the statement itself, not as the sentence 'there is no evidence that ...'.\n\n"
        "Weak statements are used to express explicit exceptions. "
        "'If A then B' is different from 'If A then B, unless the contrary can be shown'.\n\n"
        "For example, a person who cannot be shown to be a minor has the capacity to perform legal acts. "
        "Here the weak statement is 'the person is a minor', not 'the person is not a minor'.\n\n"
        "The negation of each weak statement is an assumption of the argument. "
        "The acceptance of an argument depends on the acceptance of its assumptions."
    )


class Rule(BaseModel):
    antecedent: Antecedent = Field(description="Write the premises of the rule.")
    consequent: str = Field(
        description="Write the statement derived from the premises, as a plain sentence."
    )


# 統合の rule（C）のスキーマ（独自）。C は、論証の鎖の外で作るので、strong の文に「前の rule の結論でなければならない」という制約は要らない。
# それ以外の説明は、Rule と同じ。
class IntegrationAntecedent(BaseModel):
    strong_statements: list[str] = Field(
        description="List the statements saying that something is the case or that it definitely is not the case."
    )
    weak_statements: list[str] = Field(description=Antecedent.model_fields["weak_statements"].description)


class IntegrationRule(BaseModel):
    antecedent: IntegrationAntecedent = Field(description="Write the premises of the rule.")
    consequent: str = Field(description="Write the statement derived from the premises, as a plain sentence.")


# 統合の出口（独自）。1 本の rule が α と β の両方を導けないとき（結論が反対の 2 つなど）は、作らない。
class CannotIntegrate(BaseModel):
    integration_type: Literal["cannot_create"]
    reason: str = Field(description="Explain why you cannot create C.")


class Integration(BaseModel):
    move: IntegrationRule | CannotIntegrate = Field(
        description="Use IntegrationRule to create C.\n\n"
        "Use CannotIntegrate if you cannot create C."
    )


class Not(BaseModel):
    negated_statement: str = Field(
        description="Write the statement that is negated.\n\n"
        "One of your conclusions is this very statement."
    )


# assumption の見せ方（独自。weak の文 X に、接頭辞をつける）。
NO_EVIDENCE = "There is no evidence that "


class Argument(BaseModel):
    rules: list[Rule] = Field(
        description="Write the rules of your argument in the order in which they are chained together.\n\n"
        "A fact is written as a rule with no premises."
    )

    def conclusions(self) -> list[str]:
        return [r.consequent for r in self.rules]

    def assumptions(self) -> list[str]:
        # assumption は、Argument には持たせず、weak_statements から導く。見せる形は「There is no evidence that X」。
        return [NO_EVIDENCE + w for r in self.rules for w in r.antecedent.weak_statements]

    def warrant(self) -> Rule:
        return self.rules[-1]

    def view(self) -> dict[str, Any]:
        """プロンプトに見せる形: rules に、結論（Conc）と assumption（Ass）を添える。エージェントの出力のスキーマは、変えない。"""
        return {
            "rules": [r.model_dump() for r in self.rules],
            "conclusions": self.conclusions(),
            "assumptions": self.assumptions(),
        }


class Rebut(BaseModel):
    attack_type: Literal["rebut"]
    argument: Argument


class Undercut(BaseModel):
    attack_type: Literal["undercut"]
    argument: Argument


class CannotAttack(BaseModel):
    attack_type: Literal["cannot_attack"]
    reason: str = Field(description="Explain why you cannot make an attack.")


class Attack(BaseModel):
    move: Rebut | Undercut | CannotAttack = Field(
        description="Use Rebut to contradict one of the conclusions of the other agent's argument.\n\n"
        "Use Undercut to contradict one of the assumptions of the other agent's argument.\n\n"
        "Use CannotAttack if you cannot make an attack."
    )


class MainArgument(BaseModel):
    argument_type: Literal["main_argument"]
    argument: Argument


class CannotArgue(BaseModel):
    argument_type: Literal["cannot_argue"]
    reason: str = Field(description="Explain why you cannot make an argument.")


class Phase1(BaseModel):
    move: MainArgument | CannotArgue = Field(
        description="Use MainArgument to make a main argument.\n\n"
        "Use CannotArgue if you cannot make a main argument."
    )


# 統合の後の main の出力（独自）。warrant の欄を分け、コードが rules の最後に置く（履歴とログの形は、MainArgument のまま）。
class MainArgumentFromRule(BaseModel):
    argument_type: Literal["main_argument"]
    premises: list[Rule] = Field(description="Write the rules from your theory that derive the strong statements of the warrant.")
    warrant: Rule = Field(
        description="Write the specific instance of the new strict rule, naming what it is about.\n\n"
        "If a condition of the new strict rule offers alternatives, write only the one that your theory satisfies."
    )


class Phase1FromRule(BaseModel):
    move: MainArgumentFromRule | CannotArgue = Field(
        description="Use MainArgumentFromRule to make a main argument.\n\n"
        "Use CannotArgue if you cannot make a main argument."
    )


# ---------------------------------------------------------------------------
# プロンプト（設計書の「プロンプト構成」の文のまま）
# ---------------------------------------------------------------------------

ARGUMENT_FORMAT = """\
An argument is a finite sequence of specific instances of rules. Each rule consists of premises, called the antecedent, and the statement derived from them, called the consequent. A general rule is a scheme standing for all its specific instances.

The antecedent consists of statements saying that something is the case or that it definitely is not the case, called strong statements, and statements saying that there is no evidence that something is the case, called weak statements. A rule with a weak statement is defeasible: its consequent holds unless that something can be shown to be the case. A rule may have nothing in its antecedent. Such a rule expresses an unconditional statement.

Informally, the defeasible rules express information that is intended by the user of the system to be subject to debate, while the strict rules represent the information that is intended to be beyond debate.

The rules are chained together. Every strong statement in the antecedent of a rule is the consequent of an earlier rule. Weak statements are not required to be the consequent of any rule.

Every rule except the last is used by a later rule: its consequent is a strong statement in the antecedent of a later rule. In this way the argument is a sequence of the minimum number of rules for deducing the consequent of the last rule. We call the last rule the warrant of the argument.

No two rules in the argument have the same consequent."""

PURPOSE = (
    # Kido 2009 要旨（論文の行為「formalize」「show」を外して言い換え）
    "Dialectical thought is our way of thinking about conflict resolution. "
    "This way of thinking allows agents to resolve a conflict by argumentation.\n\n"
    # Dung 1993 p.618（原文のまま）
    "Roughly, the idea of argumentational reasoning is that a statement is believable if it can be argued successfully against attacking arguments. "
    "In other words, whether or not a rational agent believes in a statement depends on whether or not the argument supporting this statement can be successfully defended against the counterarguments."
)

PHASES = (
    "Argumentation consists of two phases.\n\n"
    "In phase 1, you and the other agent make your main arguments whose conclusions address the issue. "
    "In phase 2, you make arguments defeating the other agent's arguments.\n\n"
    "In each phase, you make arguments from your own theory.\n\n"
    # theory の rule の条件を作り替えない（独自）。P&S 例 2.4: 「そうでない（strong）」は、「そうだと示されていない（weak）」では満たされない。
    # theory にない rule を足すことは、禁じない（提案手法。P&S 定義2.2 の「all rules of A are in S ∪ D」からは離れる）。
    "Use each rule of your theory with the conditions your theory states: a condition that something is the case, or definitely is not the case, is not met merely because there is no evidence to the contrary.\n\n"
    # 文献（Kido §5）の主語は agents / they。「you create new strict rules」だと、統合の呼び出しの外で、その場で rule を作ってよいと読める（独自）。
    "In phase 1, if you can make no argument not yet presented, you say that you cannot argue. You are then asked to create a new strict rule by applying the proposed reasoning method, and to make a new main argument based on it.\n\n"
    # Kido 定義4（A1 is empty and A2 is incoherent の節は省く: empty / incoherent を説明していないため）。
    # 変数名は、agent 1 / agent 2 と紛れないよう、A1 / A2 を X / Y にした（独自。defeat と strictly defeat は、続けて並べる）。
    "An argument X defeats an argument Y in two cases: when X undercuts Y, or when X rebuts Y and Y does not undercut X.\n\n"
    "X strictly defeats Y when X defeats Y and Y does not defeat X.\n\n"
    # 上の2つの定義から導いた言い換え（独自）。rebut は対称（Kido）なので、rebut だけでは strictly defeat にならない。
    "In other words, X strictly defeats Y exactly when X undercuts Y and Y does not undercut X.\n\n"
    # P&S 1997 §2（定義 2.16 の説明。原文の先頭を 'Attacks' に直しただけ）
    "Attacks on assumptions do not only always succeed, but are also always stronger than an attack on a conclusion: "
    "if one argument undercuts the other, and the other does not undercut but only rebuts the first, "
    "the first defeats the second but the second does not defeat the first.\n\n"
    # Kido 定義5
    "An argument is justified if no argument defeats it, or if every argument that defeats it is also strictly defeated.\n\n"
    "An argument is overruled if it is defeated by the justified argument. "
    "An argument is defensible if it is neither justified nor overruled.\n\n"
    # P&S 1997 §4.1（原文のまま）
    "Since the proponent wants a conclusion to be justified, a proponent's argument has to be strictly defeating, "
    "while since the opponent only wants to prevent the conclusion from being justified, an opponent's move may be just defeating.\n\n")

MAIN_ARGUMENT_USER = """\
Now it is phase 1.

Make your main argument whose conclusions give a specific answer to the issue. If the issue asks what to choose, the conclusion of your main argument names what to choose. Saying what not to choose does not answer the issue.

{no_repeat}

Your main argument is subject to debate. If a rule holds only unless something can be shown, write that something as a weak statement of the rule."""

# {no_repeat} に入れる（独自）。自分の main がないときも、(none) として一覧を見せる。範囲は main（Kido §5: there is no main argument that is not presented before）。
# 履歴では、反論で出した argument との区別が読み落とされるので、自分の main の一覧をコードが渡す。
MAIN_NO_REPEAT = """\
You have presented these main arguments:
{arguments}

Do not present a main argument that has substantially the same content as one of them. If you cannot make a main argument without repeating one of them, you cannot argue. An argument you presented only to attack may be presented as a main argument."""


def _no_repeat(mains: list[Any]) -> str:
    """自分がこれまでに出した main の argument の一覧と、繰り返し禁止の文。"""
    presented = "\n".join(_dump(a) for a in mains) if mains else "(none)"
    return MAIN_NO_REPEAT.replace("{arguments}", presented)


def _main_user(mains: list[Any]) -> str:
    """main のユーザープロンプト。mains は、自分がこれまでに出した main の argument。"""
    return MAIN_ARGUMENT_USER.replace("{no_repeat}", _no_repeat(mains))


def _main_from_rule_user(rule: Any, mains: list[Any]) -> str:
    """統合の rule から main を作るユーザープロンプト。"""
    return MAIN_ARGUMENT_FROM_RULE_USER.replace("{no_repeat}", _no_repeat(mains)).replace("{rule}", _dump(rule))

INTEGRATE_USER = """\
Now it is phase 1.

You can make no argument not yet presented. Create a new strict rule C from the two warrants.

Your warrant:
{mine}

The other agent's warrant:
{other}

When you face a conflict, you try to search for a solution that takes into account your intentions as much as possible and does not take into account unintentional considerations. Further, if you and the other agent show willingness to compromise, you meet each other halfway.

Create C in two steps.

First, from each warrant, derive a statement it implies: a statement α implied by your warrant and a statement β implied by the other agent's warrant, such that, together with your stance, each of α and β implies your warrant or the other agent's warrant.

Second, create the rule C from which, together with your stance, both α and β follow.

C is a general rule: write it in terms of properties, without naming any particular individual, so that it applies to anything having those properties.

C has to lead to both α and β. If no single rule can lead to both, for example because α and β reach contradictory conclusions, you cannot create C."""

MAIN_ARGUMENT_FROM_RULE_USER = """\
Now it is phase 1.

You created this new strict rule by applying the proposed reasoning method:
{rule}

Based on it, make your new main argument whose warrant is a specific instance of this rule and whose conclusions give a specific answer to the issue.

A conclusion that does not answer the issue is not a main argument. If no conclusion based on this rule answers the issue, you cannot argue.

{no_repeat}"""

ATTACK_USER = """\
Now it is phase 2.

In phase 2, you make an argument defeating the other agent's argument. If the other agent's argument does not contradict your own theory, there is nothing to defeat.

The other agent's argument:
{target}

There are two ways of attack: by stating an argument with a contradictory conclusion, or by stating an argument with a conclusion providing an 'unless' clause of the other argument.

To rebut, contradict a conclusion: one of your conclusions is the negation of one of the conclusions of the other agent's argument.

To undercut, contradict an assumption. The assumptions of the other agent's argument are listed under "assumptions", each written as "There is no evidence that ...". One of your conclusions contradicts one of them.

If you can make neither of these attacks, you cannot attack.

Your argument is subject to debate. If a rule holds only unless something can be shown, write that something as a weak statement of the rule."""

# P&S 1997 §4.1（loop checker。原文のまま）。P の返答のときだけ、攻撃の指示の後ろに足す。
PROPONENT_NO_REPEAT = "No two moves of the proponent in the same branch of the dialogue may have the same content."
# P の返答のときだけ、攻撃の指示の後ろ、繰り返し禁止の文の前に足す（独自）。この返答で、自分が proponent であることと、strictly defeat が要ることを伝える。
PROPONENT_ROLE = (
    "You are the proponent of the argument that has been attacked. "
    "Your argument has to strictly defeat the attack."
)
# P の返答のときだけ、PROPONENT_ROLE の後ろに足す（独自）。この枝で P が出した argument を一覧で見せる。
# 履歴は発言の順の列で、どれが今の枝かはエージェントに分からないので、枝の範囲はコードが渡す。
PROPONENT_BRANCH = "In this branch of the dialogue, you have presented these arguments:\n{arguments}"
# PROPONENT_BRANCH の後ろ、PROPONENT_NO_REPEAT の前に足す（独自）。繰り返さないと strictly defeat できないなら、返答できない（P&S: P は同じ枝で繰り返せない）。
PROPONENT_NO_SAME_CONTENT = (
    "Do not present an argument that has substantially the same content as one of them. "
    "If you cannot strictly defeat the attack without repeating one of them, you cannot attack. "
    "An argument you presented outside this branch may be presented again."
)

FINAL_ANSWER_USER_JUSTIFIED = (
    "Now the argumentation is over. Write your final answer to the issue in plain text. "
    "Begin with the flow of the argumentation: which opinions were put forward, which objections were raised, and how each was answered. "
    "Then give your answer to the issue."
)

FINAL_ANSWER_USER_LIMIT = (
    "Now the argumentation is over, but no argument was justified. Write your final answer to the issue in plain text. "
    "Begin with the flow of the argumentation: which opinions were put forward, which objections were raised, and how each was answered. "
    "Then state what remains undecided, and what is known."
)


# ---------------------------------------------------------------------------
# 議論の進め方
# ---------------------------------------------------------------------------

AG1, AG2 = "ag1", "ag2"

JUSTIFIED, OVERRULED, DEFENSIBLE = "justified", "overruled", "defensible"


@dataclass
class Message:
    role: str  # "ag1" | "ag2"
    content: Any  # LLM の出力（スキーマ版: スキーマのまま / no schema 版: 文章）
    kind: str  # "main" | "attack" | "integrate" | "turn"（比較手法の発言）
    argument: Any = None  # main / attack のときの argument
    # 評価用のログ（既存の評価スクリプトが読む形）に直すための情報。議論の進み方には、使わない。
    phase: str | None = None  # "main" | "defeat"（O の攻撃）| "counter"（P の返答）
    proponent: str | None = None  # その主張のスレッドの、主張した側
    attack: str | None = None  # "rebut" | "undercut"（攻撃の宣言。no schema は、判定用 LLM の判定）
    target_index: int | None = None  # 攻撃の対象の、履歴の番号
    target_statement: str | None = None  # 攻撃の対象の文（攻撃は、対象を宣言しない: Kido 定義3。常に None）

    def to_dict(self, status: str | None = None) -> dict[str, Any]:
        content = self.content.model_dump() if isinstance(self.content, BaseModel) else self.content
        d = {"role": self.role, "content": content}
        if status is not None:
            d["status"] = status
        return d


@dataclass
class Result:
    final_answer: str
    history: list[Message]
    statuses: dict[int, str]  # 履歴の添字 → main argument の地位
    justified_index: int | None
    turns: int
    closed_by: str  # "justified" | "turn_limit" | "no_more_arguments" | "no_new_point"（比較手法）
    trace: list[str] = field(default_factory=list)
    invalid_attempts: list[dict[str, Any]] = field(default_factory=list)  # 無効だった攻撃（履歴には入れない。分析用）


def _reason(content: Any) -> str:
    """「できない」と答えたときの理由（スキーマ版の CannotArgue / CannotAttack の reason）。trace に残すための文字列。"""
    reason = getattr(content, "reason", None)
    return f": {reason}" if isinstance(reason, str) and reason else ""


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s.strip().lower()).rstrip(".")


def undercuts(x: Argument, y: Argument) -> bool:
    """x が y を undercut するか（Kido 定義3）。x の結論のどれかが、y の weak statement のどれかと一致する（スキーマ版）。"""
    weak = {norm(w) for r in y.rules for w in r.antecedent.weak_statements}
    return any(norm(c) in weak for c in x.conclusions())


def other(role: str) -> str:
    return AG2 if role == AG1 else AG1


def content_key(argument: Any) -> Any:
    """argument の中身を比べる形。rule の順番、大文字、空白、文末の . の違いは、同じとみなす（文章の argument は、全文）。"""
    if not isinstance(argument, Argument):
        return norm(str(argument))
    return frozenset(
        (
            frozenset(norm(s) for s in r.antecedent.strong_statements),
            frozenset(norm(w) for w in r.antecedent.weak_statements),
            norm(r.consequent),
        )
        for r in argument.rules
    )


def _dump(x: Any) -> str:
    """プロンプトに入れる形。文章（no schema 版）はそのまま、スキーマの出力は JSON。"""
    if isinstance(x, str):
        return x
    if isinstance(x, Argument):
        x = x.view()
    return json.dumps(x.model_dump() if isinstance(x, BaseModel) else x, ensure_ascii=False, indent=2)


def _attack_user(target: Any, branch: list[Any] | None = None) -> str:
    """攻撃のユーザープロンプト。branch は、P の返答のときだけ渡す（この枝で P が出した argument）。

    P の返答では、役割の文（独自）、この枝の argument の一覧と同じ内容の禁止（独自）、繰り返し禁止の文（P&S の原文）を、後ろに足す。
    """
    user = ATTACK_USER.replace("{target}", _dump(target))
    if branch is None:
        return user
    presented = "\n".join(_dump(a) for a in branch)
    parts = [PROPONENT_ROLE, PROPONENT_BRANCH.replace("{arguments}", presented), PROPONENT_NO_SAME_CONTENT, PROPONENT_NO_REPEAT]
    return user + "\n\n" + "\n\n".join(parts)


def _text(response: Any) -> str:
    return str(getattr(response, "content", response))


class DialecticalProtocol:
    include_format = True  # システムプロンプトに、argument の書き方指示を入れるか（no schema 版は False）

    def __init__(
        self,
        ag1: Agent,
        ag2: Agent,
        issue: str,
        theory1: str,
        theory2: str,
        max_turns: int,
    ):
        self.agents = {AG1: ag1, AG2: ag2}
        self.theory = {AG1: theory1, AG2: theory2}
        self.issue = issue
        self.max_turns = max_turns
        self.history: list[Message] = []
        self.statuses: dict[int, str] = {}
        self.turns = 0
        self.justified_index: int | None = None
        self.integrated = False
        self.trace: list[str] = []
        self.invalid_attempts: list[dict[str, Any]] = []

    # ---- プロンプト ----
    def _history_json(self, with_status: bool = False) -> str:
        items = [m.to_dict(self.statuses.get(i) if with_status else None) for i, m in enumerate(self.history)]
        for item, m in zip(items, self.history):
            if isinstance(getattr(m.content, "argument", None), Argument):
                item["content"]["argument"] = m.content.argument.view()  # 履歴には、結論と assumption も見せる（ログの形は変えない）
        return json.dumps(items, ensure_ascii=False, indent=2)

    def _system(self, role: str, final: bool = False) -> str:
        n, m = (1, 2) if role == AG1 else (2, 1)
        parts = [
            f"You are agent {n}. You are engaged in dialectical argumentation with agent {m}.",
            f"The issue of this argumentation is:\n{self.issue}",
            f"You have these theory on the issue:\n{self.theory[role]}",
        ]
        if not final:
            parts.append(PURPOSE)
        if self.include_format and not final:
            parts.append("You speak in the form of an argument, following this format.\n" + ARGUMENT_FORMAT)
        if not final:
            parts.append(PHASES)
        parts.append(f"The argumentation so far:\n{self._history_json(with_status=final)}")
        return "\n\n".join(parts)

    # ---- エージェントの呼び出し（スキーマ版: structured）。no schema 版は、これらを差し替える ----
    def _own_mains(self, role: str) -> list[Any]:
        """その陣営が出した main の argument（反論は含まない）。"""
        return [m.argument for m in self.history if m.role == role and m.kind == "main"]

    async def _ask_main(self, role: str, user: str | None = None) -> tuple[Any, Any]:
        """(LLM の出力, argument)。出せないときは argument = None。user がなければ、通常の main の指示。"""
        user = user or _main_user(self._own_mains(role))
        move = (await self.agents[role].structured(user, Phase1, system=self._system(role))).move
        return move, (move.argument if isinstance(move, MainArgument) else None)

    async def _ask_attack(self, role: str, target: Any, branch: list[Any] | None = None) -> tuple[Any, Any]:
        """(LLM の出力, argument)。攻撃できないときは argument = None。branch: P の返答のときの、この枝で P が出した argument。"""
        user = _attack_user(target, branch)
        move = (await self.agents[role].structured(user, Attack, system=self._system(role))).move
        return move, (None if isinstance(move, CannotAttack) else move.argument)

    async def _ask_integrate(self, role: str, mine: Any, theirs: Any) -> Any:
        user = INTEGRATE_USER.replace("{mine}", _dump(mine)).replace("{other}", _dump(theirs))
        return (await self.agents[role].structured(user, Integration, system=self._system(role))).move

    async def _ask_main_from_rule(self, role: str, rule: Any) -> tuple[Any, Any]:
        user = _main_from_rule_user(rule, self._own_mains(role))
        move = (await self.agents[role].structured(user, Phase1FromRule, system=self._system(role))).move
        if not isinstance(move, MainArgumentFromRule):
            return move, None
        argument = Argument(rules=[*move.premises, move.warrant])
        return MainArgument(argument_type="main_argument", argument=argument), argument

    # ---- 判定（スキーマ版: 機械的）。no schema 版は、判定用 LLM に差し替える ----
    async def _undercuts(self, x: Any, y: Any) -> bool:
        return undercuts(x, y)

    async def _rebuts(self, move: Any, a: Any, t: Any) -> bool:
        """a が t を rebut しているか。スキーマ版は、a の宣言が rebut か。"""
        return bool(move.attack_type == "rebut")

    async def _warrant(self, argument: Any) -> Any:
        return argument.warrant()

    async def _defeats(self, a: Any, t: Any, rebut: bool) -> bool:
        if not rebut:
            return True  # undercut と宣言した攻撃は、判定せずに defeat とする（宣言を信じる）
        return not await self._undercuts(t, a)  # rebut と宣言した攻撃は、既出の相手が undercut し返せるかだけを見る

    async def _defeated_back(self, a: Any, t: Any, rebut: bool) -> bool:
        return await self._undercuts(t, a) or (rebut and not await self._undercuts(a, t))

    async def _strictly_defeats(self, a: Any, t: Any, rebut: bool) -> bool:
        return await self._defeats(a, t, rebut) and not await self._defeated_back(a, t, rebut)

    # ---- 補助 ----
    @property
    def budget_left(self) -> bool:
        return self.turns < self.max_turns

    def _record(self, role: str, content: Any, kind: str, argument: Any = None, **info: Any) -> int:
        self.history.append(Message(role, content, kind, argument, **info))
        return len(self.history) - 1

    def _last_main(self, role: str) -> Any:
        """その陣営の最後の主張（main。比較手法では、最後の発言 = turn）。"""
        for m in reversed(self.history):
            if m.role == role and m.kind in ("main", "turn"):
                return m.argument
        return None

    def _log(self, text: str) -> None:
        self.trace.append(text)

    # ---- phase 1 / phase 2 ----
    async def run(self) -> Result:
        turn = AG1
        failed_in_a_row = 0
        while True:
            if not self.budget_left:
                return await self._close()
            content, argument = await self._ask_main(turn)
            if argument is None:  # 出せない は move ではない。ターンに数えない
                self._log(f"{turn}.main_argument → できない{_reason(content)}")
                if all(self._last_main(role) is not None for role in (AG1, AG2)):
                    # 両者の main argument がある: 出せない側が、すぐ統合する。統合は main を作る前の準備で、終了条件は変えない
                    made = await self._integrate(turn, evaluate=True)
                    if self.justified_index is not None:
                        return await self._close()
                    failed_in_a_row = 0 if made else failed_in_a_row + 1
                    if failed_in_a_row == 2:
                        return await self._close()  # 両者が続けて main を出せない
                    turn = other(turn)
                    continue
                failed_in_a_row += 1
                if failed_in_a_row == 2:
                    return await self._close()  # 両者が続けて出せず、統合もできない
                turn = other(turn)
                continue
            failed_in_a_row = 0
            self.turns += 1  # ターン = 対話の move（履歴に入った main と攻撃）。P&S
            index = self._record(turn, content, "main", argument, phase="main", proponent=turn)
            self._log(f"{turn}.main_argument → main_argument（履歴 {index}）")
            status = await self._decide_status(argument, turn, main_index=index)
            self.statuses[index] = status
            self._log(f"  地位: 履歴 {index} は {status}")
            if status == JUSTIFIED:
                self.justified_index = index
                return await self._close()
            turn = other(turn)

    def _already_answered(self, argument: Any, main_index: int | None) -> bool:
        """この main への、O の攻撃として、同じ内容がすでに履歴にあるか（その攻撃は、P が退けている）。"""
        key = content_key(argument)
        return any(
            m.kind == "attack" and m.phase == "defeat" and m.target_index == main_index and content_key(m.argument) == key
            for m in self.history
        )

    async def _decide_status(self, main: Any, proposer: str, used: int = 1, main_index: int | None = None) -> str:
        """used: この主張がすでに使ったターン（main の 1 回。統合から出した主張は 0）。ターンは、履歴に入った move だけ数える。"""
        opponent = other(proposer)
        chain: list[Any] = [main]
        chain_index: list[int | None] = [main_index]  # chain の各 argument の、履歴の番号
        thread_limit = self.max_turns // 2  # 1つの主張が使えるターン（上限の半分）
        while True:
            mover = opponent if len(chain) % 2 == 1 else proposer
            if not self.budget_left:
                self._log("  上限到達 → defensible")
                return DEFENSIBLE
            if used >= thread_limit:
                self._log(f"  この主張の上限（{thread_limit}）に到達 → defensible")
                return DEFENSIBLE
            # 鎖の偶数番目が P の argument（main と、これまでの返答）
            content, argument = await self._ask_attack(mover, chain[-1], branch=chain[0::2] if mover == proposer else None)
            if argument is None:  # 攻撃できない は move ではない。ターンに数えない
                self._log(f"  {mover}.attack → できない（鎖の長さ {len(chain)}）{_reason(content)}")
                if mover == opponent:
                    if len(chain) == 1:
                        return JUSTIFIED
                    chain, chain_index = [main], [main_index]  # O は M への別の攻撃を探す
                    self._log("  → O は M への別の攻撃を探す")
                    continue
                return OVERRULED  # P は strictly defeat できなかった
            # P&S 定義4.6: 木の子は、その argument を defeat する argument（同じものは 1 つ）。退けた攻撃の繰り返しは、新しい攻撃ではない
            if mover == opponent and len(chain) == 1 and self._already_answered(argument, main_index):
                self._log(f"  {mover}.attack → 履歴に入れない（すでに退けた攻撃と同じ内容）")
                self.invalid_attempts.append(
                    {
                        "role": mover,
                        "declared": getattr(content, "attack_type", None),
                        "reason": "すでに退けた攻撃と同じ内容",
                        "target_index": chain_index[-1],
                        "main_index": main_index,
                        "content": content.model_dump() if isinstance(content, BaseModel) else content,
                    }
                )
                return JUSTIFIED  # M を defeat する、ほかの argument がない（「攻撃できない」と同じ）
            target = chain[-1]
            rebut = await self._rebuts(content, argument, target)
            kind = "rebut" if rebut else "undercut"
            defeat = await self._defeats(argument, target, rebut)
            ok = defeat if mover == opponent else (defeat and not await self._defeated_back(argument, target, rebut))
            if not ok:
                # 求められる関係（O は defeat、P は strictly defeat）を満たさない攻撃は、履歴に入れない（move ではないので、ターンに数えない）。ログの invalid_attempts にだけ残す（分析用）。
                reason = "strictly defeat でない" if mover == proposer else "defeat でない"
                self._log(f"  {mover}.attack({kind}) → 履歴に入れない（{reason}）")
                self.invalid_attempts.append(
                    {
                        "role": mover,
                        "declared": kind,
                        "reason": reason,
                        "target_index": chain_index[-1],
                        "main_index": main_index,
                        "content": content.model_dump() if isinstance(content, BaseModel) else content,
                    }
                )
                if mover == proposer:
                    self._log("  P は strictly defeat できなかった → これ以上の返答なし")
                    return OVERRULED
                # O の攻撃が defeat でない: 対象を defeat する argument がない（「攻撃できない」と同じ。やり直しはない）
                if len(chain) == 1:
                    return JUSTIFIED
                chain, chain_index = [main], [main_index]  # O は M への別の攻撃を探す
                self._log("  → O は M への別の攻撃を探す")
                continue
            self.turns += 1
            used += 1
            index = self._record(
                mover,
                content,
                "attack",
                argument,
                phase="defeat" if mover == opponent else "counter",
                proponent=proposer,
                attack=kind,
                target_index=chain_index[-1],
            )
            self._log(f"  {mover}.attack({kind}) → 有効（履歴 {index}）")
            chain.append(argument)
            chain_index.append(index)

    # ---- 統合 ----
    async def _integrate(self, integrator: str, evaluate: bool) -> bool:
        """統合して、新しい rule から main argument を作る。戻り値: main argument を作れたか。"""
        self.integrated = True
        mine, theirs = self._last_main(integrator), self._last_main(other(integrator))
        if mine is None or theirs is None:
            self._log(f"統合できない（{integrator} か相手に main argument がない）")
            return False
        rule = await self._ask_integrate(integrator, await self._warrant(mine), await self._warrant(theirs))
        if isinstance(rule, CannotIntegrate):  # 出せない と同じで、履歴には入れない
            self._log(f"{integrator}.integrate → できない{_reason(rule)}")
            return False
        self._record(integrator, rule, "integrate")
        self._log(f"{integrator}.integrate → rule")
        content, argument = await self._ask_main_from_rule(integrator, rule)
        if argument is None:
            self._log(f"{integrator}.main_argument_from_rule → できない{_reason(content)}")
            return False
        index = self._record(integrator, content, "main", argument, phase="main", proponent=integrator)
        self._log(f"{integrator}.main_argument_from_rule → main_argument（履歴 {index}）")
        if evaluate:
            status = await self._decide_status(argument, integrator, used=0, main_index=index)
            self.statuses[index] = status
            self._log(f"  地位: 履歴 {index} は {status}")
            if status == JUSTIFIED:
                self.justified_index = index
        return True

    # ---- 終了処理 ----
    async def _close(self) -> Result:
        if not self.budget_left and self.justified_index is None and not self.integrated:
            self._log("上限到達・未統合 → ag1 が統合（評価しない）")
            await self._integrate(AG1, evaluate=False)
        return await self._finish()

    async def _finish(self, closed_by: str | None = None, answer: str | None = None) -> Result:
        """地位を付けて、最終回答を書く。answer を渡すと、最終回答は書かない（MAD の judge が書いたもの）。"""
        for i, m in enumerate(self.history):
            if m.kind == "main":
                self.statuses.setdefault(i, DEFENSIBLE)
        justified = self.justified_index is not None
        if answer is None:
            user = FINAL_ANSWER_USER_JUSTIFIED if justified else FINAL_ANSWER_USER_LIMIT
            response = await self.agents[AG1].chat(user, system=self._system(AG1, final=True))
            answer = _text(response)
            self._log(f"final_answer（{'justified あり' if justified else '上限・justified なし'}）")
        if closed_by is None:
            closed_by = "justified" if justified else ("turn_limit" if not self.budget_left else "no_more_arguments")
        return Result(
            answer, self.history, self.statuses, self.justified_index, self.turns, closed_by, self.trace, self.invalid_attempts
        )
