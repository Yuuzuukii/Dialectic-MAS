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

## 追記: strictly defeat の言い換えを足した（2026-11-16、ユーザー指示）
きっかけ: P の strategy（194047、25 件）は、「結論を否定した（rebut）→ strictly defeat」と書いており、「相手が defeat し返さない」に触れたものがほぼなかった。定義の後半（Y does not defeat X）を、rebut に当てはめて考えていない。
変更【独自（導出）】: strictly defeat の定義（Kido 定義4、原文のまま）の直後に、次の1文を足した:「In other words, X strictly defeats Y exactly when X undercuts Y and Y does not undercut X.」
根拠: defeat の定義と、rebut が対称（Kido）であることから導ける。全 8 パターン（undercut の向き 2 つ × rebut の有無）で、元の定義と一致することを確認した（実装の _strictly_defeats の判定とも一致）。元の定義は、そのまま残している（置き換えていない）。
注意: 先生の指摘（undercut を促す指示は恣意的）との関係は、確認していない。導いた帰結で、誘導ではないが、確認してよい。効果が出るのは、対象に assumption がある場面（P の返答 25 件中 4 件）に限られる。
効果: 未確認。

## 追記: P の返答の strategy 欄を削除した（2026-11-16、ユーザー指示）
理由: strategy の出力から、P が rebut を選ぶ理由（結論を否定すれば defeat になる、相手に assumption がない、など）が分かったため。目的を果たしたので、Reply（strategy + move）を廃止し、P の返答も、O の攻撃と同じ Attack に戻した。trace の「strategy: …」と、invalid_attempts の "strategy" も、なくなった。
未変更: 履歴の保存形式（to_dict）、他のスキーマ。以前の実験ログ（strategy が入っているもの）は、そのまま残る。
効果: 攻撃の出力が、strategy を先に書かない形に戻るため、P の rebut / undercut の選び方が変わるかを見る。

## 追記: 「No two arguments you present have the same content.」を削除した（2026-11-16、ユーザー指示）
きっかけ: P&S 1997 では、内容の繰り返しを禁じられるのは P（proponent）だけ（Definition 4.5 の条件2、「same branch」の範囲つき。p.47-48）。O は繰り返しが「できなければならない」（Example 4.4）。PHASES の当該文は、全員に同じ文として入っていた（文献の原文ではなく、私たちの書き方）。ユーザー判断: argument 内の rule の重複（同じ consequent）は、argument 共通の規則（ARGUMENT_FORMAT に既にある）。意味的に同じ内容を繰り返さないのは P だけ。
変更: PHASES から、当該文を削除した。P だけに繰り返しを禁じる文は、入れていない（未対応）。
効果: 未確認。O が、以前に出した攻撃と同じ内容を、もう一度出せるようになるかを見る。

## 追記: P だけの繰り返し禁止の文を足した（2026-11-16、ユーザー承認）
きっかけ: 全員に共通の「No two arguments you present have the same content.」を削除したので、P だけに繰り返しを禁じる文を足す。文献: P&S 1997 Definition 4.5 条件2「If Player_i = Player_j = P and i ≠ j, then Arg_i ≠ Arg_j」、p.47「no two moves of the proponent in the same branch of the dialogue may have the same content」。O は繰り返しが「できなければならない」（Example 4.4）。
検討: 「branch」の語は、プロンプトに定義がなく、履歴も平らな列（どの攻撃がどの argument への攻撃か、見えない）なので、エージェントが範囲を特定できない。範囲を、履歴から見える単位（自分の main を守っている間）にした。履歴に branch 番号を振る案は、見送った（効果が出なければ、次に試す）。
変更【独自、文献の言い直し】: PHASES の末尾（P&S §4.1 の文の後）に、次の1文を足した:「While you defend your own main argument, no two among that main argument and your replies to the attacks on it have the same content.」
・「Since your latest main …」の案から、文面を変えた: その文では、自分が O として他方の main を攻撃している間も、自分の最新の main の後の発話に当たり、O の繰り返しも禁じてしまうため。「自分の main を守っている間」に限った。
・範囲は、1つの main の木の中（別の branch を含む）で、P&S（同じ branch の中）より、少し厳しい。
・プロトコル側の重複チェックは、なし。
効果: 未確認。P の返答が、自分の main の内容を繰り返す件数（例: AI トピック）が減るかを見る。

## 追記: 履歴に branch 番号を振り、繰り返し禁止の文を原文に戻した（2026-11-16、ユーザー承認）
きっかけ: P だけの繰り返し禁止の文（私が書いた「While you defend your own main argument, …」）を入れた実験（204249）で、P の返答が、自分の main と同じ意味の繰り返しである割合は、77%（17/22、201633）から 63%（19/30）。14 ポイントの減少で、n が小さく、傾向が見えた程度。「branch」の語を、エージェントが理解できるか、範囲が分からない、という懸念から、履歴に branch 番号を振る案を試す。
変更:
・プロンプトの履歴の、攻撃・返答の発話に、"branch": N を足した（role の次）。N は、議論全体の通し番号。O が攻撃できなくなり、main に戻るたびに、新しい番号。main には、番号を付けない（複数の branch の根のため）。保存するログ（to_dict）には、入れない。
・PHASES の繰り返し禁止の文を、独自の文から、P&S p.47 の原文（loop checker）に戻した:「No two moves of the proponent in the same branch of the dialogue may have the same content.」
未対応: 原文の "proponent" を、エージェントが自分に当てはめられるかは、P&S §4.1 の文と同じ制約のまま。「branch」の語は、プロンプトで定義していない（履歴の "branch" の欄で、意味を推測してもらう）。
効果: 未確認。P の返答が、自分の main と同じ意味の繰り返しである割合（204249: 63%）が、下がるかを見る。

## 追記: 繰り返し禁止の文を、P の返答のユーザープロンプトに移した（2026-11-16、ユーザー指示）
きっかけ: 履歴に branch 番号を振り、P&S の原文をシステムプロンプトに入れた実験（205428）で、P の返答が、自分の main と同じ意味の繰り返しである割合は 75%（18/24）。基準（201633）の 77%、私が書いた文の 63%（204249）と、揺れの範囲。システムプロンプトの中の1文で、約 40,000 字の履歴の直前に埋もれ、攻撃を書くユーザープロンプトには出ず、自分が proponent と分かる手がかりもない。静的な部分は、旧（5689e8c8）から約 25% 増え（2,525 → 3,160 字）、履歴は、conclusions と assumptions で、約 1.3 倍。
変更:
・P の返答のときだけ、攻撃のユーザープロンプト（ATTACK_USER）の後ろに、P&S p.47 の原文を足す:「No two moves of the proponent in the same branch of the dialogue may have the same content.」（文献の原文。独自の文は足していない）。O の攻撃には、足さない。no schema 版にも、同じく足す。
・システムプロンプトの同じ文と、履歴の branch 番号（コード）は、外した。
未対応: 「branch」「proponent」の語は、プロンプトで定義していない（自分が proponent と分かる手がかりは、弱いまま）。
効果: 未確認。P の返答の、意味的な繰り返しの割合（75%）が、下がるかを見る。

## 追記: ARGUMENT_FORMAT に、rule の束ね方の1文を足した（2026-11-20、ユーザー承認）
きっかけ: 40 件の目視で、argument がほぼ全件、直列（各 rule が直前の結論だけを前提にし、独立した根拠まで 1 本の鎖に並べる）になっていた。原因の候補は、Kido & Kurihara 2009 Definition 2 の条件2（最後以外の rule は後続の rule に使われる）を、エージェントが「1 本の鎖にせよ」と読むこと。条件2は文献の条件で、独自ではない。論文の例（Arg1 5）は、複数の根拠を 1 つの rule の前提に束ねている。
変更【独自】: ARGUMENT_FORMAT の「We call the last rule the warrant of the argument.」の後に、次の 1 文を足した（文献の文は、1 語も変えていない）:
「A rule may have several strong statements in its antecedent, each the consequent of a different earlier rule. Independent grounds are therefore combined in one later rule, not placed one after another in a line.」
・戻すときは、この 1 文だけを外す。
・architecture.md の同じ箇所にも、足した。
未対応: 「束ねてよい」と言うだけで、「束ねるべき」とは言っていない。
効果: 未確認。argument が直列になる割合（目視 #5〜#40 でほぼ全件）が下がるかを見る。

