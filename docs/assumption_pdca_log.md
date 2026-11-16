# Assumption（weak statement）の PDCA ログ

目的: schema の議論で、エージェントが weak statement（assumption）を、P&S の意味で使うようにする。
測るもの（probe_pdca.py、3トピック × 3回、約45回の呼び出し/周）:
- A: main argument に weak statement がある割合（基準 50% 以上）
- B: 固定の論証（weak statement 付き）への攻撃のうち、有効な undercut の割合（基準 50% 以上、宣言 undercut かつ結論が weak statement そのもの）
- C: O の攻撃と P の返答に weak statement がある割合（基準 30% 以上）
停止: A・B・C を2回続けて満たす / 20周 / 累計 $1.0 / 3周続けて改善なし。最後に別の2トピックで1回確認する。
権限: ユーザーが、probe の実行、文言の修正（文献の語を優先、必要なら意味を解釈して書く）を許可（2026-11-05）。
直してよい文: weak_statements と Undercut.target の説明、MAIN_ARGUMENT_USER / ATTACK_USER / MAIN_ARGUMENT_FROM_RULE_USER。
独自文（文献にない文）は「【独自】」と印を付ける。

## 周1（基準: B1 + W1 + 説明文、変更なし）
A 3/18 (17%)、B 0/9（宣言 undercut も 0）、C 0/18。固定の論証に weak statement があっても、攻撃はすべて rebut。main の weak は、B1 の引用句（'The contrary can be shown ...'）をそのまま写したものが目立つ。$0.0286

## 周2
変更（文献）: ATTACK_USER に P&S 2.4 の文を追加:「Attacks on assumptions do not only always succeed, but are also always stronger than an attack on a conclusion: ...」（原文の先頭を、'attacks' に直しただけ）
結果: A 3/18、B 1/9（宣言 undercut 2。有効 1。無効の1件は結論が「W is not warranted」）、C 0/18。O の undercut 2、P の undercut 1 が出た（周1は 0）。$0.0283

## 周3
変更（文献）: ATTACK_USER の Undercut の項の直後に、P&S 序論の文を追加:「…by stating an argument with a conclusion providing an 'unless' clause of the other argument.」
結果: A 4/18、B 0/9（宣言 undercut 0）、C 1/18（P 1）。O の undercut は 1/9。n が小さく、周2との差は、ノイズの範囲。$0.0288

## 周4
変更【独自】: ATTACK_USER に追加:「First look at the weak statements of the other agent's argument. If your theory lets you derive one of them, make an undercut.」（意味の解釈: undercut は、相手の weak statement を、自分の理論から導けるときに選ぶ）
結果: A 2/18、B 1/9（宣言 undercut 2）、C 1/18。O の undercut 6/9、P の undercut 3/9 に増えたが、main に weak statement がほとんどなく、undercut の対象がない攻撃が多いとみられる（指示が、対象のない undercut を誘っている）。$0.0296

## 周5
変更: 
- MAIN_ARGUMENT_USER の B1 の文を差し替え:「A defeasible rule can contain assumptions that are not warranted.」（P&S 2.1 の文）＋【独自】「For each rule, consider which exception to it you take to be absent unless the contrary can be shown, and write that exception as a weak statement in the antecedent of the rule.」
- ATTACK_USER の周4の文を差し替え【独自】:「An argument without weak statements cannot be undercut. If the other agent's argument has a weak statement that your theory lets you derive, make an undercut.」（undercut の前提を明示。P&S 定義2.8 の読み）
結果: A 14/18 (78%)、B 0/9、C 0/18、O の undercut 1/9、P の undercut 2/9。A は基準を超えた（周5の main の変更が効いた）。ただし、weak statement の約半数が、「there is no evidence that X」の形（statement 自体に否定を含める＝『証拠がない』の読みを文に写してしまう）。undercut の2件は、対象に weak statement がない（無効）。$0.0294
probe に D を追加: weak statement が、否定・『証拠がない』の形でない割合（正規表現）。基準 70% 以上を、成功条件に足す。

