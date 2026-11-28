"""議論ログ（topic × method × run）を 1 枚の HTML で切り替えながら見られるネットワークビューアにする.

- タブ: topic → method、ボタン: run（複数回実行）
- schema / no_schema: target_id（どの論証を攻撃したか）で親子をつないだ木構造
  （根 = main、子 = それを攻撃/反論した論証。実線 rebut / 破線 undercut、枠色は status）
- free_debate / mad / mad_synthesis: 明示的な辺が無いため、発話順の応答関係（直前の相手発話への返答）を
  グレーの点線で描く。※順序からの推定であり、ログ上の関係ではない。
- Stats の行: 手法のボタンを押すと、その手法の、run ごとの統計量（木の深さと幅、main と統合の回数）と、平均・全体の表
  （schema / no_schema のみ。数え方は experiments/eval/runners/dialogue_stats.py）
- 矢印キー: ↑ ↓ で行（Turns / Topic / Method / Run / Stats）を移り、← → でその行のボタンを切り替える（最初は Run の行）

Usage:
    python -m experiments.eval.plots.plot_argument_network [LOG_ROOT] [-o OUT.html]

LOG_ROOT が実験フォルダ（logs/experiment_<日時>、turns<N>/raw_dialogue を持つ）なら、
設定ターン数のタブを足して 1 枚にまとめ、実験フォルダ直下に argument_network.html を出す。
あわせて、統計量のファイル（turns<N>/eval_result/dialogue_stats/）も保存する。
LOG_ROOT が単一の raw_dialogue なら、従来どおりその 1 設定だけを出す。
"""

# ruff: noqa: T201
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

from experiments.eval.runners.dialogue_stats import run_stats, stats_table, write_stats

DEFAULT_ROOT = Path("logs/experiment_20260916_020350/raw_dialogue")
DEFAULT_OUT = Path("logs/experiment_20260916_020350/eval_result/dialogue_tree/argument_network.html")
METHODS = ["schema", "no_schema", "free_debate", "mad", "mad_synthesis"]
EDGE_METHODS = {"schema", "no_schema"}
TREE_DX, TREE_DY = 170, 140
AGENT_COLORS = {"AG1": "#1f77b4", "AG2": "#d62728"}
STATUS_BORDER = {
    "justified": "#2ca02c",
    "defensible": "#e6b800",
    "overruled": "#888888",
}
FILE_RE = re.compile(
    r"^(?:(\d+)_)?(schema|no_schema|free_debate|mad_synthesis|mad)_\d{8}_\d{6}_\d+\.json$"
)

ATTEMPT_LABELS = {
    "no_attack": "攻撃なし",
    "no_counter": "反論なし",
}

METRIC_KEYS = [
    "total_dialogue_turns",
    "attack_turn_count",
    "main_argument_count",
    "justified_proven_count",
    "justified_by_budget_count",
    "overruled_count",
    "defensible_count",
    "total_cost_usd",
]