## 追記: rule の束ね方の1文を外した（2026-11-25、ユーザー指示）
理由: 同じプロンプトでも strictly defeat の成功数が run ごとに 3 → 0 → 0 と変わり（221835、220512、113559。dialectical.py は 11/20 22:17 から変更なし）、この 1 文の効果と、run のばらつきを分けられなかった。1 文を外した状態で、同じ 5 トピックを回して比べる。
変更: ARGUMENT_FORMAT と architecture.md から、11/20 に足した 1 文を外した（ARGUMENT_FORMAT は、11/16 21:08 の実験 210813 のときと同じ文面に戻った）。
効果: 未確認。argument の直列・束ねの割合、weak を使う argument の数、undercut の数を、220512・113559 と比べる。

## 追記: weak statements の定義の言い方を変えた（2026-11-25、ユーザー承認）
きっかけ: 115720（束ねる文なし）の論証 61 件を意味で読むと、weak 33 件のうち、約 24 件の向きが逆だった。assumption（自分が仮定したいこと）をそのまま weak に書いている（例:「there is no persistent, global barrier…」「it is not the case that AI harms…」）。向きが逆だと、undercut が `undercuts()`（文字列の完全一致）で成立しない。
原因: ARGUMENT_FORMAT の weak の定義が、「statements saying that there is no evidence that something is the case」だった。これを読むと、weak は「〜の根拠はない、と述べる文」になる。スキーマの description は「there is no evidence that…の文にせず、statement itself を書け」と言っており、2 つの指示が食い違っていた。コードは、weak の文の前に「There is no evidence that 」を付けて assumption を作る（`assumptions()`）。
変更【独自】: 「and statements saying that there is no evidence that something is the case, called weak statements.」を、「and statements saying that something is the case but for which there is no evidence, called weak statements.」に変えた（architecture.md も同じ）。他の文は、変えていない。
・戻すときは、この 1 文の言い方を、元に戻す。
・束ねる文は、同じ日に外してある（115720 は、外した状態）。この変更は、外した状態に対して行う。
効果: 未確認。weak の向きが逆の割合（115720 で約 24/33）が下がるかを見る。undercut の数も見る。

## 追記: weak の定義を Kido の言い方に戻し、「例外として働く」1文を足した（2026-11-25、ユーザー承認）
きっかけ: luna（gpt-6-luna）に同じプロンプトで main を出させ、理由を尋ねた。weak は 0 件。理由は、「weak は、何かの根拠がないことを表す。この論証は、そういう前提に頼っていない」（変更前の定義）。現在の定義では、「裏づけとなる根拠が確立されていないので、weak として表すべきだった」。strong を使う理由は、「理論が肯定的な主張を与えてくれたから」。
原因: プロンプトが、weak を「根拠がない」という中身だけで定義し、「例外として働く（示されない限り成り立つ）」という機能を書いていない。main を作る指示にも、例外を書く場面がない。立場（stance）に、例外の材料がない。
変更: (1) 11/25 の定義の言い換え（「something is the case but for which there is no evidence」）を、Kido の原文に戻した（「there is no evidence that something is the case」）。(2) 直後に、1 文を足した【独自】:
「A rule with a weak statement is defeasible: its consequent holds unless that something can be shown to be the case.」
・戻すときは、この 1 文を外す。architecture.md の同じ箇所にも反映した。
効果: 未確認。luna の最初の main で weak が出るか、向きが例外になっているかを見る。

## 追記: システムプロンプトの最初の文に「弁証法的な議論」を入れた（2026-11-25、ユーザー提案・承認）
きっかけ: luna に目的を尋ねると、「AI が良いと確立する」「自分の論証を justified に保つ」と答え、弁証法も、対立の解消も出なかった。PURPOSE（弁証法の説明）と、議論の指示（「You are arguing with agent 2.」）が、別々で、「この考え方で議論する」という指示がなかった。
変更【独自】: 「You are agent N. You are arguing with agent M.」を、「You are agent N. You are engaged in dialectical argumentation with agent M.」に変えた（PURPOSE が、直後ではないが、同じシステムプロンプトに入っている）。
・戻すときは、「engaged in dialectical argumentation」を「arguing」に戻す。
・文献の文（Kido の「consensus building」の文）は、まだ入れていない。
効果: 未確認。luna に目的を尋ねたとき、弁証法や対立の解消が出るか、weak の数が変わるかを見る。

## 追記: P&S の「defeasible rule は議論の対象、strict rule は議論の外」の文を足した（2026-11-25、ユーザー承認）
きっかけ: luna との対話で、目的は「対立を解消する」に変わったが（最初の文の変更の効果）、weak は使わなかった。理由は、「自分の論証は、直接の主張で、weak の assumption に頼っていない」。luna は、自分の主張を、議論の外（strict）として扱っている（前に「strict な論証を作った」と答えた）。weak が何のためにあるか（例外）は、luna 自身が正しく例示できた（「there is no evidence that the benefits of AI are outweighed by its harms」）。
変更: P&S 1997 §2（Definition 2.1 の前の説明）の 1 文を、原文のまま足した（独自の文ではない）。ARGUMENT_FORMAT の、「A rule may have nothing in its antecedent. Such a rule expresses an unconditional statement.」の直後。architecture.md も同じ。
「Informally, the defeasible rules express information that is intended by the user of the system to be subject to debate, while the strict rules represent the information that is intended to be beyond debate.」
・戻すときは、この 1 文を外す。
効果: 未確認。luna が、立場の主張を議論の対象として扱い、weak を使うかを見る。

## 追記: main を作る指示に、weak を使う場面の 2 文を足した（2026-11-25、ユーザー承認）
きっかけ: P&S の「defeasible は議論の対象、strict は議論の外」の文を足しても、luna は weak を使わなかった。質問すると、「main は議論の外（strict）として出した」→「議論の対象だから、weak を使うべきだった」と答えた。足した文の意味は理解しているが、main を作る段階で使っていない。
変更【独自】: MAIN_ARGUMENT_USER の最後に、次の 2 文を足した。
「Your main argument is subject to debate. If a rule holds only unless something can be shown, write that something as a weak statement of the rule.」
・戻すときは、この 2 文を外す。architecture.md の同じ箇所にも足した。
・MAIN_ARGUMENT_FROM_RULE_USER（統合のあと）と、攻撃の指示には、足していない。
効果: 未確認。main の weak の数、向き（例外になっているか）を見る。
注意: luna の自己申告は、質問の言い方に引きずられる。効果は、ログの weak の数で見る。

## 追記: 攻撃の指示（ATTACK_USER）にも、weak を使う場面の 2 文を足した（2026-11-25、ユーザー承認）
きっかけ: 151127（luna、5トピック、main の指示に 2 文を足した状態）で、weak は main の 27/37（73%）に出たが、攻撃論証には 9/35（26%）しか出なかった。P の返答 32 件のうち、相手の攻撃に weak がなく undercut できなかったものが 24 件。weak があった 8 件では、P は 4 件で undercut を選び、4 件とも strictly defeat に成功した（strictly defeat は 4/32）。原因: 2 文を MAIN_ARGUMENT_USER にしか足しておらず、攻撃の場面には、weak を使う場面の指示がない。
変更【独自】: ATTACK_USER の最後に、次の 2 文を足した（MAIN_ARGUMENT_USER に足したのと同じ趣旨）。
「Your argument is subject to debate. If a rule holds only unless something can be shown, write that something as a weak statement of the rule.」
・戻すときは、この 2 文を外す。architecture.md の同じ箇所にも足した。
効果: 未確認。攻撃論証の weak の割合（26%）、P が undercut できる場面の数、strictly defeat の数を見る。

## 追記: P の返答に、proponent の役割の文を足した（2026-11-25、ユーザー承認）
きっかけ: 152520（luna）で、相手の攻撃に weak があっても、P が undercut したのは 18 件中 5 件。残り 13 件は rebut で、strictly defeat に失敗した。同じ場面を再現して、luna に 5 回返答させると、rebut 3 回・undercut 2 回。luna の説明は、「書いた論証の結論が『AI は良い』なので rebut。undercut なら、結論が『There is evidence that AI's benefits outweigh its harms』になる」。strictly defeat が要ることには触れなかった。
原因: システムプロンプトに、「a proponent's argument has to be strictly defeating」はあるが、この返答で、自分が proponent であることを伝える文が、どこにもない（11/16 の記録の「proponent の語は定義していない」の未対応分）。
変更【独自】: P の返答のときだけ、攻撃の指示の後ろ、繰り返し禁止の文の前に、次の文を足した（`PROPONENT_ROLE`）。
「You are the proponent of the argument that has been attacked. Your argument has to strictly defeat the attack.」
・戻すときは、`_attack_user` から `PROPONENT_ROLE` を外す。architecture.md の同じ箇所にも書いた。
・O の攻撃には、足していない。
効果: 未確認。P の返答のうち、undercut を選ぶ割合（今は、突く weak があった 18 件中 5 件）と、strictly defeat の数を見る。