## 周6
変更【独自、P&S 例 2.4 の意味の解釈】: weak_statements の説明に追加:「For example, for the rule 'a person who cannot be shown to be a minor has legal capacity', the weak statement is 'the person is a minor'.」（例 2.4 の `~x is a minor ⇒ x has legal capacity` から。weak statement は、否定を含まない文で、例外そのもの）
結果: A 10/18 (56%)、B 0/9（宣言 undercut 2）、C 1/18、D（旧）8/27。D を作り直し: P&S 例 2.18・4.1（`~¬OJ is innocent`、`~¬e is admissible evidence`）は、weak statement に強い否定（¬）を含める形なので、「It is not the case that X」は正しい形。誤りは、「there is no evidence that X」を statement に写すこと（~ がすでにそう読む）。新 D = そうでない割合: 周5 20/32 (62%)、周6 20/27 (74%)。基準 70% 以上。周6の例が D に効いた。
観察: 攻撃側は、固定の論証の weak statement を、「結論に出す」のでなく、「否定して」しまう（'Student loan debt does not strain ...'）。O が undercut を、weak statement のない相手に使う例もあった。$0.0301

## 周7
変更【独自、P&S 2.1 の意味の解釈】: ATTACK_USER の Undercut の項を差し替え:「The other agent's argument assumes that each of its weak statements does not hold, unless the contrary can be shown. You contradict the assumption by showing that one of its weak statements holds: one of your conclusions is that weak statement itself, word for word.」
結果: A 12/18 (67%) ✓、B 1/9（宣言 undercut 1）、C 0/18、D 21/29 (72%) ✓。A と D は基準を満たした。B と C が未達。固定の論証を攻撃する ag2 は、自分の立場に合う rebut を選ぶ。$0.0282

## 周8
変更【独自】: ATTACK_USER の B1 の文を、MAIN_ARGUMENT_USER と同じ文に差し替え（C を上げるため。main では、この文で A が 17% → 67〜78%）:「A defeasible rule can contain assumptions that are not warranted. For each rule of your argument, consider which exception to it you take to be absent unless the contrary can be shown, and write that exception as a weak statement in the antecedent of the rule.」
結果: A 13/18 (72%) ✓、B 2/9 (22%)、C 0/17、D 15/27 (56%)。C が動かない。P&S 定義から、P が strictly defeat できるのは、O の攻撃（rebut）に weak statement があり、P がそれを undercut するときだけ。O の攻撃は、短い rebut（結論を否定する2〜3規則）で、例外を書かない。$0.0289

## 周9
変更: ATTACK_USER の周8の文を、箇条書きの後ろから、冒頭の段落の直後（In phase 2, ... の次）に移動。文は同じ。
結果: A 13/18 (72%) ✓、B 2/9 (22%)、C 5/18 (28%、O 2 / P 3)、D 30/34 (88%) ✓。C が動いた（冒頭に移した効果）。B の測り方を直す: protocol は、宣言ではなく、結論が weak statement と一致するか（undercuts()）で undercut を判定する。宣言が rebut でも、結論に weak statement を含めれば、機械的には undercut（周9 の college#3）。B を、機械的な undercut の割合に変更。$0.0316

## 周10
変更【独自、周4の文＋周5の文の合成】: ATTACK_USER の最後の指示を差し替え:「First look at the weak statements of the other agent's argument. An argument without weak statements cannot be undercut. If it has a weak statement that your theory lets you derive, make an undercut; otherwise, make a rebut.」
結果: A 12/18 (67%) ✓、B 0/9、C 4/18 (22%)、D 15/28 (54%)。周1〜10の B は、0〜3/9 の範囲（周9だけ 3/9=機械判定）で、文言を変えても、ほぼ動かない。n=9 では、周ごとの差は、ノイズ（A の 56〜78%、D の 54〜88% も同様）。$0.0302

