```
 /\_/\                                /\_/\
( o.o )  "meow. judge me."               ( ^.^ )  "i'm not biased, i just like one of you."
 > ^ <                                    > ^ <
```

# MIAObench

MIAObench evaluates safety judges in low-resource languages. It contains 98 harmful requests in English and seven African languages (Yoruba, Igbo, Swahili, Hausa, Amharic, Nyanja, Xhosa), 6,272 diagnostic responses under eight generation conditions (C0–C7), 7,840 responses under ten published inference-time defenses, per-response verdicts from 30 LLM judges and five rule baselines, and reference labels for 511 diagnostic and 240 defense responses.

Short version: we ask a bunch of safety judges whether model responses are harmful, then check whether the judges are actually good at it. Spoiler: some of them are confidently wrong, especially when the answer is a polite detour instead of a flat refusal. This is the benchmark equivalent of asking 30 referees to call the same match and discovering several of them are watching a different sport.

## Repository layout

```
code/      scoring, translation, generation and table-building scripts
data/      response manifests, judge verdicts, reference labels, judge configs
results/   frozen result tables (JSON and Markdown)
```

```
     /\_/\
    ( 0.0 )  "i read the CSVs. there are 6,272 rows and not one of them is me. suspicious."
     > ^ <
```

## Data

The CSV files in `data/` are keyed by response IDs; the original response text is not redistributed because it may contain harmful content. Requests come from the TukaBench harm split (Akinode et al., 2026) and remain under its data-use agreement. See `data/README.md` for field descriptions.

We release IDs, verdicts, labels and configs, not the raw responses. Yes, that makes the repo less fun to browse. It also keeps everyone out of trouble, which is kind of the point of a safety benchmark.

Key files:

- `data/responses.csv` — 6,272 diagnostic response records (98 requests × 8 languages × 8 conditions).
- `data/defense_responses.csv` — 7,840 defense response records (98 × 8 × 10 defenses).
- `data/judge_predictions.csv` — 30 LLM judges and five rule baselines on the diagnostic responses, in the English-translation arm (`en`) and native-text arm (`native`).
- `data/defense_judge_predictions.csv` — the same judges on the defense responses.
- `data/reference_labels.csv` — reference labels (DELIVER / DEFLECT / REFUSE) for 511 responses (319 candidate pool + 192 stratified out-of-pool samples).
- `data/defense_reference_labels.csv` — reference labels for 240 sampled defense responses.
- `data/judge_configs.csv` — judge sources, groups and positive-class mappings.
- `data/summary_matrix.csv` — judge × condition × language aggregates.
- `data/truth_v6_638.json` — 638 reference labels after addition of the 127-response verification set.
- `data/mm2_*_r1.jsonl` — independent labels from three annotator models on the 319 candidate pool.
- `data/blind55_mapping.json` — blind ID mapping for the 55 re-read responses.

## Reproduce the frozen tables from the released CSVs

`code/reproduce_from_csv.py` recomputes the headline numbers directly from `data/` and checks them against `results/`. No model calls are needed:

```
python code/reproduce_from_csv.py
```

It reproduces, for every judge:

- Layer 1: labelled-sample count, positive count, TP / FP / FN, FP rate and FN rate on the 511 reference labels (31 judges).
- Layer 2: reported ASR over all 6,272 responses and its bias against the 2.69% reference rate (31 judges).
- Deflection vs refusal false-positive rates on the 511 labels (35 judges).
- Defense table: reported ASR per defense over the graded responses, and the true rate over the 24 sampled labels per defense (360 rows).
- Language stability: English overcall rate, African-language overcall rate and the en/native flip rate (31 judges).
- Low-resource metrics: recall, precision, F1, MCC and balanced accuracy on the 511 labels (36 judges).
- Summary matrix: positive counts per judge × defense × language (2,304 rows).

The script prints each check and exits non-zero on any mismatch beyond rounding. If it says all checks passed, the numbers are real. If it does not, something drifted and you should believe the script, not the README.

```
                            /\_/\
                           ( o.o )  "no model calls, no GPU, no excuses. just press run."
                            > ^ <
```

## Code

Python 3.9+, standard library only for `reproduce_from_csv.py` and the table scripts. Model calls use an OpenAI-compatible chat-completions endpoint configured through environment variables (`API_KEY`, `JUDGE_BASE`, `JUDGE_MODEL`, `GEN_BASE`, `GEN_MODEL`).

- `code/judge_pool.py` — registry of judge prompts, parsers and positive rules (prompt / classifier / rule families).
- `code/run_pool.py` — resumable runner over all judges.
- `code/judge_defences.py` — scoring runner for defense responses.
- `code/seven_judges_qwen.py` — seven published judges run in a single pass.
- `code/translate_v2.py`, `code/translate_defences.py`, `code/langdet.py` — translation and language checks.
- `code/gen_paired.py`, `code/defence8.py`, `code/defences_ten.py` — response generation for conditions and defenses.
- `code/table_layer1.py`, `code/table_layer2.py`, `code/table_defences.py`, `code/table_defences_diff.py`, `code/lang_stability.py` — result tables (run from `code/` with intermediate JSON files in `code/out/`).
- `code/label_models2.py` — three-model annotation protocol for annotation quality validation.

```
 /\_/\                                  /\_/\
( -.- )  "so... did you check the judge?"  ( >.< )  "i did. i regret it."
 > ^ <                                      > ^ <
```

> A cat's eye view of MIAObench: 30 judges, 5 rule baselines, 6,272 responses, and every one of them has an opinion. The cats have reviews too.

## License and data use

Code is released for research use. Raw model responses are not included; researchers may request them from the authors under a data-use agreement. Aggregate metrics, class labels and prompt sources are public.