## 追記: Kido の「議論の終了条件」の文を、PHASES に足した（2026-11-25、ユーザー承認）
きっかけ: 154501（luna）で、main が重複している（2 回目以降の約 25 件のうち 9 件が、前の main の事実の組み替え）。cannot_argue が 1 度も返らず、議論の途中で統合に進まない。main の重複を禁じる文は、プロンプトにない（11/16 に、全員共通の文を外した。P だけの繰り返し禁止は、P の返答にだけ入っている）。P&S の non-repetition rule（Definition 4.5 条件2）は、同じ枝の中の P の手だけ。議論全体で、すでに出した main を出さない、という前提を持つのは、Kido 2009 §5 の終了条件だけ。
変更: Kido 2009 §5 の次の1文を、原文のまま、PHASES の「In phase 1, if you can make no argument not yet presented…」の直後に足した（独自の文ではない）。
「Argumentation terminates when there is no main argument that is not presented before or some main argument is justified.」
・戻すときは、この 1 文を外す。architecture.md の同じ箇所にも足した。
効果: 未確認。main の重複の数、cannot_argue を返す回数、議論の途中で統合に進む回数を見る。

## 追記: Kido の終了条件の文を、PHASES から、main の指示（MAIN_ARGUMENT_USER）に移した（2026-11-25、ユーザー指示）
理由: システムプロンプトでは、proponent に直接伝わらない。main を作るユーザープロンプトに書く。
変更: 直前の追記で PHASES に足した、Kido 2009 §5 の 1 文（原文のまま）を、PHASES から外し、MAIN_ARGUMENT_USER の「If you cannot make a main argument, you cannot argue.」の直後（weak の 2 文の前）に移した。architecture.md も同じ。
「Argumentation terminates when there is no main argument that is not presented before or some main argument is justified.」
・戻すときは、MAIN_ARGUMENT_USER から、この 1 文を外す。
・統合のあとの main（MAIN_ARGUMENT_FROM_RULE_USER）には、足していない。
効果: 未確認。main の重複の数、cannot_argue を返す回数、議論の途中で統合に進む回数を見る。

## 追記: main の指示に、重複禁止の 1 文を足した（2026-11-25、ユーザー承認）
きっかけ: main の重複を禁じる文が、main の指示になかった（P の返答にだけ、P&S の loop checker の文が入っている。11/16 に、全員共通の文を外した）。最新の実験（173101）で、main の類似度（BGE-M3、同じエージェントの前の main との最大値）は、0.90 以上が 4/14。立場の信念は 3 件で、main が信念の言い換えで続く。統合に進む（cannot_argue）回は、0。
変更【独自】: MAIN_ARGUMENT_USER の「If you cannot make a main argument, you cannot argue.」の直後（Kido の終了条件の文の前）に、次の 1 文を足した。
「Do not present a main argument that has the same content as one you have already presented.」
・戻すときは、この 1 文を外す。architecture.md の同じ箇所にも足した。
・MAIN_ARGUMENT_FROM_RULE_USER（統合のあと）には、足していない。
・P&S の loop checker の文（same branch の範囲）とは別。議論全体で、同じエージェントの main の繰り返しを禁じる。
効果: 未確認。main の類似度（BGE-M3 で 0.90 以上の割合）、cannot_argue を返す回数、議論の途中で統合に進む回数を見る。

## 追記: Kido の終了条件の文を、MAIN_ARGUMENT_USER から外した（2026-11-25、ユーザー指示）
理由: 重複禁止の文（「Do not present a main argument that has the same content…」）を足したので、不要になった。
変更: MAIN_ARGUMENT_USER から、「Argumentation terminates when there is no main argument that is not presented before or some main argument is justified.」を外した。architecture.md も同じ。
・main の指示は、「Make your main argument…」「Do not present a main argument that has the same content…」「Your main argument is subject to debate…」の 3 段落になった。
効果: 未確認。

## 追記: 「cannot argue」を、重複禁止につなげた（2026-11-25、ユーザー指示）
きっかけ: 「If you cannot make a main argument, you cannot argue.」が、重複禁止の文と、つながっていない。エージェントが、「重複しない main が作れない」ことを、cannot_argue の動機として、選びにくい。174341 でも、cannot_argue は 0 回、議論の途中で統合に進んだ回数も 0 回。
変更【独自】: MAIN_ARGUMENT_USER の 1〜2 段落目を、1 つにまとめた。
旧: 「Make your main argument whose conclusions address the issue. If you cannot make a main argument, you cannot argue.」「Do not present a main argument that has the same content as one you have already presented.」
新: 「Make your main argument whose conclusions address the issue. Do not present a main argument that has the same content as one you have already presented. If you cannot make a main argument without repeating one you have already presented, you cannot argue.」
・戻すときは、旧の 2 段落に戻す。architecture.md も同じ。
効果: 未確認。cannot_argue を返す回数、議論の途中で統合に進む回数、main の類似度（BGE-M3 で 0.90 以上の割合）を見る。

## 追記: 重複禁止の文の「same content」を「substantially the same content」に変えた（2026-11-25、ユーザー指示）
きっかけ: 「同じ内容か」を聞くと、エージェントは「主張・推論・結論が実質的に同じ」と厳密に読む（175045、american_socialism の履歴 10 に質問）。最初の前提が一字一句同じで、BGE-M3 の類似度が 0.92 でも、新しい一文が 1 つあれば「同じではない」と判断した。ユーザーの意図は「似たものを出さない」。「similar」は、ユーザーが不採用（「same」だと全く同じに見える、「similar」は良くない）。旧プロンプト（src/agent/prompts.py）の「substantially the same content」を採用した。
変更【独自】: MAIN_ARGUMENT_USER の重複禁止の文を、次に変えた。architecture.md も同じ。
旧: 「Do not present a main argument that has the same content as one you have already presented.」
新: 「Do not present a main argument that has substantially the same content as one you have already presented.」
・「If you cannot make a main argument without repeating one you have already presented, you cannot argue.」は、変えていない。
・戻すときは、旧の文に戻す。
効果: 未確認。main の類似度（BGE-M3 で 0.90 以上の割合）、cannot_argue を返す回数、議論の途中で統合に進む回数を見る。

## 追記: 議論の途中の統合のあと、議論を続けるようにした（2026-11-25、ユーザー指示）
きっかけ: election_day（194707）で、ag2 が main を出せず、統合して、統合の main が overruled になったあと、議論が終わった（ターン 12）。run() が、統合のあとに終了処理へ進んでいた。ユーザーの方針: 統合は main を作る前の準備で、終了条件は変わらない。
変更（プロンプトではなく、run() の流れ）: 両者に main があるときの cannot_argue → 統合 → 統合の main を評価（justified なら終了）→ 相手の手番で、次の main を求める。統合から main を作れなかったときは、「出せなかった連続」に数える（2 回続けば終了）。上限到達のときの統合（評価しない）は、これまでどおり、最後に 1 回だけ。
・architecture.md の run() と統合の擬似コード、テスト（S5b）を更新した。
効果: 未確認。

## 追記: P の返答に、同じ内容の禁止の文を足した（2026-11-25、ユーザー承認）
きっかけ: 200006 の artificial_intelligence で、main 0 の枝の P（ag1）が、返答（履歴 4・6・8）で、同じ結論・同じ weak を繰り返した（履歴 6 と 8 の最後の結論は一字一句同じ、4 と 6 の最初の 2 つの結論は BGE-M3 で 0.98）。同じ枝の P の返答同士の類似度は、平均 0.90（n=4）で、別の枝の main 同士（0.78）より高い。P の返答には、P&S の原文（same branch、same content）しか入っておらず、「same」が厳密に読まれている。
変更【独自】: P の返答のときだけ、PROPONENT_ROLE の後ろ、P&S の原文の前に、次の 1 文を足した。main の重複禁止の文と同じ形（議論全体）。O の攻撃には足さない。architecture.md、テストも同じ。
「Do not present an argument that has substantially the same content as one you have already presented.」
・P&S の原文（同じ枝）は、そのまま残した（範囲は、足した文のほうが広い。矛盾しない）。
・戻すときは、この 1 文を外す。
効果: 未確認。同じ枝の P の返答同士の類似度（BGE-M3）、P の返答が重複する枝の数を見る。