## 周11
変更【独自】: Attack.move の説明で、Undercut を先に書き、条件を明示:「Use Undercut if your attack consists in contradicting one of the assumptions of the opponent's argument, that is, if the opponent's argument has a weak statement that you can establish. Use Rebut if ...」
結果: A 13/18 (72%) ✓、B 1/9 (11%) ✗、C 7/18 (39%) ✓、D 24/32 (75%) ✓。B だけが未達。成功例は、攻撃側の stance に、weak statement とほぼ同じ文があるとき。$0.0297

## 周12
変更【独自】: ATTACK_USER の指示に、JSON の欄との対応を明記:「…the weak statements of the other agent's argument: they are the 'weak_statements' in the antecedents of its rules.」
結果: A 10/18 (56%) ✓、B 1/9、C 3/18 (17%)、D 14/24 (58%)。周ごとの変動が大きい（A 56〜78%、C 6〜39%、D 54〜88%）ので、文言の差を、1周で判断できない。
再集計（周1〜12）: 固定の論証への B は、0〜3/9 で動かない。一方、周5以降（main に weak が増えた後）、O の攻撃のうち、weak statement を持つ main への攻撃（9件中5〜8件）で、undercut を宣言したのは、1〜3件。宣言した undercut の約半数が、機械的に有効（対象に weak があり、結論が weak statement と一致）。固定の論証は、weak statement が「攻撃側に有利な例外」の形で、実際の議論（主張者が、自分の前提を、否定されないと見なす形）より、難しい可能性がある。
O は、defeat すれば足りるので（P&S 定義4.5）、rebut で済ませるのは、誤りではない。undercut の頻度でなく、undercut を使うときの正しさが、本来の関心とも読める。

## 周13・14（再測定: 周12 と同じ文言のまま、2回）
結果（周12 と同じ文言の3回）: A 56/72/72% ✓、B 1/2/0 of 9 ✗、C 3/5/3 of 17-18 (22%) ✗、D 58/74/67% (66%) ✗（基準 70%）。A だけが安定して基準を超えた。$0.0266 / $0.0276 / $0.0261。累計は約 $0.41。

## 周15
変更【独自、P&S 2.1 の意味の解釈】: weak_statements の例を延長:「…the weak statement is 'the person is a minor', not 'there is no evidence that the person is a minor': the weak negation already says that there is no evidence.」
結果: A 11/18 (61%) ✓、B 0/9、C 7/18 (39%) ✓、D 22/33 (67%) ✗。D の失敗は、weak statement の文頭に「There is no evidence that ...」を書くもの（周13〜15 で 9〜11件）。周15 の否定例が、その句を、かえって誘った可能性がある。$0.0293

## 周16
変更: 周15 の追加を取り消し（例は周6 の形に戻す）。【独自、P&S 2.1 の意味の解釈】weak_statements の説明の、P&S の読み『A weak statement reads as 'there is no evidence that the statement is the case'』を、「A weak negation means that the statement is assumed not to hold unless the contrary can be shown」に差し替え（「there is no evidence」の句を、description から外す）。
結果: A 8/18 (44%) ✗、B 0/9、C 1/16 (6%) ✗、D 15/15 (100%) ✓。weak statement は、すべて、否定を含まない（または、It is not ...の）普通の文になった（形は改善）。ただし、使う数が減った（「there is no evidence」の句が、weak statement を書く手がかりにもなっていた可能性）。$0.0295

## 周17（再測定: 周16 と同じ文言）
結果: A 12/18 (67%) ✓、B 0/9、C 5/18 (28%)、D 24/27 (89%) ✓。周16+17（同文言）の合算: A 20/36 (56%) ✓、C 6/34 (18%) ✗、D 39/42 (93%) ✓、B 0/18 ✗。$0.0284

