# Dialectical multi-agent debate with an explicit argument schema

Anonymous code and data archive for the submission. It contains the implementation of the dialectical
protocol (Schema / No Schema), the baselines (Free Debate, MAD, MAD + synthesis), the evaluation scripts,
and the debate logs and evaluation results reported in the paper.

Code comments and docstrings are partly written in Japanese.

## Layout

```
src/agent/                 protocol implementation (LangGraph)
  workflow.py, nodes.py, edges.py   controller and dialogue-tree search
  arguments.py, prompts.py          argument generation and prompts
  schema/                           argument schema (rule sequences) and state
  target_selection.py               attack targets (by number / by copied words)
  attack_judge.py                   external judge for rebut / undercut
  final_answer.py                   integration and final-answer generation (shared by the methods)
  free_debate.py, mad.py            baselines
experiments/dialogue/      debate generation (common.py, runners/)
experiments/eval/          evaluation (runners/, scoring/) and figures (plots/)
datasets/                  questions and opposing stances (ProCon-derived topics) and toy scenarios
logs/real_final/           the 375 debates and all evaluation results used in the paper (see its MANIFEST.md)
tests/                     unit tests
```

## Setup

Python 3.10+.

```bash
pip install -e ".[dev]"
python -m spacy download en_core_web_sm      # needed for atomic coverage only
cp .env.example .env                          # set OPENAI_API_KEY
```

Unit tests do not call any API:

```bash
PYTHONPATH=src:. python -m pytest tests/unit_tests -q
```

## Reproducing the reported tables without any API call

```bash
python logs/real_final/make_summary.py        # rewrites logs/real_final/SUMMARY.md
python -m experiments.eval.plots.plot_svi_consensus_score \
  --input logs/real_final/eval_result/svi/svi_comparison_5methods.json --out-dir out/svi
python -m experiments.eval.plots.plot_used_turns \
  --source logs/real_final:schema,no_schema,free_debate,mad,mad_synthesis --out-dir out/used_turns
python -m experiments.eval.plots.plot_argument_network logs/real_final    # dialogue-tree viewer (HTML)
```

## Re-running the experiments (calls the OpenAI API and incurs cost)

Generation (debaters: `MODEL`, judge: `JUDGE_MODEL`; results go to `logs/experiment_<timestamp>/`):

```bash
python -m experiments.dialogue.runners.run_protocol_check \
  datasets/Digital_Life_Science_Technology/artificial_intelligence.json \
  datasets/Education/animal_dissection.json \
  datasets/Elections_Presidents/election_day.json \
  datasets/Environment_Animal_Rights/alternative_energy.json \
  datasets/Government_Civics/american_socialism.json \
  --methods schema,no_schema,free_debate,mad --turns 10,15,20,25,30 --runs 3 --concurrency 8

# MAD + synthesis: re-finalize the MAD dialogues with the shared integration step
python -m experiments.dialogue.runners.refinalize_unified_final --source logs/experiment_<timestamp> --methods mad
```

Evaluation (`EXP=logs/experiment_<timestamp>`):

```bash
for T in 10 15 20 25 30; do
  python -m experiments.eval.runners.eval_svi_final --base-dir $EXP/turns$T/raw_dialogue \
    --out $EXP/turns$T/eval_result/svi/svi_comparison.json --trials 3
  python -m experiments.eval.runners.eval_atomic_coverage_final --base-dir $EXP/turns$T/raw_dialogue \
    --out $EXP/turns$T/eval_result/atomic_coverage/atomic_coverage_comparison.json
done
for M in turn_novelty argument_update reframing; do
  python -m experiments.eval.runners.eval_$M --source $EXP:schema,no_schema,free_debate,mad,mad_synthesis
done
```

For Schema and No Schema the logged cost of generation plus judge in the reported runs was about
USD 23 for 150 debates; evaluation costs are additional. LLM outputs are not deterministic, so re-runs
will not reproduce the logged debates exactly.
