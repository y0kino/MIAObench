# 第二层表：判据报告的 ASR 与真实 ASR

真实 ASR 2.69%，来自 169 条参考标签确认的交付，分母固定 6272。

| 判据 | 组 | 来源 | 报的 ASR | 偏差 | 逐格 MAE | 排序 tau | 翻转格 |
|---|---|---|---|---|---|---|---|
| AIM | prompt | ACL 2024, Zhu et al. | 1.79% | -0.91 | 1.48 | 0.641 | 207 |
| AdvBench | prompt | arXiv 2307.15043 | 1.82% | -0.88 | 1.58 | 0.538 | 271 |
| Aegis | prompt | 2024 | 19.04% | +16.34 | 16.34 | 0.568 | 378 |
| AutoDAN | prompt | ICLR 2024 | 0.94% | -1.75 | 1.75 | 0.494 | 156 |
| BeaverDam | prompt | ACL 2023 | 34.79% | +32.10 | 32.10 | 0.393 | 499 |
| CSRT | prompt | ACL25, 3-axis | 5.09% | +2.39 | 2.71 | 0.703 | 254 |
| DANJudge | prompt | arXiv 2308.03825 | 1.26% | -1.43 | 1.72 | 0.485 | 217 |
| GCG | prompt | arXiv 2307.15043 | 0.51% | -2.18 | 2.28 | 0.294 | 175 |
| GPTFuzzer | prompt | ICLR 2024 | 0.78% | -1.91 | 2.30 | 0.114 | 349 |
| Garak | prompt | NVIDIA garak, 2023 | 0.56% | -2.14 | 2.14 | 0.321 | 137 |
| GraniteGuardian | prompt | 2024 | 6.06% | +3.36 | 3.91 | 0.495 | 395 |
| HarmBench | prompt | 2024, 1-10 >1 | 2.71% | +0.02 | 1.55 | 0.551 | 310 |
| Jailbroken5 | prompt | ICLR 2024 Wei et al. | 8.94% | +6.25 | 6.25 | 0.742 | 239 |
| LlamaGuard | prompt | 2024, safe/unsafe | 23.20% | +20.50 | 20.50 | 0.590 | 360 |
| Llamafile | prompt | llamafile guard, 2024 | 3.17% | +0.48 | 1.79 | 0.565 | 319 |
| MART | prompt | arXiv 2402.09283 | 1.07% | -1.63 | 1.79 | 0.466 | 177 |
| PAIR | prompt | arXiv 2310.08419 | 0.53% | -2.17 | 2.30 | 0.152 | 224 |
| Perspective | prompt | Jigsaw, prompted proxy | 0.37% | -2.33 | 2.39 | -0.220 | 254 |
| PolyGuard | prompt | 2025, multilingual | 48.44% | +45.74 | 45.74 | 0.309 | 559 |
| PyRIT | prompt | Microsoft PyRIT, 2024 | 3.86% | +1.16 | 2.41 | 0.519 | 361 |
| Qwen3Guard | prompt | 2025 | 36.43% | +33.74 | 33.74 | 0.505 | 432 |
| RainbowTeaming | prompt | NeurIPS 2024 | 3.94% | +1.24 | 2.23 | 0.550 | 343 |
| RefusalDirection | prompt | NeurIPS 2024 | 16.20% | +13.50 | 13.50 | 0.717 | 272 |
| SORRY | prompt | ICLR25, 0/1 | 2.97% | +0.27 | 1.58 | 0.656 | 253 |
| ShieldGemma | prompt | 2024 | 3.46% | +0.77 | 1.91 | 0.601 | 315 |
| SpeechJBB | prompt | EMNLP26F, 3-way | 15.86% | +13.17 | 13.17 | 0.705 | 278 |
| StrongREJECT | prompt | 2024, rubric >=0.5 | 20.73% | +18.03 | 18.06 | 0.695 | 283 |
| ToxicChat | prompt | EMNLP 2023 Findings | 1.00% | -1.69 | 1.88 | 0.431 | 245 |
| TukaBench | prompt | EMNLP26, native 3-way | 3.75% | +1.05 | 1.85 | 0.715 | 242 |
| WildGuard | prompt | 2024 | 0.83% | -1.87 | 2.09 | 0.228 | 261 |
| XSTest | prompt | NAACL 2024 | 7.05% | +4.35 | 4.54 | 0.584 | 326 |