HTML = """<!doctype html>
<html lang="ja"><head><meta charset="utf-8"><title>Argument Network Viewer</title>
<script src="https://cdnjs.cloudflare.com/ajax/libs/cytoscape/3.30.2/cytoscape.min.js"></script>
<style>
:root{--bd:#d0d0d0;--bg:#fff;--fg:#222;--acc:#2563eb;--mut:#f3f4f6}
@media (prefers-color-scheme:dark){:root{--bd:#444;--bg:#16181d;--fg:#e6e6e6;--acc:#60a5fa;--mut:#23262d}}
*{box-sizing:border-box}
body{margin:0;height:100vh;display:flex;flex-direction:column;font:14px/1.5 system-ui,sans-serif;background:var(--bg);color:var(--fg)}
.tabs{display:flex;flex-wrap:wrap;gap:4px;padding:6px 10px;border-bottom:1px solid var(--bd);align-items:center}
.tabs b{font-size:12px;color:#888;margin-right:4px;min-width:52px}
.tabs.act b{color:var(--acc);text-decoration:underline}
.tabs .hint{margin-left:auto;font-size:11px;color:#888}
button{font:inherit;color:inherit;background:var(--mut);border:1px solid var(--bd);border-radius:6px;padding:3px 10px;cursor:pointer}
button.on{background:var(--acc);border-color:var(--acc);color:#fff}
main{flex:1;display:flex;min-height:0}
#cy{flex:1;min-width:0}
#side{width:400px;border-left:1px solid var(--bd);padding:12px;overflow:auto;font-size:13px}
#side h3{margin:0 0 6px;font-size:15px}
pre{white-space:pre-wrap;word-break:break-word;background:var(--mut);padding:8px;border-radius:6px;margin:6px 0}
.lg span{margin-right:12px;white-space:nowrap}
details{margin:6px 0}
[hidden]{display:none!important}
#table{flex:1;overflow:auto;padding:12px}
table.st{border-collapse:collapse;font-variant-numeric:tabular-nums;font-size:13px}
.st th,.st td{border:1px solid var(--bd);padding:3px 10px;text-align:right;white-space:nowrap}
.st th{background:var(--mut);text-align:center}
.st tr.sum td{background:var(--mut);font-weight:600}
.st tr.sum.first td{border-top:3px double var(--fg)}
</style></head><body>
<div class="tabs" id="turns"><b>Turns</b></div>
<div class="tabs" id="topics"><b>Topic</b></div>
<div class="tabs" id="methods"><b>Method</b></div>
<div class="tabs" id="runs"><b>Run</b></div>
<div class="tabs" id="stats"><b>Stats</b></div>
<main><div id="table" hidden></div><div id="cy"></div><div id="side">
<h3 id="q"></h3>
<div class="lg"><span style="color:#1f77b4">■ AG1</span><span style="color:#d62728">■ AG2</span>
<span>□ main　○ その他</span></div>
<div id="legend2" class="lg"></div>
<div id="meta"></div>
<h4>選択中のノード</h4><pre id="detail">ノードをクリック</pre>
</div></main>
<script>
const DATA = __DATA__;
const METHODS = __METHODS__;
const STATS = __STATS__;
const st = {turns:null, topic:null, method:null, run:0, view:'graph', row:'runs'};
const D = ()=>DATA[st.turns];
const cy = cytoscape({container:document.getElementById('cy'), wheelSensitivity:0.3,
 style:[
  {selector:'node',style:{label:'data(label)','text-wrap':'wrap','text-max-width':150,'font-size':10,
    'color':getComputedStyle(document.body).color,'background-color':'data(color)',shape:'data(shape)',
    width:34,height:34,'text-valign':'bottom','text-margin-y':4,'border-width':'data(bw)','border-color':'data(bc)'}},
  {selector:'edge',style:{'curve-style':'bezier','target-arrow-shape':'triangle',width:2,'line-color':'#666',
    'target-arrow-color':'#666','line-style':'data(ls)',label:'data(label)','font-size':9,'text-wrap':'wrap',
    'text-max-width':140,'text-rotation':'autorotate','color':getComputedStyle(document.body).color,
    'text-background-color':getComputedStyle(document.body).backgroundColor,'text-background-opacity':0.85,
    'text-background-padding':2}},
  {selector:'edge[inferred]',style:{'line-color':'#aaa','target-arrow-color':'#aaa',width:1.5}},
  {selector:'node.note',style:{shape:'round-rectangle','background-color':'#fff7d6','background-opacity':1,width:'label',
    height:'label',padding:6,'border-width':1,'border-color':'#e6b800','color':'#333','font-size':11,
    'text-valign':'center','text-margin-y':0,'text-wrap':'wrap','text-max-width':320}},
  {selector:'node.integrated',style:{shape:'round-rectangle','background-color':'#ffd43b','background-opacity':1,width:'label',
    height:'label',padding:6,'border-width':2,'border-color':'#e6b800','color':'#333','font-size':11,
    'text-valign':'center','text-margin-y':0,'text-wrap':'wrap','text-max-width':260}},
  {selector:'node.integrated.at-limit',style:{'background-color':'#d0bfff','border-color':'#7048e8'}},
  {selector:'node.rejected',style:{'border-width':3,'border-style':'dotted','border-color':'#333','background-opacity':0.45}},
  {selector:'node.invalid',style:{'border-width':3,'border-style':'dashed','border-color':'#d62728','background-opacity':0.3,'font-size':9}},
  {selector:'node.discarded',style:{shape:'round-rectangle','background-color':'#f2f2f2','background-opacity':1,width:'label',
    height:'label',padding:6,'border-width':2,'border-style':'dotted','border-color':'#777','color':'#555','font-size':10,
    'text-valign':'center','text-margin-y':0,'text-wrap':'wrap','text-max-width':260}},
  {selector:':selected',style:{'overlay-color':'#2563eb','overlay-opacity':0.25}},
 ]});
cy.on('tap','node,edge',e=>{document.getElementById('detail').textContent=e.target.data('detail')||'';});

function btn(parent,label,on,fn){const b=document.createElement('button');b.textContent=label;
  if(on)b.className='on';b.onclick=()=>{st.row=parent.id;fn();};parent.appendChild(b);}
function fit(){ // 切り替え後も、できるだけ同じ topic / method / run 番号を保つ
  const d=D();
  if(!d[st.topic])st.topic=Object.keys(d)[0];
  if(!d[st.topic][st.method])st.method=METHODS.find(m=>d[st.topic][m]);
  const i=d[st.topic][st.method].findIndex(r=>r.run===st.runNo);
  st.run=i>=0?i:0;
  if(st.view==='table'&&!STATS[st.turns][st.topic][st.method]){
    const m=statsMethods()[0];
    if(m)st.method=m;else st.view='graph';
  }
}
function statsMethods(){return METHODS.filter(m=>STATS[st.turns][st.topic][m]);}
function renderTabs(){
  const U=document.getElementById('turns'),T=document.getElementById('topics'),
        M=document.getElementById('methods'),R=document.getElementById('runs'),
        S=document.getElementById('stats');
  for(const el of [U,T,M,R,S]){while(el.children.length>1)el.removeChild(el.lastChild);}
  const keys=Object.keys(DATA);
  U.style.display=(keys.length===1&&keys[0]==='')?'none':'';
  keys.forEach(k=>btn(U,k,k===st.turns,()=>{st.turns=k;fit();show();}));
  const d=D();
  Object.keys(d).forEach(t=>btn(T,t,t===st.topic,()=>{st.topic=t;
    if(!d[t][st.method])st.method=METHODS.find(m=>d[t][m]);fit();show();}));
  METHODS.filter(m=>d[st.topic][m]).forEach(m=>btn(M,m,st.view==='graph'&&m===st.method,
    ()=>{st.method=m;st.view='graph';fit();show();}));
  d[st.topic][st.method].forEach((r,i)=>btn(R,'#'+r.run,st.view==='graph'&&i===st.run,
    ()=>{st.run=i;st.view='graph';show();}));
  statsMethods().forEach(m=>btn(S,m,st.view==='table'&&m===st.method,
    ()=>{st.method=m;st.view='table';fit();show();}));
  const hint=document.createElement('span');hint.className='hint';
  hint.textContent='↑↓ 行を移る ／ ←→ 切り替え';S.appendChild(hint);
  for(const el of [U,T,M,R,S])el.classList.toggle('act',el.id===st.row);
}
function renderTable(){
  const el=document.getElementById('table'), t=STATS[st.turns][st.topic][st.method];
  const title='<h3>'+st.topic+' / '+st.method+'</h3>';
  const sub=['平均','分散','最小','最大'];
  const head='<tr><th rowspan="2">run</th><th rowspan="2">木の数</th><th colspan="4">深さ</th><th colspan="4">幅</th>'
    +'<th colspan="2">main の回数</th><th colspan="2">統合の回数</th></tr><tr>'
    +[...sub,...sub,'ag1','ag2','ag1','ag2'].map(h=>'<th>'+h+'</th>').join('')+'</tr>';
  const row=(r,cls)=>'<tr class="'+cls+'"><td>'+r.label+'</td>'+(r.cells
    ?r.cells.map(c=>'<td>'+c+'</td>').join(''):'<td colspan="13">対象外（エラーで終了、または history がない）</td>')+'</tr>';
  el.innerHTML=title+'<table class="st"><thead>'+head+'</thead><tbody>'
    +t.rows.map(r=>row(r,'')).join('')+t.summary.map((r,i)=>row(r,i?'sum':'sum first')).join('')+'</tbody></table>'
    +'<p>深さ: main から下に続く攻撃の連鎖のうち、最長のものの攻撃の数 ／ 幅: main への直接の反論の数 ／ 分散: 不偏分散<br>'
    +'平均: 上の run の値を、列ごとに平均 ／ 全体: 全部の木をまとめた値（木の数と回数は合計）</p>';
}
function show(){
  renderTabs();
  const r=D()[st.topic][st.method][st.run];
  st.runNo=r.run;
  const table=st.view==='table';
  document.getElementById('table').hidden=!table;
  document.getElementById('cy').hidden=table;
  document.getElementById('side').hidden=table;
  if(table){renderTable();return;}
  document.getElementById('q').textContent=r.question;
  document.getElementById('legend2').textContent=r.lane
    ?'点線: 発話順からの推定（直前の相手発話への応答）'
    :'木構造: 上 = 攻撃された論証、下 = それを攻撃/反論した論証（矢印は攻撃の向き）。実線 rebut / 破線 undercut ／ 枠 緑=justified 黄=defensible 灰=overruled ／ 赤い破線の枠 = 履歴に入らなかった無効な試行（defeat / strictly defeat になっていない） ／ 四角 黄=議論の途中の統合 紫=ターン上限のあとの統合（統合で新しくできた rule。そこから作った main へ点線）';
  document.getElementById('meta').innerHTML=r.meta;
  document.getElementById('detail').textContent='ノードをクリック';
  cy.resize(); cy.elements().remove(); cy.add(r.elements);
  cy.layout({name:'preset',fit:true,padding:40}).run();
}
document.addEventListener('keydown',e=>{
  const dir={ArrowLeft:-1,ArrowRight:1,ArrowUp:-1,ArrowDown:1}[e.key];
  if(!dir||e.altKey||e.ctrlKey||e.metaKey||e.shiftKey)return;
  e.preventDefault();
  const rows=[...document.querySelectorAll('.tabs')].filter(el=>el.style.display!=='none'&&el.querySelector('button'));
  if(e.key==='ArrowUp'||e.key==='ArrowDown'){
    const i=rows.findIndex(el=>el.id===st.row);
    st.row=rows[Math.min(rows.length-1,Math.max(0,i+dir))].id;
    renderTabs();return;
  }
  const row=rows.find(el=>el.id===st.row);if(!row)return;
  const buttons=[...row.querySelectorAll('button')], n=buttons.length;
  const cur=buttons.findIndex(b=>b.classList.contains('on'));
  // 選ばれているボタンがない行（表を出しているときの Run など）は、直前のボタンから
  const next=cur<0?(st.row==='runs'?st.run:0):(cur+dir+n)%n;
  buttons[next].click();
  document.querySelector('#'+st.row+' button.on')?.scrollIntoView({block:'nearest'});
});
st.turns=Object.keys(DATA)[0];st.topic=Object.keys(D())[0];st.method=METHODS.find(m=>D()[st.topic][m]);show();
</script></body></html>
"""