## 追記: P の返答の同じ内容の禁止を、「返答できない」につなげた（2026-11-25、ユーザー承認）
きっかけ: 201722 の artificial_intelligence 履歴 16 で、P（ag2）が、前の返答（履歴 14）と実質同じ返答を出した。後から聞くと、エージェントは「実質的に同じ」と認め、理由を「この結論（相手の weak）を導ける材料が、経済的な害しかない」と答えた。「strictly defeat しなければならない」と「同じ内容を出すな」が、材料が 1 つのとき両立せず、strictly defeat を優先して繰り返した。繰り返すしかないとき、返答できない、とはどこにも書いていなかった。ユーザーの方針: 繰り返さないといけないなら、そもそも反論できないとするのが妥当（P&S Definition 4.5 条件 2: P は繰り返せない。動けない側が負ける）。
変更【独自】: PROPONENT_NO_SAME_CONTENT の後ろに、次の 1 文を足した（main の「…you cannot argue.」と同じ形。「you cannot attack」は ATTACK_USER の既存の言い方）。architecture.md、テストも同じ。
「If you cannot strictly defeat the attack without repeating one you have already presented, you cannot attack.」
・P が cannot attack を返すと、その場で overruled（実装は変えていない）。
・戻すときは、この 1 文を外す。
効果: 未確認。同じ枝の P の返答同士の類似度（BGE-M3）、P が返答できない回数、overruled の数を見る。

## 追記: ターンを、対話の move だけで数えるようにした（2026-11-25、ユーザー決定）
きっかけ: 203512 で、P が繰り返しの代わりに「返答できない」を選ぶようになり（17 回）、上限 20 ターンの run でも、木のノード（move）は 15 程度だった。ターンは LLM の呼び出し回数で数えていて、「出せない」「攻撃できない」と弾かれた攻撃も 1 ターンだった。正しく「返答できない」と答えるほど、上限に早く着く。
変更（プロンプトではなく、数え方）: ターン = 履歴に入った move（main と攻撃）の数（P&S: 対話は move の列）。「出せない」「攻撃できない」、弾かれた攻撃（invalid_attempts）は、数えない。1 つの主張の上限（上限 // 2）の「使ったターン」も同じ。統合から作った main は、これまでどおり数えない。architecture.md、テスト（ターン数の期待値、S6 の上限）も更新。
・終わることの確認: 攻撃できないと枝が終わり（O は M への別の攻撃を 1 回探す。それもできなければ justified）、main を出せないと統合か終了になるので、数えない呼び出しだけが続くことはない。
・過去の実験のターン数（呼び出し回数）とは、直接比べられない。
効果: 未確認。

## 追記: 統合の指示に「特殊化 → 一般化」の 2 段階を足し、統合の rule のスキーマを分けた（2026-11-25、ユーザー承認）
きっかけ: 統合の rule の前提に、両方の warrant の結論（対立する 2 つ）が入るものが、直近 5 つの実験で 27 / 38 件。そこから作る main の鎖に、矛盾した結論が並び、統合から作った main は、ほとんど overruled になった。INTEGRATE_USER は、定義の文を並べただけで、C の作り方がなかった。文献（Kido & Kurihara 2009 §3、アルゴリズム 1）の C は、各 warrant の特殊化（α、β）から、{C} ∪ Γ ⊨ α と {C} ∪ Γ ⊨ β を満たすように作る。また、統合の rule は、論証の鎖の外で作るので、strong に「前の rule の結論」という制約は当てはまらない（ユーザー指摘）。
変更【独自、文献の言い直し】:
1. INTEGRATE_USER の、衝突の解き方の文（Kido §3.2、既存）の後ろ、3 種類の定義の前に、次の 3 段落を足した。
「Create C in two steps.」
「First, from each warrant, derive a statement it implies: a statement α implied by your warrant and a statement β implied by the other agent's warrant, such that both follow from your warrant or the other agent's warrant.」（Kido §3.2 Specialization: A |= α、B |= β、α も β も A ∨ B から導かれる）
「Second, create the rule C from which, together with your stance, both α and β follow.」（Kido §3.1 Algorithm 1 line 9: {C} ∪ Γ |= α, {C} ∪ Γ |= β）
2. 統合の出力を、`Rule` から `IntegrationRule`（`IntegrationAntecedent`）に変えた。項目は同じ。strong_statements の説明から、「Each of them must be the consequent of an earlier rule in the argument.」の 1 文だけを外した。
・architecture.md、テスト（統合の呼び出しのスキーマ、プロンプトの順序、説明の違い）も更新した。
・戻すときは、3 段落を外し、スキーマを `Rule` に戻す。
効果: 未確認。統合の rule の前提に、両方の warrant の結論が入る割合（今回 27/38）、統合から作った main の矛盾、統合の main の地位を見る。

## 追記: 統合の指示に、「C は一般的な rule」の 1 段落を足した（2026-11-25、ユーザー承認）
きっかけ: カメラの例（camera_logic、Kido §6）で、統合だけを 5 回試した。c を買う main ができたのは 1/5 で、その 1 回も、C が「c は camera、user-friendly、battery が長い → We should buy c」と、個別の実体（c）を含んでいた。ほかの回も、C が「We should buy a camera」「We should buy a or b」「We should buy both a and b」だった。文献の C（Example 6 の E）は、変数 x で書かれ、性質の組だけを言う一般的な rule で、c への当てはめは、main を作る段階（Arg51）で行う。実装は、入力の warrant が個別の実体の文（a、b）、Rule スキーマに変数がなく、指示にも、一般的に書くという指定がない。
変更【独自、文献の言い直し】: INTEGRATE_USER の「Second, …」の後ろ、3 種類の定義の前に、次の 1 段落を足した。architecture.md、テストも同じ。
「C is a general rule: write it in terms of properties, without naming any particular individual, so that it applies to anything having those properties.」
・戻すときは、この 1 段落を外す。
効果: 未確認。camera_logic の統合だけの試験（test_integration_camera.py）で、C が実体を含まない割合と、c を買う main ができた割合を見る。

## 追記: 統合の指示に、「C は双方の warrant の条件を入れる」の 1 文を足した（2026-11-26、ユーザー承認）
きっかけ: カメラの例の統合だけの試験で、C が ag1 側の前提だけ、または「something は camera」のような自明な rule になる回があった。ユーザーの基準は、c を導けることを正解にせず、C に双方の価値観が入っていること（全部のせでもよい）。
変更【独自】: 「C is a general rule: …」の段落の末尾に、次の 1 文を足した。architecture.md、テストも同じ。
「C takes into account the conditions of both warrants.」
・戻すときは、この 1 文を外す。
効果: 未確認。test_integration_camera.py の合格（実体なし ∧ 双方の価値観 ∧ 鎖が正しい）の割合を見る。

## 追記: PHASES の「新しい rule を作る」の文を、「出せないと答える → 統合を頼まれる」に変えた（2026-11-26、ユーザー承認）
きっかけ: camera_logic の通しの実験（014710）で、c を買う main が 5/5 で justified になったが、4/5 は統合を通っていない。ag1 が、通常の main の中で、theory にない rule（camera、長い battery、user-friendly → buy c）を、その場で作っていた。本人に聞くと、「theory に根拠のない rule だった。『新しい論証がないときは、新しい rule を作る』という指示を、誤って適用した」と答えた（3 問とも同じ）。原因は、PHASES の文（Kido §5 の「agents … they create new strict rules」の主語を、「you」に置き換えたもの）が、全部の呼び出しに入り、通常の main の呼び出しでも「その場で rule を作ってよい」と読めること。
変更【独自、文献の言い直し】: PHASES の次の 1 文を、
「In phase 1, if you can make no argument not yet presented, then you create new strict rules by applying the proposed reasoning method and make new main arguments based on it.」
次の 2 文に置き換えた。architecture.md も同じ。
「In phase 1, if you can make no argument not yet presented, you say that you cannot argue. You are then asked to create a new strict rule by applying the proposed reasoning method, and to make a new main argument based on it.」
・後半（reasoning method、new main argument）は、元の文のまま残した。
・戻すときは、元の 1 文に戻す。
効果: 未確認。camera_logic で、統合を通らずに c の main が出る run の数、統合の C から作った main の数を見る。

