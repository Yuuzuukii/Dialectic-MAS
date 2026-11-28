# 統合の検討メモ（2026-11-28 時点）

区分: 【論文】本文で確認したこと / 【計算】スクリプトで計算したこと / 【読み】本文にはない解釈 / 【案】未実装の設計案

## 1. 結論の要点

- 相手の条件を取り入れる理由は、Kido & Kurihara にはない。「長持ちは使いやすさに役立つ」のような結びつきは、**この研究で足す説明**として書く。
- 論文に書く文の案:
  > 元の手法は、相手の条件を取り入れる理由を問わない。本手法では、エージェントが、その条件を自分の目的と結びつけて受け入れる。
  > 手法は rule の候補を定め、議論の規則は使える候補を絞る。どれを選ぶかは定めておらず、本手法ではエージェントが選ぶ。

## 2. Kido & Kurihara 2009 で確認したこと

### 手順と個数
- 【論文】Algorithm 1 (p.233) の返り値は**集合**。「The output is a set by first-order formulae C」。9 行目は ⊆ なので、個数の指定はない。
- 【論文】Algorithm 4 (p.235) は、D の 1 組 (D1, D2) に対して C を 1 つ返す。
- 【論文】複数の C から 1 つを選ぶ手順は、Algorithm 1 にも 6 章にもない。
- 【読み】6 章の「create new strict rules … based on it」は、個数の根拠にならない（rules の複数は主語 agents で説明でき、it は単数の reasoning method を指すと読める）。

### D の作り方
- 【論文】Algorithm 3 (p.235): ρ^i (i ≤ n) の候補のうち、{α} ∪ Δ |= A ∨ B を満たすものを全部集める。ρ は Algorithm 2（ρL + 背景知識との導出）。
- 【論文】ρL は Nienhuys-Cheng & de Wolf の定義 17.14 (p.305-306、papers/chap-17.pdf)。関数の代入、定数の代入、変数の同一化、**言語のどの述語でも**リテラルを追加。完全（定理 17.15）なので、ρL は候補を絞らない。
- 【論文】例 6: D1 は battery(x, long) を追加（n = 3）、D2 は userFriendly(x) を追加（n = 2）。その組を選んだ理由は書かれていない。
- 【読み】4 行目は「同じ x についての節」と読むと例が通る。相手と背景知識に関係のない条件（防水など）を落とす。相手の条件を取り入れることは求めない（α = A も通る）。
- 【読み】例 6 は、例 1 の対話（使いやすくて長持ちの c）を再現する組を、説明のために示したように見える。

### 計算（例 6 の入力）
- 【計算】D1: 意味の違うもの 23 通り / D2: 11 通り / C: 193 通り。E はその 1 つ（E になる組は 1 組）。
- 【計算】agent 1 の theory で main を作れる C は 63 通り。x だけを述べるものに限っても 6 通り（この限定は、こちらの基準）。
- 前提: 述語と定数は C1、C2、B に出るものだけ。4 行目は「同じ x」の読み。
- スクリプト（一時フォルダ。消える可能性がある）:
  /private/tmp/claude-501/-Users-yuzuki-Documents-Desktop-items-Dialect-MAS/382fc1bb-df4b-40a2-bda4-bdf790249e62/scratchpad/alg3.py
  /private/tmp/claude-501/-Users-yuzuki-Documents-Desktop-items-Dialect-MAS/7d54c16e-b971-4966-b574-e93b757fc8f3/scratchpad/alg3_theory.py

### その他
- 【論文】譲る理由と度合いは扱わない (p.232): 「the reason and the degree of yielding depend strongly on such factors. Therefore, they are not reflected in the following algorithm.」
- 【論文】背景知識は Γ（A とも B とも矛盾しない式の集合）。例 6 では「compact ∧ light → userFriendly」の 1 本だけ。「スタンス全体」は実装側の決め方。
- 【論文】一般化は最小の一般化 (§3.2 least upper bound、Algorithm 4)。**今の統合の指示には「最小」の条件がない。**
- 【論文】一階述語論理では A ∧ B（「A または B なら」の rule）になる。節（条件を「かつ」で並べる 1 本）に限ると、共通部分への一般化になる。LLM の「または」は、特殊化せずに A ∧ B を作った形。
- 【論文】定義 6、7（共通の主張を持つ）は他研究の定義で、論文は自分の定義と対比している。

## 3. 設計案【案】（未決・未実装）

1. エージェントに両方の warrant を見せ、判断を 2 つだけさせる。
   - p: 相手の strong から、受け入れるものを 1 つ選ぶ（番号で）
   - q: 自分の条件の 1 つ、または背景知識からそれについて言えること
2. C はコードが組み立てる: 共通の条件 + p + q。α、β も記録でき、定義が構造で守られる。
3. 受け入れられるものが複数あれば、まとめずに別々の候補にする（すべての組）。
4. main を作る段階で、自分の theory で当てはめられる候補を 1 つ選んで warrant にする。
5. 受け入れの根拠（相手の条件が、自分の目的にどう役立つか）を書かせて記録する。

決めること・注意:
- 条件は、a / b などの名前を使わない形で書かせる必要がある。
- ag1 の theory には目的が書かれていない（推し量るか、スタンスに書くか）。
- LLM はもっともらしい理由を作れるので、根拠は受け入れを絞る仕組みとしては弱い。
- 論題が文章のとき、共通の条件の判定には LLM の判断が要る可能性がある。
- 候補が増えるので上限を決める場合は、論文にない決め。
- 統合後の main の指示に、重複禁止の文がない。

## 4. 利益に基づく交渉（受け入れの根拠の先行研究）

Rahwan, Sonenberg, Dignum, "Towards Interest-Based Negotiation", AAMAS 2003, pp.773-780
（http://jmvidal.cse.sc.edu/library/rahwan03a.pdf の本文を確認）

- 目的の支え（定義 3）: 上位の目的、信念、下位の目的。
- instrumental (p.776): 目的の達成が、上位の目的の達成に役立つ。
- 別の手段が示されると、元の目的を捨てることがある。比べ方は定義しない (p.777): 「The details of such mechanism are outside the scope of our discussion, so we view it as a black box.」効用の最大化は仮定する。
- ACCEPT(g) (p.779) には、受け入れの条件がない。
- この研究との違い: あちらは目的と手段の関係が最初から知識にある。こちらはエージェントがその場で作る。
- 未確認: 2009 年の "A formal analysis of interest-based negotiation" と AAAI-07 の論文は本文を取得できていない。
- 関連: Bench-Capon 2003（価値に基づく議論）は検索で書誌を確認しただけ。

## 5. 実装の現状（未コミット）

- 統合後の main は premises と warrant の 2 欄（Phase1FromRule）。論文の rule を渡すと 5/5 で Arg51 と同じ main（言い換え前の文で確認）。
- プロンプトの「ground instance」を「specific instance」「give a specific answer to」に言い換え。
- 統合の指示: α、β の向きを修正。「双方の条件を考慮」の文、3 種類の定義、優先順を削除。出力は C の 1 本だけ。
- 上の変更後の統合テスト（5 回）: 「全部の条件」4、「または」1。main を作れたのは 1 回（a。最初の main と同じ中身）。
- 経緯は docs/assumption_pdca_log.md。