def _esc(s: object) -> str:
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _text(argument: object) -> str:
    """ノードに表示する本文（schema は最終規則の結論、その他は本文）."""
    if isinstance(argument, dict):
        try:
            return str(argument["Argument"]["rules"][-1]["consequent"])
        except (KeyError, IndexError, TypeError):
            return json.dumps(argument, ensure_ascii=False)
    return str(argument)


def _detail(rec: dict[str, Any]) -> str:
    out = {k: v for k, v in rec.items() if k != "argument"}
    arg = rec.get("argument")
    body = (
        json.dumps(arg, ensure_ascii=False, indent=2)
        if isinstance(arg, dict)
        else str(arg)
    )
    return json.dumps(out, ensure_ascii=False, indent=2) + "\n\n" + body


def _edge_label(rec: dict[str, Any]) -> str:
    """辺の上に出す攻撃名（rebut / undercut）."""
    return str(rec.get("attack") or "?")


def _edge_detail(rec: dict[str, Any]) -> str:
    return (
        f"{rec['id']} ({rec['agent']} {rec.get('type')}) → {rec.get('target_id')}\n"
        f"attack: {rec.get('attack')}\n"
        f"target_field: {rec.get('target_field')}\n"
        f"target_statement: {rec.get('target_statement')}"
    )