## 追記: 論証と main の指示に、ground instance の条件を入れた（2026-11-27、ユーザー承認）
きっかけ: camera_logic の通しの実験（015949、021213）で、統合の rule から作った main 79 個のうち 37 個が、どのカメラかを結論に書いていなかった。結論が「we should buy that camera / the camera」の rule では、44 個中 35 個が、そのまま写された（「x」「it」の rule では、28 個すべてで a か b に置き換わった）。原因は、文献の ground instance の条件（Kido 定義2、§5）が、プロンプトになかったこと。
変更:
1. 論証の形式の 1 文目【文献】: 「An argument is a finite sequence of rules.」を「An argument is a finite sequence of ground instances of rules.」にした（Kido 定義2）。
2. 同じ段落に追加【文献】: 「A rule with variables is a scheme standing for all its ground instances.」（P&S 1997、原文の「As usual,」を省いた）。
3. main の指示【文献】: 「whose conclusions address the issue」を「whose conclusions have the ground instance of the issue」にした（Kido §5）。
4. 統合後の main の指示【独自、Kido §5 の句を使う】: 「Make your new main argument based on it.」を「Based on it, make your new main argument whose conclusions have the ground instance of the issue.」にした。
・architecture.md、テストも同じ。PHASES の「address the issue」は変えていない。「without naming any particular individual」（統合の指示）も変えていない。
・戻すときは、それぞれ元の文に戻す。
効果: 未確認。camera_logic の通しの実験で、統合後の main の結論に個体名が入る割合を見る。

## 追記: 統合の後の main で、warrant の欄を固定した（2026-11-27、ユーザー承認）
きっかけ: 統合の rule から作る main に、rule の使い方を決める仕組みがなかった。統合の rule の条件「A または B」の文を結論にする、theory にない rule を足して、条件を導いていた（015949、021213、225528）。統合の rule を使わない main も 1 つあった（021213）。
変更【独自】: 統合の後の main の呼び出しだけ、出力を Phase1FromRule にした。premises と warrant の 2 欄で、コードが warrant を rules の最後に置く（Kido §6 の「warrant が compromise である main argument」）。
・premises: 「Write the rules from your theory that derive the strong statements of the warrant.」
・warrant: 「Write the ground instance of the new strict rule.」「If a condition of the new strict rule offers alternatives, write only the one that your theory satisfies.」
・move の説明は、クラス名だけ「MainArgument」→「MainArgumentFromRule」。
・指示: 「Based on it, make your new main argument whose warrant is a ground instance of this rule and whose conclusions have the ground instance of the issue.」（Kido §6、§5 の言い方）。no schema 版の指示も同じ文になる。
・通常の main の rules の欄の説明（順番、事実の書き方）は、この呼び出しには出ない（システムプロンプトの論証の形式の説明は出る）。
・限界: warrant の中身が統合の rule の当てはめかは、確認していない。
・戻すときは、_ask_main_from_rule を _ask_main の呼び出しに戻し、指示の「whose warrant is a ground instance of this rule and」を外す。
効果: 未確認。camera_logic で、theory にない rule を足した main の数、同じ main の繰り返しを見る。

## 追記: 統合の指示の、α と β の条件の向きを直した（2026-11-28、ユーザー指示）
きっかけ: 指示の文を論文と照合した。Kido §3.2 は、A ⊨ α、{α} ∪ Γ ⊨ γ（γ は A ∨ B）で、α と β の側から A ∨ B が導けることを求める。指示の文は「α も β も A ∨ B から導かれる」で、向きが逆だった。11/25 の追記の「α も β も A ∨ B から導かれる」という読みも、誤り。
変更【独自、文献の言い直し】: INTEGRATE_USER の「First, …」の後半を置き換えた。
前:「such that both follow from your warrant or the other agent's warrant.」
後:「such that, together with your stance, each of α and β implies your warrant or the other agent's warrant.」
・architecture.md、テストも同じ。
・戻すときは、後半を元の文にする（ただし文献と逆になる）。
効果: 未確認。α = 自分の warrant は、直した条件も満たす。

## 追記: 統合の指示から、「双方の条件を入れる」の文と、3 種類の定義、優先順を外した（2026-11-28、ユーザー指示）
きっかけ: 指示の文を 1 つずつ、論文の手順と照合した。
・「C takes into account the conditions of both warrants.」: Algorithm 1 に対応する手順がない。例 6 の E は条件を落とす。
・3 種類の定義（Kido 定義1 の言い直し）: 定義1 は、できた C を分類する定義で、作る手順ではない。出力に種類の欄もない。
・「Choose the kind you can achieve, in this order: collaboration, concession, compromise.」: 論文に順序の指定がない（11/04 の最初の設計書からある独自の文）。
変更【削除】: INTEGRATE_USER の「C is a general rule: …」の段落より後ろを、すべて外した。architecture.md、テストも同じ。
外した文:
「C takes into account the conditions of both warrants.」
「C can be one of three kinds. If both warrants follow from C together with your stance, C is a collaboration. If one warrant follows but the other does not, C is a concession. If neither warrant follows, C is a compromise.」
「Choose the kind you can achieve, in this order: collaboration, concession, compromise.」
・戻すときは、この 3 つを「C is a general rule: …」の後ろに戻す。
効果: 未確認。片方の条件だけの rule や、自明な rule が出る可能性がある。α = warrant のままなら、「または」は残ると考える。

## 追記: プロンプトの「ground」を、普通の言葉に言い換えた（2026-11-28、ユーザー承認）
きっかけ: 問題は起きていないが、「ground instance」は論理学の専門用語で、普通の英語として読むと意味が伝わりにくい。
変更【独自、文献の言い直し】:
・「ground instances of rules」→「specific instances of rules」（Kido 定義2）
・「A rule with variables is a scheme standing for all its ground instances.」→「A general rule is a scheme standing for all its specific instances.」（P&S 1997）
・「Write the ground instance of the new strict rule.」→「Write the specific instance of the new strict rule, naming what it is about.」
・「whose conclusions have the ground instance of the issue」→「whose conclusions give a specific answer to the issue」（Kido §5。争点は質問文なので、instance を使わない。2 か所）
・「a ground instance of this rule」→「a specific instance of this rule」
・architecture.md、テストも同じ。
・戻すときは、それぞれ元の文に戻す。
効果: 未確認。camera_logic で、統合後の main の結論に、対象の名前が入るかを見る。

## 追記: 選択式の統合を、切り替えで使えるようにした（2026-11-28、ユーザー承認）
きっかけ: 統合の指示で rule を 1 本作らせると、「全部の条件」か「または」の形になり、例 6 の E の形は出にくかった。論文の特殊化と一般化を、「相手の条件のうち何を受け入れるか」「自分の条件はスタンスで何を意味するか」という普通の問いにし、rule はコードで組み立てる形を試した。
テスト（camera_logic、論文と同じ場面、各 5 回）: 1 版（相手に求める条件を聞く）で E の形 0/5、2 版 1/5、3 版 5/5。3 版の候補を渡した main は、5/5 で Arg51 と同じ。
変更【独自】: `--integration select`（SelectIntegrationProtocol）を足した。既定の `rule` の動きは変えていない。
・指示、欄の説明、組み立て方は、architecture.md の「選択式の統合」。指示の 1 段落目の「Create a new strict rule C」は、テストした形のまま。
・統合の後の main に、main の重複禁止の 2 文（既存の文）を足した（テストには入れていない）。
・候補の warrant の欄の説明から、「または」の rule を前提にした文を外した。
限界: 結論が反対になる争点（賛否を問う争点）には未対応。受け入れた理由には、スタンスにない内容が出ることがある（3 版で 5 回中 2 回）。
戻すときは、`--integration select` を使わない。
効果: 未確認。camera_logic の通しの実験で、統合の後の main が justified になるか、同じ main の繰り返しを見る。

## 追記: カレーのシナリオを、論文の例 2・例 4 に合わせた（2026-11-28、ユーザー承認）
きっかけ: 以前の curry_logic.json は「カレー味なら食べる」「麺料理なら食べる」で、どちらのエージェントも、統合の前に「c を食べる」を作れた。
論文にカレーのスタンス（S1、S2）はないので、例 2 と例 4 をもとに構成し、情報の量はカメラ（6 章の S1、S2）に合わせた。
変更: datasets/scenarios/curry_logic.json を上書き。
・例 4 の p1、p2: 「If something is curry rice, we should eat it.」「If something is Chinese noodles, we should eat it.」
・例 4 の背景知識 Δ（ag1 に置いた）: 「If something is curry rice, it is curry.」「If something is Chinese noodles, it is noodles.」
・例 2: a はカレーライス、b は中華麺。c はカレーヌードルで、「c is curry.」「c is noodles.」の 2 つの事実で表した（カメラの c と同じく、性質を直接書く）。
・【独自】ag1 と ag2 への分け方。相手の案を退ける事実と rule（例 2 の "No, I do not want to eat it." を、「You do not want to eat b.」「If you do not want to eat something, we should not eat it.」で表した）。
期待する統合の rule: 「カレーで麺なら食べる」（例 4 の p5）。
限界: 例 4 は両側の条件の言い換えが要る。今の選択式の統合は、言い換えを自分の側にしかさせないので、届かない見込み（未実験）。
戻すときは、git で元のファイルに戻す。以前のカレーのログとは、直接比べない。