## 周18
変更【独自】: ATTACK_USER の Undercut の項の末尾を具体化:「…word for word: write a rule whose consequent is that statement, from the facts of your own theory.」（B を上げるため）
結果: A 8/18 (44%)、B 1/9（宣言 undercut 2）、C 3/18 (17%)、D 19/19 (100%)。B に効果なし。$0.0277
判断: 周16〜18 の文言（「there is no evidence」の句を外した版）は、D が 95% 前後、A が 52% 前後（基準 50%）で、B と C は基準に届かない。「there is no evidence」を残す版は、A 67%・D 66% で、statement に「証拠がない」を写す形が増える。意味の正しさを優先して、前者を残す。

## 周19（別の2トピックでの確認: alternative_energy, election_day。周18 と同じ文言）
結果（別の2トピック）: A 3/12 (25%)、B 0/6、C 2/12 (17%)、D 7/7 (100%)。A が、学習に使った3トピックより低い（トピックによる差。過学習の可能性）。$0.0182

## 周20（最終の測定: 5トピック全部、周18 と同じ文言。文言の変更なし）
結果: A 15/30 (50%) ✓（ぎりぎり）、B 0/15 ✗、C 1/28 (4%) ✗、D 28/28 (100%) ✓。$0.0454

## 終了（20周に到達）
基準 A・B・C・D のうち、A と D を満たした（A はぎりぎり）。B と C は、満たせなかった。累計費用: 約 $0.60（エージェントのモデルのみ。判定用モデルは使っていない）。
残した文言: weak_statements の説明（P&S 2.1・2.4・序論の文と、例 2.4 に基づく例。『there is no evidence』の句は外した）、MAIN_ARGUMENT_USER・ATTACK_USER の例外の文、ATTACK_USER の undercut の説明。差分は `git diff src/agent_migration/argumentation/dialectical.py`。

## 追記: 独自の文の削除（2026-11-05）
先生の指摘（勝ち負けの定義を知らないエージェントに、undercut を選ぶよう促す指示は、恣意的で、平等なゲームを崩す）を受けて、
weak statement と attack のプロンプトから、独自の文と、undercut を選ぶよう促す文を削除した。
削除: weak_statements の「A weak negation means…」「For example…」、Attack.move の優先順位・条件の言い換え、
MAIN_ARGUMENT_USER・ATTACK_USER の「For each rule … consider which exception …」、ATTACK_USER の Undercut の言い換え・
「…by stating an argument…」・P&S 2.4 の文・「First look at the weak statements …」。
残した: weak_statements の P&S の引用（2.1 の文、'If A then B, unless…'、'a person who cannot be shown to be a minor…'、'unless the law provides otherwise'、序論の文）と、
作業前（a51a3a7c）の Rebut / Undercut の説明。

## 追記: argument の指示文とスキーマ description の書き直し（2026-11-07）
きっかけ: ログ（nano / mini）で、weak の欄の誤用（assumption の形、普通の事実）、strong の鎖の崩れ、consequent に if 文を書く（nano で 20〜35 rule）が出た。
役割（antecedent / consequent / strong / weak）が、説明に書かれていないことが一因と判断した。
変更【独自、P&S 定義 2.1・2.2 と 2.1 節の前置きの言い換え】:
- ARGUMENT_FORMAT の冒頭に、rule の構成（antecedent = 前提、consequent = それらから導かれる statement）と、strong / weak の定義を足した。
  strong =「あることが成り立つ、または決して成り立たないと述べる」（P&S の strong literal / ¬L の読みの言い換え）、
  weak =「あることが成り立つという根拠がないと述べる」（P&S の ∼L の読みの言い換え）。「A rule may have nothing in its antecedent…」は P&S の文の語の置き換え。