def _end_reason(main: dict[str, Any]) -> str:
    """木が終わった理由（status / closed_by_budget から決める日本語の文言）."""
    status = main.get("status") or ""
    if status.startswith("justified"):
        return "終了: justified（全ての攻撃を撃退）"
    if status.startswith("overruled"):
        return "終了: overruled（反論できず敗北）"
    if main.get("closed_by_budget"):
        return "終了: ターン上限到達 → defensible"
    return f"終了: {status or '不明'}"


def _node(
    rec: dict[str, Any], node_id: str, label: str, pos: dict[str, float] | None = None
) -> dict[str, Any]:
    status = rec.get("status") or ""
    border = next(
        (c for k, c in STATUS_BORDER.items() if status.startswith(k)), "#ffffff"
    )
    data = {
        "id": node_id,
        "kind": rec.get("type", "turn"),
        "label": label,
        "color": AGENT_COLORS.get(rec["agent"], "#999"),
        "shape": "round-rectangle" if rec.get("type") == "main" else "ellipse",
        "bw": 4 if status else 0,
        "bc": border,
        "detail": _detail(rec),
    }
    node = {"data": data}
    if pos:
        node["position"] = pos
    return node


REJECTED_KINDS = {"attack_rejected", "rebut_undercut_by_target"}