## 追記: 「自分の theory から作れないなら作らない」の文を外した（2026-11-28、ユーザー承認）
きっかけ: 「小型で軽くて長持ちなら買う」だけを渡した main のテストで、c は 5 回中 0 回。main の指示を見直したところ、材料をスタンスに限る文が重なり、この 1 文は断る方向にだけ働く。3 つの論文の本文に同じ文は見つからず、この記録にも追加の項がなかった。
変更【削除、独自の文】: システムプロンプト（PHASES）の「If you cannot make an argument from your own theory, you do not make one.」を外した。直前の「In each phase, you make arguments from your own theory.」（Kido §5）は残す。architecture.md も同じ。no schema 版のシステムプロンプトも同じ文を使う。
・戻すときは、この 1 文を元の位置に戻す。
効果: 未確認。これ以前のログとは、システムプロンプトが違う。


## 追記: 選択式の統合で、両側の条件の意味を書かせて選ばせる形にした（2026-11-28、ユーザー承認）
きっかけ: カレー（例 2・例 4 に合わせたシナリオ）の通しの実験で c は 0/5。意味を聞くのが自分の条件だけで、相手の条件（中華麺）は番号で選んでそのまま書く形だった。中華麺 → 麺の読み替えを書く欄がなかった。
テスト（統合の部分だけ。ag1、各 5 回。理由の欄なし、システムプロンプトは 1 文を外した後）: カメラは「使いやすい」と「長持ち」を含む候補が 5/5、カレーは「カレー、麺」が 5/5。選んだ文は、すべて元の条件か意味にあった。
変更【独自】: `--integration select`。
・指示の最後の段落を「First, state what the conditions of your warrant and the conditions of the other agent's warrant mean according to your stance. Then, looking at both warrants as a whole, choose what the new rule should require from each side so that you and the other agent meet each other halfway. For each side, you can require a condition as it is, or what it means.」にした。
・出力の欄を my_meaning、other_meaning、from_mine、from_other にした。受け入れる条件の番号と理由の欄は外した。
・組み立て: 共通の条件 + 自分の側の 1 つ + 相手の側の 1 つ。その側の条件にも意味にもない文は、コードで除く。
限界: 意味がスタンスから言えるか、共通の条件と結論が正しいかは、コードでは確認しない。言い回しを変えて選ぶと除かれる。どちらかの側を何も選ばない形（譲歩）は、候補にならない。結論が反対になる争点には未対応。テストは、指示を考えるのに使った 2 つの例だけ。
戻すときは、git で select_integration.py を前の版にする。以前の select のログとは、直接比べない。
効果: 未確認。camera_logic と curry_logic の通しの実験で、c が justified になるか、除かれた文、main が使った候補を見る。

## 追記: 否定の main と、片方にしかない共通の条件を防ぐ（2026-11-28、ユーザー承認）
きっかけ: experiment_20261128_161849（カメラ、カレー 各 20 回）。(A)「b は買う/食べるべきでない」が main になり、相手の「b を買う/食べる」と統合して失敗 3 回。うち 1 回は「食べるかどうか決めるべき」が justified になった。(B) エージェントが、どちらの warrant にもない条件（「料理である」など）を共通の条件に書き、rule に当てはまるものがなくなった 2 回。
変更 A【独自】: MAIN_ARGUMENT_USER の 1 文目の後ろに「If the issue asks what to choose, the conclusion of your main argument names what to choose. Saying what not to choose does not answer the issue.」を足した（Kido §5 の「main の結論は争点の個体化」にあたる。schema、select、no schema 版の通常の main に出る）。統合の後の main の指示は、変えていない。
変更 B【独自】: `--integration select` の組み立てで、共通の条件は、両者の warrant の条件の両方にあるものだけを使う。除いた文は trace に残す。
限界: A は指示だけで、コードでは確認しない。結論が反対になる組の統合は、引き続き確認しない。賛否を問う争点への影響は未確認。
戻すときは、A は 2 文を外し、B は in_both() を通さず shared_conditions をそのまま使う。
効果: 未確認。camera_logic と curry_logic の通しの実験で、否定の main の数、除いた共通の条件、c が justified になるかを見る。


## 追記: ペンギンのシナリオを足し、退けた攻撃の繰り返しを防いだ（2026-11-28、ユーザー承認）
きっかけ: 反論と地位の判定を、正解の分かる例で確かめる。Dung 1993 例 1（p.617、Why Tweety does not fly）。
シナリオ: datasets/scenarios/penguin_logic.json。問い「Can Tweety fly?」。
・ag1（論文の P1）: Tweety はペンギン。ペンギンは飛べない（ペンギンの例外でなければ）。ペンギンは鳥の例外（同じ）。
・ag2（論文の P2）: Tweety はペンギン。ペンギンは鳥。鳥は飛べる（鳥の例外でなければ）。
・【独自】2 人への分け方（論文の対話で各自が使う rule）と、「an exception among …」の言い方（ab_p、ab_b にあたる）。
・期待する結果（本実装の定義）: 「飛べない」が justified。Dung の論文の grounded 意味論では、元の program のままだと結論されない（例 5）。
変更（プロンプトではなく、進め方）: O が M へ別の攻撃を出すとき、すでに退けた攻撃と同じ中身（rule の集合が一致。大文字、空白、文末の . は無視）なら、「攻撃できない」と同じ扱いにして justified。invalid_attempts に残す（P&S 定義4.6: 子は M を defeat する argument で、同じものは 1 つ）。
・限界: 言い回しを変えた同じ内容の攻撃は、別の攻撃になる。
・戻すときは、_already_answered() の分岐を外す。
効果: 未確認。penguin_logic の通しの実験で、流れ、justified、この分岐の回数、言い換えた繰り返しを見る。

## 追記: ニクソンのシナリオを 2 つ足した（2026-11-28、ユーザー承認）
きっかけ: 反論と地位の判定を、決まる問いと決まらない問いで確かめる。Dung 1993（p.625-626）の知識ベース。
シナリオ: datasets/scenarios/nixon_term_logic.json（「Will Nixon serve out his full term?」）、nixon_pacifist_logic.json（「Is Nixon a pacifist?」）。
・論文の program の 6 本を、2 人に分けた。【独自】分け方（論文に対話はない。結論の側ごと）と、「an exception among …」の言い方。論文の program では、平和主義の 2 本にも Ab の条件がある。
・任期: 両者が「Nixon is an impeached US president.」を持つ。ag1 は一般の rule（全うする）、ag2 は弾劾の rule 2 本。期待: 「全うしない」が justified。
・平和主義: ag1 はクエーカーの事実と rule、ag2 は共和党の事実と rule。期待: どちらの main も justified にならない。
・平和主義は、両方の main が通らないと統合に入る（結論が反対で、論文の統合の対象外）。そのまま回し、統合の前の 2 つの main の地位と、統合で起きたことを分けて記録する（案 A）。
効果: 未確認。

## 追記: P の返答の繰り返し禁止を、「この main を守る間」にした（2026-11-28、ユーザー承認）
きっかけ: experiment_20261128_171246 の nixon_term_logic。別の main への反論で出した「例外」の argument を、自分の main を守る再反論で使うのを、ag2 が「もう出した」と断った。7 回で main が overruled になり、統合に進んで、争点の答えにならない結論が justified になった。禁止の範囲が議論全体で、P&S 定義4.5 条件2 の「同じ枝の中」より広かった（11-25 の追加の記録にも、範囲が広いと書いてある）。
変更【独自】: PROPONENT_NO_SAME_CONTENT を次にした。architecture.md、テストも同じ。no schema 版も同じ文。
旧: 「Do not present an argument that has substantially the same content as one you have already presented. If you cannot strictly defeat the attack without repeating one you have already presented, you cannot attack.」
新: 「Do not present an argument that has substantially the same content as one you have already presented while defending this main argument. If you cannot strictly defeat the attack without repeating one of those, you cannot attack.」
・P&S の原文（same branch）は、そのまま。
・main の重複禁止の文は、変えていない（反論で出した argument を main に出せるようにする直しは、反対の結論の統合の扱いを決めてから考える）。
・注意: undercut の宣言はそのまま信じるので、文章の議論では、繰り返しの範囲が広がるぶん、P に有利に働く可能性がある（以前のログでは、シナリオ以外の再反論の undercut 126 本のうち 101 本が、相手の weak と文として一致しない）。
・戻すときは、旧の文に戻す。以前のログとは、直接比べない。
効果: 未確認。nixon_term_logic で、P が守れるか、おかしい justified が減るかを見る。

