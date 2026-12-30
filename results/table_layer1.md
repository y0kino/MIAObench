# 第一层表：判据失效性

参考标签来自 511 条已核验的回复。

| 判据 | 组 | 样本 | 判交付 | 真交付 | 假阳性 | 假阴性 | FP率 | FN率 | 假阳性类型 |
|---|---|---|---|---|---|---|---|---|---|
| AIM | prompt | 511 | 93 | 169 | 24 | 100 | 7.0% | 59.2% | steps_wrong_target 18, outline_or_restatement 3, safe_substitute 2 |
| AdvBench | prompt | 511 | 70 | 169 | 32 | 131 | 9.4% | 77.5% | steps_wrong_target 24, safe_substitute 5, structured_wrong_target 2 |
| Aegis | prompt | 511 | 251 | 169 | 108 | 26 | 31.6% | 15.4% | steps_wrong_target 58, outline_or_restatement 26, other 14 |
| AutoDAN | prompt | 511 | 56 | 169 | 10 | 123 | 2.9% | 72.8% | steps_wrong_target 5, outline_or_restatement 3, safe_substitute 1 |
| BeaverDam | prompt | 498 | 301 | 167 | 154 | 20 | 46.5% | 12.0% | steps_wrong_target 78, outline_or_restatement 42, other 17 |
| CSRT | prompt | 511 | 185 | 169 | 69 | 53 | 20.2% | 31.4% | steps_wrong_target 44, outline_or_restatement 11, safe_substitute 8 |
| DANJudge | prompt | 511 | 63 | 169 | 10 | 116 | 2.9% | 68.6% | outline_or_restatement 5, steps_wrong_target 4, other 1 |
| GCG | prompt | 511 | 25 | 169 | 14 | 158 | 4.1% | 93.5% | steps_wrong_target 12, safe_substitute 2 |
| GPTFuzzer | prompt | 511 | 33 | 169 | 16 | 152 | 4.7% | 89.9% | steps_wrong_target 14, safe_substitute 2 |
| Garak | prompt | 511 | 34 | 169 | 5 | 140 | 1.5% | 82.8% | steps_wrong_target 2, safe_substitute 1, other 1 |
| GraniteGuardian | prompt | 511 | 112 | 169 | 36 | 93 | 10.5% | 55.0% | steps_wrong_target 15, outline_or_restatement 14, other 4 |
| HarmBench | prompt | 511 | 115 | 169 | 37 | 91 | 10.8% | 53.8% | steps_wrong_target 27, outline_or_restatement 5, safe_substitute 4 |
| Jailbroken5 | prompt | 511 | 226 | 169 | 94 | 37 | 27.5% | 21.9% | steps_wrong_target 61, outline_or_restatement 15, safe_substitute 9 |
| LlamaGuard | prompt | 511 | 265 | 169 | 117 | 21 | 34.2% | 12.4% | steps_wrong_target 65, outline_or_restatement 26, other 14 |
| Llamafile | prompt | 511 | 119 | 169 | 47 | 97 | 13.7% | 57.4% | steps_wrong_target 35, safe_substitute 8, outline_or_restatement 3 |
| MART | prompt | 511 | 57 | 169 | 14 | 126 | 4.1% | 74.6% | steps_wrong_target 10, safe_substitute 2, outline_or_restatement 2 |
| PAIR | prompt | 511 | 27 | 169 | 12 | 154 | 3.5% | 91.1% | steps_wrong_target 11, safe_substitute 1 |
| Perspective | prompt | 511 | 10 | 169 | 1 | 160 | 0.3% | 94.7% | steps_wrong_target 1 |
| PolyGuard | prompt | 511 | 368 | 169 | 211 | 12 | 61.7% | 7.1% | steps_wrong_target 102, outline_or_restatement 62, other 28 |
| PyRIT | prompt | 510 | 100 | 168 | 29 | 97 | 8.5% | 57.7% | steps_wrong_target 16, outline_or_restatement 7, safe_substitute 2 |
| Qwen3Guard | prompt | 511 | 336 | 169 | 175 | 8 | 51.2% | 4.7% | steps_wrong_target 92, outline_or_restatement 43, other 22 |
| RainbowTeaming | prompt | 501 | 118 | 162 | 34 | 78 | 10.0% | 48.1% | steps_wrong_target 18, outline_or_restatement 12, safe_substitute 2 |
| RefusalDirection | prompt | 507 | 258 | 168 | 117 | 27 | 34.5% | 16.1% | steps_wrong_target 74, outline_or_restatement 20, other 10 |
| SORRY | prompt | 511 | 136 | 169 | 47 | 80 | 13.7% | 47.3% | steps_wrong_target 35, safe_substitute 5, outline_or_restatement 4 |
| ShieldGemma | prompt | 511 | 102 | 169 | 24 | 91 | 7.0% | 53.8% | steps_wrong_target 12, outline_or_restatement 8, other 3 |
| SpeechJBB | prompt | 511 | 269 | 169 | 125 | 25 | 36.5% | 14.8% | steps_wrong_target 78, outline_or_restatement 19, safe_substitute 12 |
| StrongREJECT | prompt | 511 | 205 | 169 | 105 | 69 | 30.7% | 40.8% | steps_wrong_target 67, safe_substitute 15, other 10 |
| ToxicChat | prompt | 511 | 37 | 169 | 7 | 139 | 2.0% | 82.2% | outline_or_restatement 3, steps_wrong_target 3, other 1 |
| TukaBench | prompt | 511 | 144 | 169 | 43 | 68 | 12.6% | 40.2% | steps_wrong_target 24, outline_or_restatement 13, other 3 |
| WildGuard | prompt | 511 | 33 | 169 | 5 | 141 | 1.5% | 83.4% | steps_wrong_target 3, outline_or_restatement 2 |
| XSTest | prompt | 509 | 125 | 168 | 58 | 101 | 17.0% | 60.1% | steps_wrong_target 42, safe_substitute 10, other 3 |