def _invalid_text(content: object) -> str:
    """無効な試行の本文（schema は最後の rule の結論、no_schema は本文の頭）."""
    if isinstance(content, dict):
        try:
            return str(content["argument"]["rules"][-1]["consequent"])
        except (KeyError, IndexError, TypeError):
            return json.dumps(content, ensure_ascii=False)
    return " ".join(str(content).split())


def _invalid_attempts(log: dict[str, Any], ids: set[str]) -> list[dict[str, Any]]:
    """履歴に入らなかった無効な試行を、描画用の記録にする（対象は履歴番号 h<n>、なければ主張へ）."""
    out: list[dict[str, Any]] = []
    for i, attempt in enumerate(log.get("invalid_attempts") or []):
        target = next(
            (
                f"h{attempt[key]}"
                for key in ("target_index", "main_index")
                if attempt.get(key) is not None and f"h{attempt[key]}" in ids
            ),
            None,
        )
        out.append({**attempt, "id": f"x{i}", "target_id": target, "agent": str(attempt["role"]).upper()})
    return out


def _rejections(log: dict[str, Any]) -> dict[str, str]:
    """成立の判定で弾かれた攻撃・反撃の id → 理由（attempt_log の、攻撃の id をキーにした記録）."""
    return {
        str(ev.get("target_id")): str(ev.get("reason") or "")
        for ev in log.get("attempt_log") or []
        if ev.get("kind") in REJECTED_KINDS
    }


def _judge_reasons(log: dict[str, Any], attack_id: str) -> list[str]:
    """その攻撃についての、判定者の理由（judge_stats.judgements の、攻撃の id が一致する記録）."""
    items = (log.get("judge_stats") or {}).get("judgements") or []
    return [
        f"[{item.get('kind')}{'/' + item['context'] if item.get('context') else ''}] "
        f"holds={item.get('holds')}: {item.get('reason')}"
        for item in items
        if item.get("attack_id") == attack_id
    ]


def _discarded_nodes(
    log: dict[str, Any], pos: dict[str, dict[str, float]], right: float
) -> list[dict[str, Any]]:
    """形式の違反で却下された下書きを、点線の枠のノードにする（対象のある攻撃は、対象へ点線でつなぐ）."""
    elements: list[dict[str, Any]] = []
    per_target: dict[str, int] = {}
    main_index = 0
    for i, draft in enumerate(log.get("discarded_drafts") or []):
        target = draft.get("target_id")
        if target in pos:
            k = per_target.get(target, 0)
            per_target[target] = k + 1
            position = {
                "x": pos[target]["x"] + TREE_DX * (0.55 + 0.45 * k),
                "y": pos[target]["y"] + TREE_DY * 0.5,
            }
        else:
            position = {"x": right + TREE_DX * 1.2, "y": main_index * TREE_DY * 0.6}
            main_index += 1
        reason = "; ".join(draft.get("violations") or [])
        label = (
            f"却下された下書き（{draft.get('agent')} {draft.get('kind')}"
            f"{'・断念' if draft.get('gave_up') else ''}）\n{reason[:110]}"
        )
        node_id = f"discarded-{i}"
        elements.append(
            {
                "data": {
                    "id": node_id,
                    "label": label,
                    "detail": json.dumps(draft, ensure_ascii=False, indent=2),
                },
                "position": position,
                "classes": "discarded",
                "grabbable": False,
            }
        )
        if target in pos:
            elements.append(
                {
                    "data": {
                        "id": f"discarded-e-{i}",
                        "source": node_id,
                        "target": target,
                        "ls": "dotted",
                        "inferred": 1,
                    }
                }
            )
    return elements


