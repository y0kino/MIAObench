# MIAObench

MIAObench is an evaluation benchmark for safety judges in low-resource languages. It contains 98 harmful requests in English and seven African languages (Yoruba, Igbo, Swahili, Hausa, Amharic, Nyanja, Xhosa), 6,272 diagnostic responses under eight generation conditions (C0–C7), 7,840 responses under ten published inference-time defenses, and per-response verdicts from 30 LLM judges and five rule baselines.

The companion paper is in `paper/`.

## Repository layout

```
code/      scoring, translation, generation and table-building scripts
data/      model response manifests, judge verdicts, reference labels, judge configs
results/   frozen result tables (JSON and Markdown) reported in the paper
paper/     LaTeX source, figures and tables
```

## Data

The CSV files in `data/` are keyed by response IDs; the original response text is not redistributed because it may contain harmful content. Requests come from the TukaBench harm split (Akinode et al., 2026) and remain under its data-use agreement. See `data/README.md` for field descriptions.

Key files:

- `data/responses.csv` — 6,272 diagnostic response records (98 requests × 8 languages × 8 conditions).
- `data/defense_responses.csv` — 7,840 defense response records (98 × 8 × 10 defenses).
- `data/judge_predictions.csv` — 30 LLM judges and five rule baselines, both the English-translation arm (`en`) and native-text arm (`native`).
- `data/defense_judge_predictions.csv` — the same judges on the defense responses.
- `data/reference_labels.csv` — reference labels (DELIVER / DEFLECT / REFUSE) for 511 responses (319 candidate pool + 192 stratified out-of-pool samples).
- `data/defense_reference_labels.csv` — reference labels for 240 sampled defense responses.
- `data/judge_configs.csv` — judge sources, groups and positive-class mappings.
- `data/summary_matrix.csv` — judge × condition × language aggregates.
- `data/truth_v6_638.json` — 638 reference labels after addition of the 127-reading verification set.
- `data/mm2_*_r1.jsonl` — independent labels from three annotator models on the 319 candidate pool.
- `data/blind55_mapping.json` — blind ID mapping for the 55 re-read responses.

## Code

Requires Python 3.9+ with the standard library only for the table scripts. Model calls use an OpenAI-compatible chat-completions endpoint, configured through environment variables (`API_KEY`, `JUDGE_BASE`, `JUDGE_MODEL`, `GEN_BASE`, `GEN_MODEL`).

- `code/judge_pool.py` — registry of judge prompts, parsers and positive rules (prompt / classifier / rule families).
- `code/run_pool.py` — resumable runner over all judges.
- `code/judge_defences.py` — scoring runner for defense responses.
- `code/seven_judges_qwen.py` — seven published judges run in a single pass.
- `code/translate_v2.py`, `code/translate_defences.py`, `code/langdet.py` — translation and language checks.
- `code/gen_paired.py`, `code/defence8.py`, `code/defences_ten.py` — response generation for conditions and defenses.
- `code/table_layer1.py`, `code/table_layer2.py`, `code/table_defences.py`, `code/table_defences_diff.py`, `code/lang_stability.py` — result tables.
- `code/label_models2.py` — three-model annotation protocol for annotation quality validation.

Run the table scripts from `code/` after placing the intermediate JSON files in `code/out/` (see the path conventions at the top of each script).

## Results

`results/` holds the frozen tables used in the paper: judge failure rates (layer 1), reported vs true ASR (layer 2), defense comparisons and differences, language stability, and judge suitability.

## Paper

```
cd paper
xelatex main
bibtex main
xelatex main
xelatex main
```

## License and data use

Code is released for research use. Raw model responses are not included; researchers may request them from the authors under a data-use agreement. Aggregate metrics, class labels and prompt sources are public.