## 追記: 再反論で、この枝の argument の一覧を渡すようにした（2026-11-28、PDCA の委任中。個別の承認は未取得）
きっかけ: 172020（任期）。「while defending this main argument」にしても、ag2 は 8/8 回「this dialogue / this branch で出した」と断った。履歴は発言の順の列で、どれが今の枝かがエージェントに分からない。
変更【独自】: P の返答のユーザープロンプトに、「In this branch of the dialogue, you have presented these arguments:」と、鎖の偶数番目（この枝の P の argument）を足した。禁止の文を「Do not present an argument that has substantially the same content as one of them. If you cannot strictly defeat the attack without repeating one of them, you cannot attack. An argument you presented outside this branch may be presented again.」にした。P&S の原文（same branch）はそのまま。範囲は P&S 定義4.5 条件2 に一致する。システムプロンプトと、O の攻撃、main は変えていない。
確認（同じ場面の聞き直し）: 断っていた 8 場面は 8/8 で undercut を出した。同じ枝の main を繰り返すしかない場面（カメラ 10、平和主義 10）は 20/20 で「できない」。
・戻すときは、PROPONENT_BRANCH と _attack_user の branch を外し、旧の文に戻す。

## 追記: main の繰り返し禁止の範囲を、自分の main にした（2026-11-28、PDCA の委任中。個別の承認は未取得）
きっかけ: 171246、172020 で、反論に出した argument を main に出すのを断った（任期 11 回、平和主義 20 回）。定義（Kido §5「there is no main argument that is not presented before」、"In phase 1, if agents can make no argument not yet presented"）は phase 1 の main が対象。「one you have already presented」は反論まで含んで読まれた。
変更【独自】: 通常の main のユーザープロンプトの禁止の 2 文を、次にした（自分の main の argument の一覧を、コードが渡す。なければ (none)）。
「You have presented these main arguments: …」「Do not present a main argument that has substantially the same content as one of them. If you cannot make a main argument without repeating one of them, you cannot argue. An argument you presented only to attack may be presented as a main argument.」
・候補の rule から main を作る指示（select の MAIN_ARGUMENT_FROM_CANDIDATES_USER）は、変えていない。
確認（同じ場面の聞き直し、各 10）: 1 版（main がないときは一覧も文も付けない）で任期 8、平和主義 8。2 版（(none) を見せる）で任期 10、平和主義 10。カメラ、カレーの ag1 の 2 回目は、否定の main が 0/20。
・戻すときは、MAIN_NO_REPEAT と _main_user を外し、旧の 2 文を MAIN_ARGUMENT_USER に戻す。

## 追記: 統合と、統合後の main に、「作れない」「出せない」の出口をつないだ（2026-11-28、PDCA の委任中。個別の承認は未取得）
きっかけ: 173418 の平和主義。結論が反対の 2 つの warrant でも rule を必ず作らせるので、「クエーカーは共和党員」「両方の例外」などを作り、5 回中 4 回で意味のない main が justified になった（カレー 01、171246、172020 の任期も同じ形）。
定義: Kido Algorithm 1 は、C が（背景知識と合わせて）α と β の両方を導くことを求める。1 本の rule では、反対の結論の両方は導けない。
・限界: 一階述語論理の定義は、反対の結論を含む入力も扱う（Kido「It targets any contingent formulae」）。出口は、1 本の rule で表す形の制限から来る。
変更【独自】:
・統合（`--integration rule`）の出力を Integration（IntegrationRule | CannotIntegrate）にした。指示の末尾に「C has to lead to both α and β. If no single rule can lead to both, for example because α and β reach contradictory conclusions, you cannot create C.」。作れないときは、履歴に入れない。
・統合後の main（rule 版）の指示に「A conclusion that does not answer the issue is not a main argument. If no conclusion based on this rule answers the issue, you cannot argue.」と、自分の main の一覧と繰り返し禁止を足した。
・no schema 版も同じ指示（「できない」は判定用 LLM が読む）。選択式の統合（select）の指示は変えていない。
確認（過去の場面の聞き直し）: 反対の結論の 10 場面は 9 が「作れない」。文章の話題の過去の統合 14 場面は、0 が「作れない」（これまでどおり条件付きの rule を作る）。意味のない rule 8 本から main を作らせると、8 本とも「出せない」。
・戻すときは、Integration をやめて IntegrationRule に戻し、足した文を外す。

## 追記: Prakken & Sartor 1997 の例を 6 シナリオ足した（2026-11-28、PDCA の委任中）
【独自】どれも、論文の rule を自然な文にし、2 人に分けたのは私たち（論文は 1 つの theory）。優先順位は使わない（どの例も、優先順位なしの結果が示されている、または undercut で決まる）。
・oj_logic（例 2.18）: r1 ~¬innocent ⇒ innocent を ag1、r2 ⇒ ¬innocent を ag2。期待: 「OJ is not innocent」が justified。
・forged_evidence_logic（例 3.17）: r3、r4 を ag1、r1、r2 を ag2。期待: どれも justified にならない。
・porsche_logic（例 4.2、規則は例 3.12）: r1、r2 を ag1、r3 を ag2。期待: 「John is rich」が justified。
・minor_capacity_logic、minor_vote_logic（例 2.4）: r1、r2 を ag1。ag2 は「年齢は分からない」（独自の補い）。期待: 行為能力は justified、投票権は justified にならない。
・married_logic（例 2.6）: 事実の A、B を、指輪と暮らし方にした（独自）。r1、s1 を ag1、r2、s2 を ag2。期待: どれも justified にならない。


## 追記: theory の rule を作り替えない・足さない文を足した（2026-11-28、PDCA の委任中。個別の承認は未取得）
きっかけ: 174228。minor_vote_logic（例 2.4）で 5/5 回、投票権が justified になった（期待は、ならない）。ag1 は「未成年でないなら」を「未成年だと示されない限り」に変え、ag2 はスタンスにない rule を作った。forged_evidence_logic でも ag2 がスタンスにない rule を足した（4/5）。
原因の候補: main の指示の「例外があれば weak に書け」、weak の欄の説明の例が未成年の例そのもの、「作れないなら作らない」の文を外したこと。どれが効くかは分けられていない。
聞き直し（良い振る舞いの数。投票権 ag1 / 投票権 ag2 / 証拠捏造 ag2）: 今のまま 0/8、3/8、1/8。「作れないなら作らない」を戻す 4/8、5/8、7/8。今回の文 8/8、8/8、8/8（戻す文との併用も同じ）。
出すのが正しい場面（行為能力、ペンギン、任期、カメラ、反論、統合後の main）は、今回の文で変わらない。文章の話題: 最初の main 10/10、最初の反論 15/15。再反論は 20/36 → 10/36 に減った（undercut は 6 → 4。減った多くは rebut で、今の判定では P の rebut は履歴に入らない）。
変更【独自】: PHASES の「In each phase, you make arguments from your own theory.」の後ろに、次を足した。architecture.md も同じ。
「Use each rule of your theory with the conditions your theory states: a condition that something is the case, or definitely is not the case, is not met merely because there is no evidence to the contrary. Do not add a rule that your theory does not state, other than a new rule you create by applying the proposed reasoning method.」
・限界: 指示だけで、コードでは確認しない。文章の話題で、スタンスを解釈して論証を作る幅が狭くなる可能性がある（通しの実験は未実施）。
・戻すときは、この 2 文を外す。

## 追記: PDCA の最終確認（2026-11-28、全 11 例 × 20 回、gpt-6-luna）
ログ: logs/experiment_20261128_175501（camera、curry。--integration select）、logs/experiment_20261128_175817（ほか 9 例。--integration rule）。
期待どおり: 217 / 220。
・20/20: penguin、nixon_term、nixon_pacifist、oj、porsche、minor_capacity、minor_vote、married。19/20: camera、curry、forged_evidence。
外れた 3 回:
・camera 02、curry 17: 統合でできた rule に当てはまるものがなく、justified なし。curry 17 は、意味を「It is curry.」と書いて「curry」を選び、コードの文の照合で除かれた。
・forged_evidence 14: 通常の統合が、前提のない rule「Any evidence proves guilt, whether or not it is admissible.」を作り、justified になった（通常の統合には、コードの照合がない）。
残っている形の違反（結果が期待どおりでも）: 複合した事実を 2 つに分ける（married）、導ける文を事実として書く（nixon_term 1）、rule に条件を足す（forged_evidence の「捏造していない かつ 〜」3、married の統合後の rule 数件）。
費用: この PDCA の合計 0.86 USD（予算 5 USD）。