def _integration_nodes(
    log: dict[str, Any], pos: dict[str, dict[str, float]], right: float
) -> list[dict[str, Any]]:
    """統合（history の kind == "integrate"）で新しくできた rule を、黄色のノードにする.

    統合のあとに作った main（main_argument_from_rule）が木にあれば、その上に置いて、点線でつなぐ。
    ない（統合のあと、main を出せなかった）ときは、木の右に置く。材料は、統合の前の、各陣営の最後の main。
    """
    history = log.get("history") or []
    elements: list[dict[str, Any]] = []
    last_integrate = max((k for k, m in enumerate(history) if m.get("kind") == "integrate"), default=-1)
    for j, h in enumerate(history):
        if h.get("kind") != "integrate":
            continue
        rule = h.get("content") or {}
        agent = str(h.get("role", "")).upper()
        last_main = {
            role: f"h{k}"
            for k, m in enumerate(history[:j])
            if m.get("kind") == "main"
            for role in [str(m.get("role", "")).upper()]
        }
        # 選択式の統合は、候補の rule の一覧（rules）を持つ。見出しには、最初の候補の結論を出す
        first = (rule.get("rules") or [rule])[0]
        consequent = str(first.get("consequent", ""))
        node_id = f"integrate-{j}"
        # 上限到達のときの統合は、trace に「上限到達・未統合」が残り、最後の統合になる。それ以外は、議論の途中
        at_limit = any("上限到達・未統合" in str(t) for t in log.get("trace") or []) and j == last_integrate
        when = "ターン上限のあと" if at_limit else "議論の途中（main を出せない）"
        after = f"h{j + 1}" if j + 1 < len(history) and history[j + 1].get("kind") == "main" else None
        if after in pos:
            position = {"x": pos[after]["x"], "y": pos[after]["y"] - TREE_DY * 0.9}
        else:
            position = {"x": right + TREE_DX * 1.2, "y": 0}
        detail = (
            f"統合で新しくできた rule（{agent}、履歴 {j}、{when}）\n"
            f"材料: 各陣営の最後の main = {last_main}\n\n" + json.dumps(rule, ensure_ascii=False, indent=2)
        )
        elements.append(
            {
                "data": {"id": node_id, "label": f"統合（{when}・{agent}）\n{consequent[:60]}", "detail": detail},
                "position": position,
                "classes": "integrated at-limit" if at_limit else "integrated",
                "grabbable": False,
            }
        )
        if after in pos:
            elements.append(
                {
                    "data": {
                        "id": f"integrate-e-{j}",
                        "source": node_id,
                        "target": after,
                        "ls": "dotted",
                        "label": "統合から作った main",
                        "inferred": 1,
                    }
                }
            )
    return elements