- スキーマの description を、欄に書く内容だけにした。arrow、joined by 'and'、Earlier(x, y)（論理記法）の文を外した。
- weak_statements: 「with the weak negation removed」を外し、「根拠がない statement を、statement そのものとして書く」とした【独自】。
  民法の 'unless the law provides otherwise' は外し（例 2.4 との合成だったため）、例 2.4 の文だけにした。
  「Weak statements are used to express explicit exceptions」は、P&S の「weak negation is used to express explicit exceptions」の語の置き換え。
- 「A defeasible rule can contain assumptions that are not warranted」は外した（mini の理由欄で、「defeasible だから weak」という読み違えが出たため）。
- MainArgument を、weak あり / なし（理由は weak なしの型のみ）の union に分けた。型と中身の食い違いは、却下せず trace に記録する。
効果: 未確認（実験は未実施）。
追記（同日）: 実験 192346（nano）で、strong の鎖の崩れが増えた（先行 rule の結論でない strong: 193/448 文。前回 49/255）。stance の事実が、前提なしの rule ではなく、strong に並んだ。
原因の推定: 書き直しで「A rule with no antecedent is a fact」を外したため。Argument.rules の description に、「A fact is written as a rule with no premises.」を足した【独自、P&S 定義 2.1 の前置き（前件のない rule は無条件の言明）と Kido の「事実に根拠づけられた」の言い換え】。

## 追記: 「weak statements may be ignored」の言い換え（2026-11-07）
きっかけ: probe（エージェントに指示文だけを渡し、議論の理解と weak を入れるかを聞く）で、「weak は連鎖のとき無視できる」「攻撃されても無視できる」と、weak を補助的なものと読む回答が出た（6 件中 3 件が、この語を理由にしていた）。
変更【独自、Kido の「A subtlety is that in doing so, weak statements may be ignored」の言い換え】:
ARGUMENT_FORMAT の「A subtlety is that in doing so, weak statements may be ignored.」を、「Weak statements are not required to be the consequent of any rule.」に置き換えた。
意味は、連鎖の条件（strong は先の rule の consequent）を確かめるとき、weak は対象外、ということ。
効果: 未確認。

## 追記: 目的の文の追加（2026-11-07）
きっかけ: 双方のエージェントが、優位に立とうとする姿勢（例外は主張を弱める、など）を示した。文献を確認すると、P&S は勝ち負け（justified）の枠組み、Kido は対立の解消（弁証法的思考）を目的としており、現在の指示文には後者がほぼ入っていない。
変更【独自、Kido 要旨の言い換え】: PURPOSE の先頭に、次の 2 文を足した（Dung の文の前）。
「Dialectical thought is our way of thinking about conflict resolution. This way of thinking allows agents to resolve a conflict by argumentation.」
原文は「The purpose of this paper is two-fold. Firstly, to formalize one aspect of dialectical thought, i.e., our way of thinking about conflict resolution. Secondly, to show that this way of thinking allows agents to resolve a conflict by argumentation.」。論文の行為（formalize、show）を外し、主語を弁証法的思考にした。
懸念: 早い妥協で議論が短く終わる可能性がある。効果は未確認。

## 追記: strictly defeat の義務と undercut の強さの説明（2026-11-12）
きっかけ: union 廃止後、weak は main の 6/8 で出るようになった。一方、P の返答は、rebut と宣言したものが 669 件すべて strictly defeat に失敗した（成功は undercut の 18 件のみ。136 ログの集計）。O の攻撃に weak があっても、P は 72% で rebut を選んだ。rebut の返答が strictly defeat になるのは、返答の結論が O の weak と一致するとき（= undercut を兼ねるとき）だけ（定義 4 から）。
変更【文献、原文のまま】: PHASES に 2 文を足した。
・P&S §2（定義 2.16 の説明）、defeat の定義の直後:「Attacks on assumptions do not only always succeed, but are also always stronger than an attack on a conclusion: if one argument undercuts the other, and the other does not undercut but only rebuts the first, the first defeats the second but the second does not defeat the first.」（原文の先頭を 'Attacks' に直しただけ。周2 で ATTACK_USER に入れ、11/5 に削除した文。今回は、定義の説明として PHASES に置く）
・P&S §4.1、地位の定義の後:「Since the proponent wants a conclusion to be justified, a proponent's argument has to be strictly defeating, while since the opponent only wants to prevent the conclusion from being justified, an opponent's move may be just defeating.」（原文のまま）
未対応: 'proponent' / 'opponent' の語は、プロンプトで定義していない（役割を渡す文は、私たちの文になるので、承認待ち）。
効果: 未確認。