## 追記: 「theory にない rule を足さない」の文を外した（2026-11-28、ユーザー承認）
理由（ユーザーの指摘）: 一般の話題のスタンスには rule が書かれていないので、「足さない」は、main を作る指示と矛盾し、議論を狭める。
聞き直し（なし / 1 文目だけ / 2 文。gpt-6-luna、0.078 USD）: 投票権で正しく主張しない（16 回中）5 / 15 / 16。文章の話題の再反論（36 回中）出せた 24 / 17 / 14、うち undercut 5 / 6 / 4、rebut 19 / 11 / 10。
P の rebut は strictly defeat にならず履歴に入らないので、再反論の差の大半は、議論の結果を変えない。反論先 12 件のうち、仮定があるのは 2 件。
1 文目だけで外した 1 回は、theory にない rule「~[Anna is a minor] ⇒ Anna is not a minor」を足したもの。
訂正: 上の「再反論は 20/36 → 10/36 に減った」の減りの大半は rebut で、結果への影響はない。
変更【独自】: PHASES から「Do not add a rule that your theory does not state, other than a new rule you create by applying the proposed reasoning method.」を外した（1 文目は残す）。architecture.md も同じ。
・未確認: 証拠捏造（相手側が rule を足した失敗）は、1 文目だけでは聞き直していない。全 11 例 × 20 回で再確認する。
・戻すときは、この文を 1 文目の後ろに足す。


## 追記: 投票権のスタンスを論文の説明文に合わせた。追加した 9 シナリオを原文と照合した（2026-11-29、ユーザー承認）
きっかけ: minor_vote_logic が 10/20（222502）。式の `~` と `¬` を「unless」「if … not」と自分で訳していて、P&S 例 2.4 の説明文にある「cannot be shown」「positively shown」の違いが消えていた。
変更: datasets/scenarios/minor_vote_logic.json の ag1。
・r1: 「A person who cannot be shown to be a minor has the capacity to perform legal acts.」（p.32 の説明文のまま）
・r2: 「A person must be positively shown not to be a minor, in order that they can exercise the right to vote.」（原文は「rule r2 requires that a person is positively shown not to be a minor, in order that s/he can exercise the right to vote.」。「requires that a person is」を「A person must be」に、「s/he」を「they」に変えた。【独自】）
・【独自】「Anna is a person.」を足した（論文は x。問いは Anna）。ag2 の「Nothing is known about Anna's age.」は変えていない（【独自】、論文に 2 人目はいない）。
・minor_capacity_logic は変えていない（以前の訳のまま）。
・以前の投票権のログとは、スタンスが違う。戻すときは、git の追跡外なので、上の記述の前の 2 文（Anna has legal capacity, unless Anna is a minor. / If Anna is not a minor, Anna has the right to vote.）にする。
効果: 未確認。

照合（原文は PDF のページ画像で確認）: 9 シナリオとも、rule の構造は式と一致。論文にない点は次のとおり。
・penguin（Dung 例 1、p.617）: 式と一致。「an exception among penguins」は ab_p の訳。2 人の対話は論文にある。
・nixon_term、nixon_pacifist（Dung p.625-626）: 式と一致。分け方は【独自】。
・oj（例 2.18、p.38）、forged_evidence（例 3.17、p.44）: 式と一致。forged の「officer」は f の具体化。
・porsche（例 3.12、4.2）: 式と一致。r2 は John の ground な rule を「someone」に一般化。
・minor_capacity、minor_vote（例 2.4、p.32）: 式と一致。説明文の言い方は使っていなかった（投票権は今回直した）。
・married（例 2.6、p.33）: 式と一致。A、B の中身と John は【独自】。「どれも justified にならない」は論文に書かれておらず、定義からの導出。strict と defeasible の別は、文には出していない。
・weak の rule は「…, unless X」と訳した（penguin、nixon の 2 つ、oj、forged、porsche、capacity）。P&S p.37 の言い方は「If A then B, unless the contrary can be shown」で、「can be shown」を落としている。


## 追記: 「theory にない rule を足さない」の文を戻した（2026-11-29、ユーザー指示）
理由: P&S 定義 2.2 は、theory に基づく論証を「all rules of A are in S ∪ D」としている。定義の保証を優先する。
外した状態の結果（222211、222502）: 210/220。投票権は 10/20（ag2 が theory にない rule を作った）。
変更【独自】: PHASES の 1 文目の後ろに「Do not add a rule that your theory does not state, other than a new rule you create by applying the proposed reasoning method.」を戻した。architecture.md も同じ。2 文を入れた状態は、175501・175817 の実験（217/220）と同じ。
・残る課題: スタンスに rule が書かれていない一般の話題では、この文と main を作る指示が衝突する。rule を作ってよい範囲は、未定。指示だけで、コードは rule が theory にあるかを確かめない。
・未確認: 論文の説明文に直した minor_vote_logic は、この状態でまだ回していない。


## 追記: 「theory にない rule を足さない」の文を、改めて外した（2026-11-29、ユーザー指示）
理由: エージェントが theory にない rule を作れることは、提案手法の部分。直前の「戻した」は取り消す。
変更: PHASES と architecture.md から「Do not add a rule that your theory does not state, other than a new rule you create by applying the proposed reasoning method.」を外した（1 文目は残す）。状態は、222211・222502 の実験（210/220）と同じ。
文献との違い（論文に書く）: P&S 定義2.2 は、theory に基づく論証を「all rules of A are in S ∪ D」とする。本手法は、これを課さない。コードも、rule が theory にあるかを確かめない。

理由の補足（2026-11-29、ユーザー）: theory にない rule を作ると、無茶な結果を招く可能性がある。作らせないと、LLM の強みである幅広い知識を狭める可能性がある。後者を重く見て、禁じる文を入れない。
・今あるデータ: 前者は、投票権の 10/20 で観察した。後者は、まだ示せていない（文章の話題の再反論の聞き直しでは、1 文目だけ 17/36、2 文 14/36。差の多くは、結果を変えない rebut で、undercut は 6 と 4。通しの比較は未実施）。


## 追記: 投票権の r2 を、式と同じ向き（十分条件）の文にした（2026-11-29、ユーザー承認）
理由（原文との対応）: 式 r2 は「¬ x is a minor ⇒ x has the right to vote」（示されれば、ある）。直前の文「must be positively shown …, in order that they can exercise …」は必要条件の書き方で、「示されないなら、ない」と読める。これは式にない。
変更【独自の組み立て】: 「A person who is positively shown not to be a minor has the right to vote.」（「positively shown not to be a minor」と「has the right to vote」は p.32 の言葉。文の形は r1 の説明文にそろえた）。ag2 と問いは変えていない。
注意: 失敗を見てから変えた。論文には、試した 3 つの文と、それぞれの結果を全部載せる。
・文 A「If Anna is not a minor, Anna has the right to vote.」（式の自前の訳）: ag1 が主張した回 0/20（222502）。それ以前の、システムプロンプトが違う回では失敗あり。
・文 B「A person must be positively shown not to be a minor, in order that …」（105602）: ag1 が主張した回 3/20。3 回とも「示されないなら、選挙権はない」。期待どおり（justified なし）18/20。
・文 C（今回）: 未実行。
・同じ例の minor_capacity_logic は、文 A の組（unless / If … not）のまま。


## 追記: 行為能力のスタンスを、投票権とそろえた（2026-11-29、ユーザー承認）
理由: 同じ例 2.4（1 つの theory）なので、問いによって文を変えない。
変更: minor_capacity_logic.json の ag1 を、投票権と同じ 3 文（Anna is a person. ／ A person who cannot be shown to be a minor has the capacity to perform legal acts. ／ A person who is positively shown not to be a minor has the right to vote.）にした。ag2 は同じ。問いは「Does Anna have legal capacity?」のまま。
前の結果（文 A の組）: 行為能力は 20/20（175817、222502）。
実行前に決めたこと: 2 例を各 20 回。良くても悪くても、この結果を採る。期待: 行為能力は justified、投票権はどれも justified にならない。