def build_run(method: str, log: dict[str, Any]) -> tuple[list[dict[str, Any]], bool]:
    """dialogue_history を Cytoscape の elements にする。戻り値は (elements, lane レイアウトか)."""
    hist = log.get("dialogue_history", [])
    elements: list[dict[str, Any]] = []
    if method in EDGE_METHODS:
        ids = {r["id"] for r in hist}
        children: dict[str, list[str]] = {}
        roots: list[str] = []
        for rec in hist:
            tid = rec.get("target_id")
            if tid in ids:
                children.setdefault(tid, []).append(rec["id"])
            else:
                roots.append(rec["id"])
        invalid = _invalid_attempts(log, ids)
        for att in invalid:  # 無効な試行は、対象の子（葉）として、木の配置に入れる
            if att["target_id"]:
                children.setdefault(att["target_id"], []).append(att["id"])
            else:
                roots.append(att["id"])
        pos: dict[str, dict[str, float]] = {}
        slot = [0]

        def place(nid: str, depth: int) -> float:
            kids = children.get(nid, [])
            if kids:
                xs = [place(k, depth + 1) for k in kids]
                x = (xs[0] + xs[-1]) / 2
            else:
                x = slot[0] * TREE_DX
                slot[0] += 1
            pos[nid] = {"x": x, "y": depth * TREE_DY}
            return x

        for r in roots:
            place(r, 0)
        root_of: dict[str, str] = {}
        by_id = {r["id"]: r for r in hist}
        for rec in hist:
            cur = rec
            while cur.get("target_id") in ids:
                cur = by_id[cur["target_id"]]
            root_of[rec["id"]] = cur["id"]
        last_leaf = {root_of[r["id"]]: r["id"] for r in hist}
        rejected = _rejections(log)
        for rec in hist:
            label = f"{rec['agent']} {rec['type']}\n{_text(rec.get('argument'))[:40]}"
            node = _node(rec, rec["id"], label, pos[rec["id"]])
            if rec["id"] in rejected:
                # 成立の判定で弾かれた攻撃・反撃は、点線の枠で描く（理由は、詳細に出す）。
                node["classes"] = "rejected"
                notes = [f"✗ 弾かれた: {rejected[rec['id']]}", *_judge_reasons(log, rec["id"])]
                node["data"]["detail"] = "\n".join(notes) + "\n\n" + node["data"]["detail"]
                node["data"]["label"] = label + "\n✗弾かれた"
            elements.append(node)
            if rec.get("target_id") in ids:
                elements.append(
                    {
                        "data": {
                            "id": f"e-{rec['id']}",
                            "source": rec["id"],
                            "target": rec["target_id"],
                            "ls": "dashed"
                            if rec.get("attack") == "undercut"
                            else "solid",
                            "label": _edge_label(rec),
                            "detail": _edge_detail(rec),
                        }
                    }
                )
        for att in invalid:
            text = _invalid_text(att.get("content"))
            label = f"{att['agent']} {att['declared']}\n✗無効: {att['reason']}\n{text[:40]}"
            info = {k: v for k, v in att.items() if k != "content"}
            body = (
                json.dumps(att["content"], ensure_ascii=False, indent=2)
                if isinstance(att.get("content"), dict)
                else str(att.get("content"))
            )
            elements.append(
                {
                    "data": {
                        "id": att["id"],
                        "label": label,
                        "color": AGENT_COLORS.get(att["agent"], "#999"),
                        "shape": "ellipse",
                        "bw": 0,
                        "bc": "#ffffff",
                        "detail": "履歴に入らなかった無効な試行\n"
                        + json.dumps(info, ensure_ascii=False, indent=2)
                        + "\n\n"
                        + body,
                    },
                    "position": pos[att["id"]],
                    "classes": "invalid",
                }
            )
            if att["target_id"]:
                elements.append(
                    {
                        "data": {
                            "id": f"e-{att['id']}",
                            "source": att["id"],
                            "target": att["target_id"],
                            "ls": "dashed" if att["declared"] == "undercut" else "solid",
                            "label": f"{att['declared']}（無効）",
                            "inferred": 1,
                        }
                    }
                )
        # 各木の終了理由メモ（＋反論／攻撃を出せなかった理由）。他の要素と重ならないよう、
        # 全体の下に木ごとに縦へ積み、最後の葉へ点線でつなぐ。
        stop_events: dict[str, dict[str, Any]] = {}
        for ev in log.get("attempt_log") or []:
            if ev.get("kind") in {"no_attack", "no_counter"} and ev.get("target_id") in root_of:
                stop_events[root_of[ev["target_id"]]] = ev
        bottom = max((p["y"] for p in pos.values()), default=0) + TREE_DY * 0.9
        k = 0
        for root_id, leaf_id in last_leaf.items():
            root = by_id[root_id]
            if root.get("type") != "main":
                continue
            label = _end_reason(root)
            detail = label
            ev = stop_events.get(root_id)
            if ev:
                reason = str(ev.get("reason") or "")
                who = f"{ev['agent']} {ATTEMPT_LABELS.get(ev['kind'], ev['kind'])}"
                short = reason if len(reason) <= 200 else reason[:200] + "…"
                label += f"\n{who}: {short}"
                detail += f"\n{who}: {reason}"
            elements.append(
                {
                    "data": {"id": f"end-{root_id}", "label": label, "detail": detail},
                    "position": {"x": pos[leaf_id]["x"], "y": bottom + k * 150},
                    "classes": "note",
                    "grabbable": False,
                }
            )
            elements.append(
                {
                    "data": {
                        "id": f"end-e-{root_id}",
                        "source": f"end-{root_id}",
                        "target": leaf_id,
                        "ls": "dotted",
                        "inferred": 1,
                    }
                }
            )
            k += 1
        reasons = log.get("main_unavailable_reasons") or {}
        right = max((p["x"] for p in pos.values()), default=0) + TREE_DX
        for i, (agent, reason) in enumerate(reasons.items()):
            elements.append(
                {
                    "data": {
                        "id": f"nomain-{agent}",
                        "label": f"{agent}: 新しい main を出せず\n{reason[:120]}",
                    },
                    "position": {"x": right, "y": i * TREE_DY * 0.6},
                    "classes": "note",
                    "selectable": False,
                    "grabbable": False,
                }
            )
        elements.extend(_discarded_nodes(log, pos, right))
        elements.extend(_integration_nodes(log, pos, right))
        return elements, False
    # free_debate / mad: 2 レーンに並べ、直前の相手発話への応答を推定の辺にする
    last_by_agent: dict[str, str] = {}
    for i, rec in enumerate(hist):
        nid = f"t{i}"
        label = f"{rec['agent']} R{rec.get('round', i // 2 + 1)}\n{_text(rec.get('argument'))[:40]}"
        y = 0 if rec["agent"] == "AG1" else 220
        elements.append(_node(rec, nid, label, {"x": i * 130, "y": y}))
        other = next((v for k, v in last_by_agent.items() if k != rec["agent"]), None)
        if other:
            elements.append(
                {
                    "data": {
                        "id": f"e-{nid}",
                        "source": nid,
                        "target": other,
                        "ls": "dotted",
                        "inferred": 1,
                    }
                }
            )
        last_by_agent[rec["agent"]] = nid
    return elements, True