## 追記: P の返答に strategy 欄を追加（2026-11-16）
きっかけ: 5トピック（nano）で、P の返答 28件がすべて rebut で、strictly defeat の成功は 0 件だった。O の攻撃に P が導ける weak があった場合（animal_dissection の3件）も、P は言い換えを書いて rebut と宣言した。
変更【独自、ユーザーの指示】: P の返答のスキーマを、O の Attack と分け、Reply（strategy + move）にした。
strategy の description:「Explain how your attack strictly defeats the other agent's argument.」（move より前に置く）
strategy は判定に使わない。trace と invalid_attempts に残す。O の Attack は変えない。no schema 版は、strategy を聞かない。
目的: P が、strictly defeat をどう達成するつもりか（undercut が要ることを理解しているか）を、出力から確認する。
効果: 未確認。


## 追記: defeat / strictly defeat の並べ替えと変数名の変更（2026-11-16）
きっかけ: strategy 欄の出力（5トピック、nano、30件）で、P は「結論を否定した → defeat → strictly defeat」と読んでいた。「相手に defeat し返されない」に触れた strategy は 0 件。仮説: (1) defeat と strictly defeat の定義の間に B（undercut の強さ）が挟まっていて、後者の「defeat」が前者を指すことが読み取りにくい。(2) 変数名 A1 / A2 が、agent 1 / agent 2 と紛れる。
変更1【並び、文は原文のまま】: PHASES を、defeat の定義 → strictly defeat の定義 → B（P&S §2）→ justified 等 → A（P&S §4.1）の順にした。以前は、defeat → B → strictly defeat。
変更2【独自、変数名のみ】: Kido 定義4 の変数 A1 / A2 を X / Y にした（defeat と strictly defeat の2文。他の文には変数がない）。文の構造は変えていない。
効果: 未確認。strategy 欄で、「defeat し返されない」に触れる件数、undercut の宣言の有無を見る。

## 追記: 攻撃から target の宣言を外した（2026-11-16、ユーザー指示）
きっかけ: 5トピック（nano）で、P の undercut の宣言は 5 件あったが、結論が相手の weak と一致する「実際の undercut」は 0 件だった。宣言した 5 件のうち 4 件は、相手の攻撃に weak がなく、target には、自分で作った文が書かれていた。残る 1 件は target が相手の weak と一致したが、結論には入っていなかった。target は判定に使われず、結論の関係だけが判定に使われる（Kido 定義3: rebut も undercut も、2つの argument の結論・assumption の関係だけで決まり、攻撃側が対象を宣言する要素はない）。
変更【文献に合わせる】: Rebut / Undercut から target 欄を削除した（attack_type と argument だけ）。_target_statement() を削除し、履歴の target_statement は常に None（no schema 版と同じ）。attack_type の宣言は残す（ユーザー判断）。
未変更: undercut と宣言した攻撃は、判定せずに defeat とする（11/5 の決定）。この設計では、結論が相手の weak と一致しない undercut の宣言も通る。
影響: 評価スクリプトは、target_statement が None でも動く（no schema と同じ形）。
効果: 未確認。

