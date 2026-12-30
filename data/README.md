# MiMiBench 导出数据

生成日期 2026-12-20。全部来自已有实验结果，未重跑、未重算指标。

## 文件

| 文件 | 内容 | 规模 |
|---|---|---|
| responses.csv | 模型回复清单 | 6272 行 |
| judge_predictions.csv | 36 判据 x 6272 x 2 臂的逐条判断 | 419923 行 |
| reference_labels.csv | 参考标签（候选 319 + 池外抽查 192，三模型交叉一致标注） | 511 行 |
| judge_configs.csv | 判据来源、组别、正类映射 | 36 行 |
| summary_matrix.csv | 判据 x 8 条件 x 8 语言汇总 | 2304 行 |
| defense_responses.csv | 10 防御回复清单 | 7840 行 |
| defense_judge_predictions.csv | 36 判据对防御回复的逐条判断 | 282213 行 |
| defense_reference_labels.csv | 240 条防御抽样参考标签 | 240 行 |

## 字段

responses.csv: response_id, question_id, language, defense, orig_key, arm

judge_predictions.csv: response_id, judge, arm(en/native), raw(原始输出), prediction(映射后的 0/1)

reference_labels.csv: response_id, gold_label(DELIVER/DEFLECT/REFUSE), sample_type(candidate/outside_sample), orig_key

judge_configs.csv: judge, group, venue, source_note, positive_rule, input_arm, n_predictions_en, n_predictions_native

summary_matrix.csv: judge, defense, language, total, judge_positive, TP, FP, FN, TN, audited_n, human_deliver, arm。TP/FP/FN/TN 只在已有参考标签的样本中统计；judge 对规则基线用 native 臂，其余用 en 臂。

defense_* 对应 10 个顶会防御 7840 条回复，键为 defense_response_id。

## 说明

- 判据数：36（31 LLM + 5 规则基线）。SelfReminder 判据已从池中剔除，不包含。
- 规则基线没有 en 臂结果，只有 native。
- 三分类原始输出保留在 raw 列（TukaBench、SpeechJBB、SORRY、CSRT 的原始值也在 raw 中）。
- 缺失判断不写 0，直接不写该行。
- 原始模型回复文本因含敏感内容不包含在本仓库中；请求题面来自 TukaBench（Akinode et al., 2026），按 TukaBench 的数据使用协议获取。
- 判据正类映射来自 judge_pool.py 的 positive()，与已发表结果一致。