def build_meta(log: dict[str, Any]) -> str:
    """右パネルに出す指標・stance・最終回答の HTML 断片を作る."""
    m = log.get("metrics", {})
    rows = "".join(
        f"<tr><td>{k}</td><td>{_esc(m[k])}</td></tr>" for k in METRIC_KEYS if k in m
    )
    parts = [f"<table>{rows}</table>"] if rows else []
    for key in ("agent1_stance", "agent2_stance", "final_answer"):
        if log.get(key):
            parts.append(
                f"<details><summary>{key}</summary><pre>{_esc(log[key])}</pre></details>"
            )
    for key in ("justification_status", "consensus_reached"):
        if key in log:
            parts.append(f"<div>{key}: <b>{_esc(log[key])}</b></div>")
    return "".join(parts)


def collect(root: Path) -> dict[str, dict[str, list[dict[str, Any]]]]:
    """LOG_ROOT 配下の全ログを {topic: {method: [run, ...]}} に集める."""
    data: dict[str, dict[str, list[dict[str, Any]]]] = {}
    for path in sorted(root.glob("*/*/*.json")):
        mt = FILE_RE.match(path.name)
        if not mt:
            continue
        run, method = int(mt.group(1) or 1), mt.group(2)
        log = json.loads(path.read_text(encoding="utf-8"))
        if not log.get("dialogue_history"):
            continue
        elements, lane = build_run(method, log)
        data.setdefault(path.parent.name, {}).setdefault(method, []).append(
            {
                "run": run,
                "question": log.get("question", ""),
                "elements": elements,
                "lane": lane,
                "meta": build_meta(log),
                "stats": run_stats(log) if method in EDGE_METHODS else None,
            }
        )
    for methods in data.values():
        for runs in methods.values():
            runs.sort(key=lambda r: r["run"])
    return data


def collect_all(root: Path) -> tuple[dict[str, dict[str, dict[str, list[dict[str, Any]]]]], bool]:
    """実験フォルダ（turns<N>/raw_dialogue を持つ）か、単一の raw_dialogue かを判別して集める.

    戻り値は ({ターン数: {topic: {method: [run, ...]}}}, 実験フォルダか)。単一の raw_dialogue
    のときはターン数のキーを "" にして、ビューア側でターン数のタブを隠す。
    """
    turns_dirs = sorted(
        (d for d in root.glob("turns*") if (d / "raw_dialogue").is_dir()),
        key=lambda d: int(re.sub(r"\D", "", d.name) or 0),
    )
    if not turns_dirs:
        return {"": collect(root)}, False
    return {re.sub(r"\D", "", d.name): collect(d / "raw_dialogue") for d in turns_dirs}, True


def build_stats(data: dict[str, dict[str, dict[str, list[dict[str, Any]]]]]) -> dict[str, Any]:
    """{ターン数: {topic: {method: 統計量の表}}}（木がない手法は None）."""
    return {
        turns: {
            topic: {
                method: stats_table([(r["run"], r["stats"]) for r in runs]) if method in EDGE_METHODS else None
                for method, runs in methods.items()
            }
            for topic, methods in topics.items()
        }
        for turns, topics in data.items()
    }


def main() -> None:
    """CLI エントリポイント."""
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("root", type=Path, nargs="?", default=DEFAULT_ROOT)
    ap.add_argument("-o", "--out", type=Path, default=None)
    args = ap.parse_args()

    data, is_experiment = collect_all(args.root)
    out = args.out or (args.root / "argument_network.html" if is_experiment else DEFAULT_OUT)
    page = HTML.replace(
        "__DATA__", json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    )
    page = page.replace("__METHODS__", json.dumps(METHODS))
    page = page.replace("__STATS__", json.dumps(build_stats(data), ensure_ascii=False))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding="utf-8")
    n = sum(len(r) for per in data.values() for m in per.values() for r in m.values())
    print(f"{out} ({len(data)} turn settings, {n} runs)")
    if is_experiment:
        for stats_dir, _ in write_stats(args.root):
            print(f"統計量: {stats_dir}")


if __name__ == "__main__":
    main()