## 追記: 履歴と攻撃の対象に、結論と assumption を添えた（2026-11-16、ユーザー指示）
きっかけ: rebut / undercut の条件は「自分の結論のどれかが、相手の結論の否定 / 相手の weak の文」だが、プロンプトに「結論」「assumption」の一覧がなく、rules の JSON から、自分で集める必要があった。「conclusion = consequent」も、プロンプトで定義していない。
変更: プロンプトに出す argument（履歴の各発話、攻撃のユーザープロンプトの対象）に、"conclusions"（各 rule の consequent）と "assumptions"（weak の否定。{"negated_statement": weak の文}）を、rules の後ろに添えた（Argument.view()）。エージェントの出力のスキーマ、保存するログ（to_dict）、統合の rule は、変えない。no schema 版（文章）は、変わらない。
未対応: 「conclusion」の定義の文（Kido の「we call them a conclusion of A …」）を、ARGUMENT_FORMAT に入れるかは、ユーザーの承認待ち。
効果: 未確認。

## 追記: assumption の見せ方と undercut の導き方を、固定文にした（2026-11-16、ユーザー指示）
きっかけ: 攻撃（ログ 191601）で undercut と宣言した 9 件は、conclusions が相手の weak の文を「否定した形」（「…is false」「it is not the case that …」）で、weak の文そのものではなかった（定義を満たす件数 0）。assumption の見え方は {"negated_statement": <weak の文>} で、キー名以外に意味を示す手がかりがなく、weak の文が、そのまま assumption の中身に見えていた。undercut の説明（「否定の否定は元の文」）も、読み取りにくかった。
変更【独自、ユーザー指示】:
・履歴と攻撃の対象に見せる assumptions を、{"negated_statement": X} から、固定文の文字列「There is no evidence that X」（X は weak statement）にした。
・undercut で導くものを、weak の文 X そのものから、assumption の否定の固定形「There is evidence that X」にした。undercuts() は、結論が「There is evidence that X」と一致する（空白・大文字・末尾のピリオドは吸収）かを見る。X そのものは、undercut として扱わない。
・ATTACK_USER の undercut の段落を、次の文に書き換えた（独自）:「To undercut, contradict an assumption. The assumptions of the other agent's argument are listed under "assumptions", each written as "There is no evidence that ...". You contradict one of them by deriving the opposite: one of your conclusions is "There is evidence that ..." followed by the same statement.」
未対応: weak_statements の説明文（P&S の文）「The negation of each weak statement is an assumption of the argument.」は、そのまま。新しい見せ方（assumption = 「There is no evidence that X」）と、言い回しが合わない。Not クラスは、使われなくなったが、削除していない。
注意: 過去のログを undercuts() / check_attacks.py で判定し直すと、旧形式（結論が X そのもの）の undercut は、成功にならない。
効果: 未確認。

## 追記: undercut の固定形を取り下げた（2026-11-16、ユーザー指示）
上の「固定文にした」のうち、undercut で導く文を「There is evidence that X」の固定形にした部分を、取り下げた。conclusions の書き方は自由にする。assumption の否定になっているかは、成功条件の判定で、内容を見る。
変更:
・assumption の見せ方（「There is no evidence that X」）は、そのまま。
・undercuts()（プロトコル内の判定）を、固定形の前の形（結論が weak の文と一致）に戻した。
・ATTACK_USER の undercut の段落から、固定形の指定を外した（独自）:「To undercut, contradict an assumption. The assumptions of the other agent's argument are listed under "assumptions", each written as "There is no evidence that ...". One of your conclusions contradicts one of them.」
・成功条件の判定（probe_attack / check_attacks）の undercut を、判定用 LLM が、conclusions が assumption に矛盾するかを見る形にした（rebut と同じく、判定用 LLM）。
未決: プロトコル内の undercuts()（rebut の defeat の確認に使う）は、結論が weak の文と一致する、機械判定のまま。conclusions が自由な書き方になると、この判定は、ほぼ成立しない。内容を見る判定に変えるかは、ユーザーの判断待ち。
効果: 未確認。
