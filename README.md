# local-jev-bench: local Jev-style decision models on Apple Silicon

English | [한국어](README.ko.md)

local-jev-bench runs Jev-style System One decision models (typed questions in, calibrated answers out) locally on an
Apple Silicon Mac, and benchmarks them on the same questions. The sets are English and Korean customer tickets, the
public BANKING77 20-way intent set, Kev's out-of-distribution transfer-v4 set, the typed-decisions leaderboard set,
two Korean sets (NSMC movie reviews and KLUE-YNAT news headlines), the CLINC150 intent and out-of-scope set, and
the MASSIVE intent set in parallel English and Korean.

## At a glance

Latest pass: 2026-12-07..14, which added 46 engines to the 38 of the 2026-11-17..22 pass: 84 engines, 79 of
them on all ten sets, every one measured alone on the same idle M3 Max 36 GB. The top 15 by the mean of the ten sets:

| # | engine | mean of 10 sets | median first-call p50 | measured | license (card) |
|---|---|---|---|---|---|
| 1 | Clef | 88.6% | 3,389 ms | 2026-11 | Apache-2.0 |
| 2 | StartLux-4B | 88.3% | 222 ms | 2026-11 | CC BY-NC 4.0 |
| 3 | **pplx-decider v1.3** | 88.2% | 722 ms | 2026-12 (new) | Apache-2.0 |
| 4 | **Decision3-flash** | 87.9% | 5,884 ms (CPU) | 2026-12 (new) | Apache-2.0 |
| 5 | **Decision3-mini** | 87.6% | 3,050 ms (CPU) | 2026-12 (new) | Apache-2.0 |
| 6 | Clef-flash | 87.3% | 982 ms | 2026-11 | Apache-2.0 |
| 7 | pplx-decider | 87.1% | 3,110 ms (CPU) | 2026-11 | Apache-2.0 |
| 8 | **Jeeves-9B†** | 86.7% | 5,985 ms (CPU) | 2026-12 (new) | Apache-2.0 |
| 9 | Winnow-12B | 86.5% | 1,037 ms | 2026-11 | Apache-2.0 |
| 10 | Decider-4B | 85.8% | 2,375 ms (CPU) | 2026-11 | Apache-2.0 |
| 11 | OpenJev | 85.5% | 1,559 ms | 2026-11 | CC BY-NC 4.0 |
| 12 | **Decision3-nano** | 85.2% | 1,133 ms (CPU) | 2026-12 (new) | Apache-2.0 |
| 13 | nimble-v3 | 85.2% | 12,733 ms (CPU) | 2026-11 | CC BY-NC 4.0 |
| 14 | OneJev-4B† | 85.1% | 377 ms | 2026-11 | Apache-2.0 |
| 15 | **Cygnet-12B** | 84.9% | 916 ms | 2026-12 (new) | Apache-2.0 |

**Bold** = added in the 2026-12 pass. `†` = some of its cells are in the engine's training data (see the Results
footnotes). `(CPU)` = ran on CPU here, so its latency does not compare with the Metal rows. Every engine is in
[Results](#results-m3-max-36-gb). StartLux-4B, OpenJev and nimble-v3 are non-commercial; the
license column is the model card's, not legal advice.

![Accuracy of every engine on every set, as a heatmap](docs/charts/accuracy.svg)

![Median first-call latency against mean accuracy, with the Pareto front](docs/charts/speed-vs-accuracy.svg)

- **Best per set:** StartLux-4B on transfer-v4 (87%) and typed-decisions (79%, level with OpenDecider-td's
  in-distribution 78%†), Clef-flash on BANKING77-20 (97%), clinc-oos (99.6%, level with Clef) and MASSIVE-ko (95%),
  pplx-decider on KLUE-YNAT (83%), Jev-Style 0.8B v3 on MASSIVE-en (97%†, level with eight engines, Jeff 96% the
  best without a `†`). Three sets have a 2026-12 engine at the top by count, none of them significantly ahead: Decision3-flash on
  KLUE-YNAT (86% vs pplx-decider's 83%, p = 0.200), Cygnet-12B on NSMC (90% vs OpenJev's 89%, p = 0.701) and
  OpenThai-SystemOne on MASSIVE-en (97%, p = 1.000 against Jev-Style 0.8B v3†). On typed-decisions
  Intern-Decision-4B (81%, training data not published) is ahead of StartLux-4B (p = 0.044, not after Holm).
- **Fastest at its accuracy (the dashed line):** Largha-150M, Ollaya, coba-400m, StartLux-0.8B (37 ms median
  first-call p50, 83.5%), d1-2B (68 ms, 84.1%), StartLux-4B, Clef. No engine is both faster and more accurate than
  these.
- **Ties:** many top-group gaps are 1-2 points and not significant; two engines differ only when the paired
  McNemar p is below 0.05 (see [FAQ](#faq)).
- **Outliers:** Decision 2.0, on an Ollaya main-branch build and on CPU: Lux 84.8%, Nox 83.7%, Eos 74.8%, Kai
  73.9%, Sol 69.0% (Sol picks the last of 20 options in 145 of 300 MASSIVE-en decisions). Tev1, Arbiter-4B, JevK5
  and JEV-9B refuse some of the sets (see caveats).

The charts are drawn from `bench/runs/<set>/report.md` by `uv run python bench/charts.py`.

## Quick picks

One line per need, each backed by a result below. Two engines count as different only when the paired McNemar
p is below 0.05 (see [FAQ](#faq)); treat close calls as ties.

| Need | Engine | Why |
|---|---|---|
| Most accurate, generalist | Kev-9B, Kev-4B, Winnow-E4B/12B, Decider-4B, pplx-decider, pplx-decider v1.3, Decision3-flash/mini, Drex v1.5, OpenJev, OneJev, StartLux-4B, Clef-flash or Clef | top group on most sets |
| Most accurate, commercial use | Clef, pplx-decider v1.3, Decision3-flash or Decision3-mini | Apache-2.0 on their cards and in the top five by the mean of the ten sets; StartLux-4B (second), OpenJev and nimble-v3 are CC BY-NC 4.0 |
| Best out-of-distribution transfer (transfer-v4) | StartLux-4B | 87% (665/764), ahead of pplx-decider's 84% (p < 0.001), most of it on the `emotion` source |
| Best typed-decisions | Intern-Decision-4B (81%, training data not published) or StartLux-4B (79%, not itemised); p = 0.044, not after Holm | OpenDecider-td (78%†), Largha-150M (87%†), Deem-4B (81%†) and Jeb-4B (80%†) trained on its train split; see caveats |
| Best Korean (NSMC + KLUE-YNAT) | pplx-decider, Winnow-12B or Decision3-flash | KLUE-YNAT 83% vs 79% (p = 0.111), NSMC 87% vs 88%; OpenJev's NSMC 89% is level with both. Decision3-flash leads KLUE-YNAT by count (86%, p = 0.200 against pplx-decider) and Cygnet-12B NSMC (90%, p = 0.701 against OpenJev) |
| Best clinc-oos (intents + out-of-scope) | Clef-flash or Clef | v2: 99.6% and 99.0% (p = 0.375), then StartLux-4B and OneJev-4B† (98.2%); 20 of 36 engines pick the intent right 95% of the time or more, so the in-scope / out-of-scope yes/no half separates them |
| Same in English and Korean (MASSIVE) | Clef-flash, Clef, Jev-Style 2B v4† or StartLux-4B | 93-96% on both, a gap of 0.3-1.3 points (p ≥ 0.42); Von, Ollaya-td and coba lose 55-66 points in Korean |
| Fast and accurate | StartLux-0.8B or d1-2B | on the Pareto front at 37 and 68 ms median first-call p50, mean of the 10 sets 83.5% and 84.1%, no `†` cell; Jev-Style 2B v4 (96 ms, 84.1%) has `†` cells (see caveats) |
| Fastest | Ollaya (`laya`) | 10.1-36.7 ms first-call p50 outside typed-decisions (Largha-150M, 7.7-11.2 ms, and Julia-1, 8.1-21.9 ms, are faster, at a 54.7% and 49% mean) |
| Best calibrated | Clef-flash | typed-decisions ECE 0.021, KL 0.220 |

Full tables, per-set caveats and McNemar results are in [Results](#results-m3-max-36-gb) and [FAQ](#faq).

## Do the authors' numbers reproduce?

Where an author publishes a typed-decisions score on the same 400-state test split, this bench gets within
1.7 points of it for ten of eleven engines. Julia-1 is the exception, 17 points below the figure its card measures
with its own harness. `†` = trained on typed-decisions' train split. The Ollaya library scores Decision3 by argmax
against each state's majority label; this bench grades each decision from the first timed call, so small gaps
are expected.

| engine | author's figure | source | this bench | gap (points) |
|---|---|---|---|---|
| Decision3-mini | 0.737 | [Ollaya library](https://ollaya.dev/library/d3) | 72.8% (1,457/2,000) | -0.9 |
| Decision3-flash | 0.712 | [Ollaya library](https://ollaya.dev/library/d3) | 71.2% (1,424/2,000) | 0.0 |
| Decision3-nano | 0.625 | [Ollaya library](https://ollaya.dev/library/d3) | 63.1% (1,262/2,000) | +0.6 |
| Decision3-lite | 0.526 | [Ollaya library](https://ollaya.dev/library/d3) | 53.6% (1,072/2,000) | +1.0 |
| Decision3-edge | 0.422 | [Ollaya library](https://ollaya.dev/library/d3) | 42.6% (852/2,000) | +0.4 |
| Sura-2B | 0.570 | Ollaya registry | 56.2% (1,124/2,000) | -0.8 |
| Sura-0.8B | 0.560 | Ollaya registry | 57.1% (1,142/2,000) | +1.1 |
| sysone-0.4B† | 0.8025 | [model card](https://huggingface.co/forward-metric/sysone-typed-decisions-0.4B) | 79.0% (1,581/2,000) | -1.2 |
| OpenDecider-td† | 0.794 | GGUF model card | 77.8% (1,555/2,000) | -1.7 |
| Ollaya-td† | 0.766 | upstream (Laya) | 75.2% (1,505/2,000) | -1.3 |
| Julia-1 | 0.7315 | [model card](https://huggingface.co/SupersonicLabs/Julia-1), its own harness | 55.9% (1,118/2,000) | -17.3 |

## Results (M3 Max 36 GB)

The latest pass is 2026-12-07..14 (46 engines added); the other 38 engines come from the 2026-11-17..22 pass. Both
ran through `bench/matrix.py` and `scripts/measure.sh`, one engine at a time on the same otherwise idle machine (no
other model server loaded). Rows are sorted by the unweighted mean of the ten sets, best first; the engines that
skipped a set come last. **Bold** = added in the 2026-12 pass.

- **Protocol:** the 30-item sets ran 3 reps; every other set ran 1 rep, plus a reversed-option call where the set
  has choice questions (all but NSMC). Accuracy is graded per decision (item x question) from each item's first
  timed call.
- **Full tables:** `bench/runs/<set>/report.md` has counts with 95% Wilson intervals, Brier, ECE, order-flip, the
  pairwise McNemar table and per-source breakdowns, rebuilt from the raw logs next to it by
  `bench/score.py <dir> --check`.
- **p values:** quoted per pair. With all 84 engines each set's McNemar table has up to 3,486 pairs, and its
  `p (Holm)` column adjusts for all of them: across the ten sets 22,132 of 34,900 pairs have p < 0.05 and 14,383
  keep it after the adjustment, so a claim quoted at 0.01 < p < 0.05 may not survive it. Prose written before the
  2026-12 pass counts 703 pairs per set (38 engines).
- **Reproducibility:** the 36 engines of the 2026-11-12..16 pass reproduced 352 of their 360 accuracy counts in the
  2026-11-17..22 pass (the other 8 are AnyJev's, by 1-3 decisions); per-engine first-call p50s moved by a median
  0.96-1.04x. Prose quotes the latencies of the pass it was written from, the tables below the latest.
- **Ollaya:** ran `laya`, which answers Korean input as `laya:multilingual` and English as `laya:en` (checked
  2026-11-17 on the Korean 30: `laya` and `laya:multilingual` give the logged answers, `laya:en` does not).
- Earlier interpretations are in `reports/`; the English-Korean comparison is `reports/2026-11-16-lang-gap.md`
  (2026-11 engines).

Accuracy, first timed call (`†` = the engine trained on a train split of data in this set):

| engine | English 30 | Korean 30 | BANKING77-20 | transfer-v4 | typed-decisions | NSMC | KLUE-YNAT | clinc-oos | MASSIVE-en | MASSIVE-ko |
|---|---|---|---|---|---|---|---|---|---|---|
| decisions | 105 | 105 | 300 | 764 | 2,000 | 300 | 300 | 500 | 300 | 300 |
| Clef | 90% | 91% | 96% | 83% | 72% | 87% | 78% | 99% | 95% | 94% |
| StartLux-4B | 87% | 89% | 93% | 87% | 79% | 87% | 77% | 98% | 94% | 93% |
| **pplx-decider v1.3** | 91% | 92% | 90% | 84% | 72% | 86% | 82% | 97% | 96% | 91% |
| **Decision3-flash** | 89% | 85% | 95% | 84% | 71% | 87% | 86% | 98% | 93% | 91% |
| **Decision3-mini** | 88% | 85% | 94% | 84% | 73% | 83% | 86% | 98% | 94% | 92% |
| Clef-flash | 86% | 85% | 97% | 82% | 71% | 86% | 77% | 100% | 96% | 95% |
| pplx-decider | 87% | 85% | 91% | 84% | 71% | 87% | 83% | 97% | 96% | 92% |
| **Jeeves-9B** | 85% | 88% | 90%† | 82% | 79%† | 87% | 74% | 98%† | 95%† | 91% |
| Winnow-12B | 91% | 91% | 84% | 83% | 71% | 88% | 79% | 98% | 92% | 88% |
| Decider-4B | 90% | 93% | 90% | 80% | 68% | 83% | 71% | 97% | 95% | 92% |
| OpenJev | 88% | 88% | 82% | 83% | 70% | 89% | 77% | 96% | 94% | 90% |
| **Decision3-nano** | 83% | 88% | 92% | 82% | 63% | 84% | 81% | 98% | 94% | 89% |
| nimble-v3 | 92% | 94% | 89% | 77% | 66% | 84% | 78% | 96% | 89% | 86% |
| OneJev-4B | 89% | 90% | 90%† | 76% | 67% | 82% | 78% | 98%† | 92% | 87% |
| **Cygnet-12B** | 90% | 87% | 82% | 82% | 67% | 90% | 75% | 96% | 91% | 89% |
| **Decision2-Lux** | 87% | 87% | 90% | 78% | 70% | 85% | 80% | 96% | 89% | 87% |
| **Wald-4B** | 83% | 88% | 87% | 82% | 70% | 83% | 75% | 96% | 92% | 90% |
| Drex v1.5 | 90% | 88% | 90% | 79% | 65% | 86% | 75% | 97% | 89% | 87% |
| **GLiClass-v4-9B** | 89% | 91% | 86% | 77% | 64% | 84% | 79% | 94% | 92% | 88% |
| **Credence-E4B-cal** | 90% | 90% | 85% | 76% | 73% | 84% | 74% | 95% | 90% | 88% |
| **Jeb-4B** | 89% | 90% | 76% | 79% | 80%† | 82% | 75% | 96% | 90% | 87% |
| **Jeb-9B** | 86% | 90% | 74% | 77% | 79%† | 85% | 75% | 95% | 92%† | 89% |
| **Strands-E4B** | 87% | 85% | 89%† | 74%† | 70% | 89% | 76% | 97%† | 90% | 87% |
| Kev-9B | 89% | 87% | 90%† | 81% | 69% | 87% | 73% | 94% | 87% | 86% |
| **d1-2B** | 91% | 88% | 89% | 80% | 65% | 82% | 66% | 96% | 93% | 90% |
| Jev-Style 2B v4 | 88% | 89% | 89%† | 75% | 66% | 79% | 71% | 97%† | 95%† | 94%† |
| **Credence-E4B** | 90% | 88% | 84% | 75% | 72% | 84% | 74% | 95% | 90% | 88% |
| **d1-3B** | 89% | 88% | 91% | 76% | 67% | 80% | 71% | 97% | 94% | 88% |
| **Decision2-Nox** | 86% | 87% | 88% | 77% | 67% | 84% | 77% | 97% | 89% | 86% |
| Decider-2B | 84% | 88% | 91% | 73% | 60% | 83% | 73% | 97% | 96% | 91% |
| **StartLux-0.8B** | 85% | 85% | 92% | 76% | 72% | 77% | 66% | 96% | 96% | 89% |
| Winnow-E4B | 89% | 86% | 81% | 77% | 73% | 84% | 74% | 95% | 90% | 86% |
| **Deem-4B** | 87% | 89% | 79% | 77% | 81%† | 82% | 76% | 91% | 86%† | 80% |
| Kev-4B | 89% | 87% | 89%† | 80% | 67% | 83% | 74% | 90% | 87% | 81% |
| **Intern-Decision-4B** | 84% | 90% | 76% | 76% | 81% | 81% | 74% | 93% | 88% | 84% |
| **StandardOne-8B** | 86% | 84% | 84%† | 79%† | 63% | 82% | 77% | 93%† | 90%† | 88% |
| **Decision3-lite** | 85% | 80% | 92% | 76% | 54% | 80% | 79% | 97% | 94% | 86% |
| lev | 76% | 76% | 91%† | 78% | 63% | 86% | 76% | 96%† | 88% | 86% |
| OpenDecider-td | 83% | 80% | 74% | 76%† | 78%† | 83% | 75% | 94%† | 86% | 84% |
| **Strands-2B** | 80% | 79% | 88%† | 72%† | 62% | 84% | 76%† | 94%† | 91%† | 85% |
| Rizzo Flow 4B | 89% | 86% | 73% | 78%† | 64% | 79% | 69% | 93% | 90% | 87% |
| AnyJev L0 | 81% | 84% | 80% | 75% | 63% | 81% | 75% | 93% | 87% | 84% |
| Jev-Style 0.8B v3 | 82% | 80% | 66% | 69%† | 76%† | 78% | 62% | 96%† | 97%† | 93%† |
| **Strands-E2B** | 72% | 76% | 88%† | 72%† | 65% | 86% | 75% | 94%† | 89% | 80% |
| **GLiClass-v4-2B** | 89% | 87% | 83% | 69% | 57% | 79% | 74% | 79% | 93% | 85% |
| AnyJev raw | 82% | 83% | 75% | 75% | 61% | 81% | 75% | 90% | 87% | 81% |
| **StandardOne-3B** | 83% | 83% | 77%† | 73%† | 60% | 77% | 71% | 92%† | 86%† | 79% |
| **Decision3-edge** | 84% | 72% | 91% | 65% | 43% | 74% | 77% | 98% | 93% | 79% |
| Jeff-Qwen3.5-0.8B | 83% | 84% | 57% | 67% | 50% | 72% | 69% | 91% | 96% | 88% |
| **Intern-Decision-2B** | 77% | 78% | 72% | 67% | 79% | 81% | 67% | 85% | 75% | 76% |
| **gutsy-0.8b** | 84% | 76% | 65% | 68% | 52% | 76% | 67% | 89%† | 94%† | 85% |
| **Decima-base** | 83% | 77% | 88% | 52% | 49%* | 79% | 62% | 80% | 95%† | 90%† |
| **OpenThai-SystemOne** | 82% | 75% | 68% | 63%† | 56% | 69% | 64% | 96% | 97% | 83% |
| Jeff-Qwen3.5-2B | 64% | 75% | 65% | 69%† | 52% | 79% | 74% | 85% | 96% | 90% |
| **Decima-small** | 88% | 72% | 91%† | 48% | 46% | 71% | 62% | 82%† | 96%† | 91%† |
| **Decision2-Eos** | 82% | 79% | 88% | 61% | 44% | 76% | 77% | 93% | 78% | 70% |
| Sura-2B | 84% | 82% | 71% | 56% | 56% | 77% | 66% | 85% | 84% | 82% |
| **Decision2-Kai** | 72% | 71% | 86% | 63% | 50% | 76% | 72% | 91% | 81% | 77% |
| **snap1-2b** | 86% | 86% | 70%† | 68%† | 66% | 75% | 62%† | 79%† | 74%† | 69% |
| Kev-0.8B | 75% | 75% | 88%† | 65% | 46% | 80% | 63% | 84% | 81% | 74% |
| **Decima-agent** | 83% | 65% | 85% | 53% | 47% | 71% | 53% | 76% | 93%† | 85%† |
| **Intern-Decision-0.8B** | 74% | 76% | 66% | 63% | 76% | 79% | 69% | 74% | 68% | 65% |
| Decision-Eos | 75% | 72% | 80% | 59% | 49% | 79% | 63% | 77% | 76% | 73% |
| Sura-0.8B | 82% | 74% | 65% | 57% | 57% | 75% | 62% | 80% | 80% | 70% |
| **Decision2-Sol** | 82% | 85% | 85% | 64% | 55% | 77% | 69% | 82% | 45% | 45% |
| bev-decider-0.4B | 75% | 73% | 67%† | 60% | 43% | 71% | 49% | 80%† | 78%† | 64% |
| d1-omni | 85% | 45% | 90% | 67% | 54% | 48% | 25% | 80% | 91% | 59% |
| **NLI-DeBERTa-v3-L** | 71% | 69% | 81%† | 58%† | 54% | 53% | 37% | 70% | 81%† | 58% |
| coba-400m | 80% | 56% | 77% | 60% | 60%* | 50% | 35% | 81% | 85% | 30% |
| Ollaya | 75% | 66% | 60% | 63% | 36%* | 56% | 43% | 88% | 69% | 47% |
| coba-1b | 82% | 50% | 76% | 62% | 59%* | 52% | 19% | 85% | 85% | 27% |
| Ollaya-td | 80% | 45% | 64% | 63% | 75%† | 53% | 19% | 88% | 69% | 11% |
| **NLI-ModernBERT-L** | 79% | 48% | 82%† | 61%† | 51% | 51% | 14% | 70% | 81%† | 14% |
| **GLiClass-large** | 68% | 67% | 79% | 57% | 47% | 54% | 12% | 73% | 69% | 24% |
| **Largha-150M** | 56% | 57% | 65% | 49% | 87%†* | 54% | 30% | 71% | 46% | 33% |
| Von | 73% | 49% | 80%† | 69%† | 43% | 51% | 15% | 77% | 69% | 3% |
| Julia-1 | 52% | 42% | 84% | 52% | 56% | 50% | 24% | 64% | 38% | 28% |
| **sysone-0.4B** | 68% | 51% | 46% | 55% | 79%† | 51% | 11% | 55% | 30% | 3% |
| CLM-8B | 39% | 41% | 20% | 45% | 36% | 49% | 10% | 45% | 30% | 23% |
| **Arbiter-4B** | failed | failed | failed | 68%* | failed | 82% | 69% | failed | failed | failed |
| JEV-9B | 83% | 86% | failed | 80% | 66% | 80% | 73% | failed | failed | failed |
| JevK5 | 90% | 88% | failed | 76% | 65% | 82% | 74% | failed | failed | failed |
| **Tev1-0.8B** | 76% | 76% | failed | 66% | 51% | 80% | 68% | failed | failed | failed |
| **Tev1-4B** | 90% | 87% | failed | 79% | 69% | 83% | 76% | failed | failed | failed |

`†`: Kev (all three sizes) trained on BANKING77's train split, and Jeff on PAWS's. Ollaya-td's card names
the four typed-decisions workflows as its fine-tuning data. OpenDecider-td's card lists typed-decisions' train split,
`clinc/clinc_oos` and PAWS (transfer-v4's `paws` source) among its training sets. PAWS's test split is 80 of
transfer-v4's 764 decisions. lev's card lists `banking77` and `clinc_oos` among its 26 training datasets, and OneJev-Data `clinc/clinc_oos` (206 rows) and `legacy-datasets/banking77` (142 rows) among its 127 sources. Von's card lists Banking77 and dair-ai/emotion in its training corpus without naming
the split; transfer-v4's `emotion` source (116 decisions) is dair-ai/emotion. Jev-Style 0.8B v3's data includes
typed-decisions, DAIR Emotion and CLINC150, and Jev-Style 2B v4's BANKING77 and CLINC150; both train on MASSIVE's
train split in locales that include en and ko (MASSIVE-en and -ko are built from the test split, so no item
overlaps). Rizzo Flow 4B trains on jev-bench's PAWS train split. bev-decider's `bev-decision` lists BANKING77, CLINC150 and
MASSIVE among its English sources (MASSIVE-ko is not marked). An engine without a mark either did not train on the set or does not publish its training
data (Winnow, Laya, CLM, Clef, Clef-flash, Decider, Decision-Eos, JevK5, pplx-decider, coba, Nimble, Drex, d1-omni, OpenJev, Julia-1, StartLux, JEV-9B). See the training table below.
`*`: of 1,965 graded decisions; coba and Ollaya refused 7 typed-decisions states longer than their context
(`STATE_TRUNCATED`: 512 tokens for coba, `laya:en` for Ollaya), so 35 decisions have no answer. `failed`: JevK5
and JEV-9B refuse the four 20-option sets (see caveats).

The 2026-12 rows: `†` follows each engine's card. Largha-150M, sysone, Jeb-4B and Deem-4B list typed-decisions'
train split (Largha's card says one of its earlier scores came from a partly seen split); Jeb-9B lists
typed-decisions and MASSIVE, Jeeves-9B typed-decisions, MASSIVE, BANKING77 and CLINC150. snap and Strands-2B train on
`tasksource/tasksource-jev-typed-decisions`, which bundles the train splits of BANKING77, CLINC150, KLUE-YNAT,
MASSIVE (en) and PAWS but not typed-decisions. Strands-E2B and -E4B list BANKING77, CLINC150 and PAWS (emotion and
MASSIVE for calibration and evaluation only), StandardOne BANKING77, CLINC150, PAWS and MASSIVE. The two NLI
cross-encoders' final runs add up to 500 examples per class from 28 datasets, banking77, massive and dair-ai's emotion
among them. Decima-small lists BANKING77, CLINC150 and MASSIVE in en and ko, Decima-base and -agent MASSIVE; gutsy
CLINC150 and MASSIVE; Deem-4B MASSIVE-en; OpenThai PAWS; Tev1 3,000 BANKING77 examples. A card that names MASSIVE
without its locales is marked on MASSIVE-en only. Not published: Decision 2.0, Decision3, d1, Intern-Decision,
pplx-decider v1.3, Wald, StartLux-0.8B, Arbiter, Credence, Cygnet (Gemma 4 12B as released) and GLiClass (BANKING77
and CLINC150 appear only in its zero-shot tables). `*`: Largha-150M (1,935 graded) and Decima-base (1,965) refused
typed-decisions states longer than their context with `STATE_TRUNCATED`, and Arbiter-4B 40 transfer-v4 decisions
(724 graded). `failed`: Tev1 refuses an option without a description and Arbiter-4B a score question without
exactly six levels (see caveats).

First-call p50, ms:

| engine | English 30 | Korean 30 | BANKING77-20 | transfer-v4 | typed-decisions | NSMC | KLUE-YNAT | clinc-oos | MASSIVE-en | MASSIVE-ko |
|---|---|---|---|---|---|---|---|---|---|---|
| Clef | 3292.1 | 3391.0 | 3971.0 | 1848.9 | 7566.1 | 1351.9 | 2377.4 | 3387.0 | 3584.4 | 3570.5 |
| StartLux-4B | 478.5 | 471.3 | 254.0 | 176.9 | 2054.5 | 117.1 | 217.4 | 213.9 | 222.7 | 220.8 |
| **pplx-decider v1.3** | 1344.3 | 1350.7 | 747.0 | 531.8 | 5912.9 | 361.2 | 602.3 | 616.2 | 721.2 | 722.4 |
| **Decision3-flash** | 13400.3 | 15816.0 | 6084.3 | 4713.9 | 59429.6 | 3239.6 | 4558.5 | 5879.1 | 5882.7 | 5885.5 |
| **Decision3-mini** | 6732.2 | 7923.0 | 3138.5 | 2429.4 | 32994.0 | 1991.2 | 2374.0 | 3046.8 | 3049.7 | 3050.2 |
| Clef-flash | 876.1 | 992.7 | 1141.2 | 523.2 | 2150.6 | 390.0 | 676.5 | 972.2 | 1030.8 | 1035.4 |
| pplx-decider | 2820.6 | 3113.3 | 3115.6 | 2420.9 | 7705.7 | 1731.0 | 2422.9 | 3106.6 | 3112.8 | 3113.6 |
| **Jeeves-9B** | 10313.3 | 10372.0 | 8920.5 | 4687.8 | 62492.8 | 1928.1 | 6011.3 | 5898.7 | 5958.2 | 5956.1 |
| Winnow-12B | 1213.9 | 1246.9 | 1223.2 | 716.9 | 3102.1 | 605.0 | 913.1 | 1019.8 | 1034.9 | 1039.5 |
| Decider-4B | 8271.2 | 8289.1 | 3122.0 | 1726.4 | 55502.6 | 1012.6 | 2374.7 | 2373.2 | 2375.0 | 2375.2 |
| OpenJev | 2952.3 | 3024.4 | 1808.1 | 1064.6 | 14100.6 | 795.1 | 1303.4 | 1545.0 | 1559.4 | 1557.7 |
| **Decision3-nano** | 2503.8 | 2901.9 | 1132.9 | 847.9 | 9855.3 | 583.3 | 863.8 | 1124.9 | 1133.0 | 1132.5 |
| nimble-v3 | 39465.6 | 48944.1 | 16608.5 | 6126.4 | 133122.4 | 4943.3 | 8034.1 | 12803.2 | 12662.9 | 12583.0 |
| OneJev-4B | 739.9 | 764.9 | 463.5 | 307.6 | 1256.0 | 218.2 | 348.3 | 370.1 | 377.2 | 377.2 |
| **Cygnet-12B** | 1931.6 | 2081.4 | 1033.7 | 702.8 | 7463.2 | 571.3 | 801.5 | 899.6 | 914.5 | 917.5 |
| **Decision2-Lux** | 11675.8 | 13434.8 | 10365.7 | 4652.3 | 68066.9 | 3754.9 | 6937.7 | 10209.9 | 10215.6 | 8591.8 |
| **Wald-4B** | 791.4 | 1104.1 | 418.5 | 322.7 | 3463.8 | 167.5 | 270.6 | 266.4 | 272.6 | 271.9 |
| Drex v1.5 | 824.9 | 806.1 | 503.2 | 307.6 | 3890.9 | 220.8 | 361.3 | 355.7 | 418.2 | 418.4 |
| **GLiClass-v4-9B** | 5907.2 | 5951.8 | 5300.8 | 3617.6 | 51904.0 | 2259.2 | 3845.6 | 3802.9 | 3815.4 | 3815.3 |
| **Credence-E4B-cal** | 483.7 | 495.7 | 448.9 | 275.5 | 1187.3 | 231.2 | 341.9 | 385.4 | 392.6 | 394.3 |
| **Jeb-4B** | 552.9 | 536.0 | 289.6 | 206.6 | 2278.5 | 134.1 | 237.8 | 235.2 | 240.8 | 242.4 |
| **Jeb-9B** | 943.5 | 1001.5 | 517.6 | 371.5 | 4101.7 | 233.3 | 436.0 | 425.8 | 435.4 | 437.1 |
| **Strands-E4B** | 5827.1 | 5843.2 | 3441.6 | 2646.1 | 30953.3 | 1848.4 | 2599.5 | 2603.2 | 3093.5 | 3095.9 |
| Kev-9B | 427.0 | 401.0 | 494.7 | 291.6 | 1355.4 | 248.8 | 371.1 | 341.2 | 349.6 | 360.9 |
| **d1-2B** | 71.4 | 82.0 | 84.6 | 58.5 | 299.2 | 40.2 | 67.3 | 66.1 | 66.6 | 67.9 |
| Jev-Style 2B v4 | 134.5 | 132.2 | 110.6 | 79.7 | 354.7 | 64.3 | 88.1 | 94.9 | 96.3 | 96.5 |
| **Credence-E4B** | 418.6 | 437.7 | 481.3 | 269.2 | 1180.1 | 231.6 | 340.8 | 383.7 | 393.0 | 392.8 |
| **d1-3B** | 248.7 | 256.2 | 159.6 | 99.2 | 1246.5 | 64.2 | 109.9 | 108.9 | 109.6 | 110.7 |
| **Decision2-Nox** | 5898.4 | 6757.2 | 5351.7 | 2419.7 | 28686.7 | 1691.1 | 3043.1 | 4408.5 | 4412.5 | 4413.1 |
| Decider-2B | 3070.0 | 3123.3 | 1172.8 | 633.0 | 18862.5 | 410.9 | 1044.5 | 1044.2 | 1046.3 | 889.2 |
| **StartLux-0.8B** | 87.7 | 84.0 | 47.0 | 32.6 | 347.9 | 20.5 | 36.7 | 36.2 | 37.0 | 37.2 |
| Winnow-E4B | 475.8 | 489.5 | 471.6 | 279.6 | 1217.8 | 242.1 | 354.4 | 400.9 | 403.0 | 404.4 |
| **Deem-4B** | 2430.2 | 2481.9 | 2346.5 | 1727.7 | 5820.3 | 1469.5 | 1925.8 | 2007.6 | 2044.7 | 2046.7 |
| Kev-4B | 225.2 | 224.7 | 245.9 | 171.0 | 726.1 | 136.4 | 210.2 | 179.8 | 187.4 | 191.9 |
| **Intern-Decision-4B** | 550.7 | 535.3 | 551.4 | 395.8 | 1169.1 | 361.8 | 452.5 | 472.0 | 477.4 | 478.0 |
| **StandardOne-8B** | 384.5 | 432.4 | 465.9 | 215.9 | 1494.7 | 154.9 | 358.2 | 351.6 | 363.3 | 362.2 |
| **Decision3-lite** | 1032.3 | 1284.2 | 490.5 | 375.3 | 4029.0 | 261.2 | 376.0 | 485.6 | 487.9 | 488.0 |
| lev | 786.9 | 845.3 | 702.6 | 361.7 | 3078.8 | 169.7 | 570.3 | 567.4 | 569.9 | 573.6 |
| OpenDecider-td | 317.1 | 359.4 | 232.4 | 135.3 | 906.3 | 98.3 | 231.0 | 191.2 | 194.6 | 195.4 |
| **Strands-2B** | 2202.0 | 2036.0 | 1191.7 | 898.9 | 9139.5 | 618.3 | 910.9 | 909.7 | 909.4 | 909.4 |
| Rizzo Flow 4B | 451.1 | 537.1 | 442.6 | 314.5 | 1059.5 | 280.1 | 390.6 | 360.9 | 365.8 | 392.4 |
| AnyJev L0 | 740.1 | 843.6 | 6392.2 | 471.1 | 1842.6 | 310.7 | 2040.0 | 4655.3 | 5083.1 | 4803.3 |
| Jev-Style 0.8B v3 | 111.1 | 110.9 | 78.7 | 43.3 | 470.7 | 30.3 | 58.0 | 56.1 | 59.3 | 59.1 |
| **Strands-E2B** | 2886.1 | 2895.0 | 1736.3 | 1334.5 | 14896.4 | 941.6 | 1315.0 | 1315.0 | 1316.1 | 1317.4 |
| **GLiClass-v4-2B** | 1157.4 | 1101.5 | 963.5 | 610.7 | 8997.5 | 323.7 | 675.3 | 666.1 | 666.4 | 664.4 |
| AnyJev raw | 476.2 | 577.1 | 457.3 | 265.6 | 1268.8 | 165.1 | 398.1 | 386.2 | 396.6 | 399.3 |
| **StandardOne-3B** | 215.2 | 231.7 | 191.0 | 99.6 | 696.9 | 73.5 | 158.8 | 152.8 | 160.4 | 160.7 |
| **Decision3-edge** | 486.9 | 559.3 | 229.5 | 174.3 | 1885.1 | 120.8 | 175.6 | 226.6 | 228.0 | 228.3 |
| Jeff-Qwen3.5-0.8B | 97.5 | 101.2 | 51.1 | 37.0 | 381.4 | 27.3 | 39.0 | 45.3 | 46.7 | 47.2 |
| **Intern-Decision-2B** | 259.3 | 258.8 | 241.3 | 177.7 | 482.5 | 166.6 | 200.5 | 205.6 | 207.9 | 209.1 |
| **gutsy-0.8b** | 265.9 | 277.2 | 385.6 | 152.4 | 775.9 | 102.1 | 199.8 | 312.4 | 319.7 | 321.9 |
| **Decima-base** | 140.1 | 211.6 | 195.4 | 77.6 | 1062.4 | 41.2 | 131.5 | 182.7 | 184.2 | 185.7 |
| **OpenThai-SystemOne** | 56.5 | 62.4 | 63.8 | 51.0 | 158.9 | 40.0 | 56.7 | 54.1 | 54.6 | 54.7 |
| Jeff-Qwen3.5-2B | 197.5 | 196.8 | 101.4 | 79.2 | 831.9 | 61.4 | 88.3 | 103.7 | 104.9 | 105.8 |
| **Decima-small** | 45.5 | 47.9 | 59.2 | 26.2 | 240.2 | 12.8 | 30.9 | 52.4 | 55.6 | 55.8 |
| **Decision2-Eos** | 915.4 | 1052.2 | 835.3 | 375.3 | 4095.1 | 260.4 | 486.3 | 708.9 | 717.5 | 716.7 |
| Sura-2B | 977.2 | 1130.5 | 1133.7 | 855.4 | 2841.7 | 577.9 | 855.2 | 1122.3 | 1127.4 | 1129.4 |
| **Decision2-Kai** | 628.5 | 740.3 | 583.5 | 239.1 | 3108.9 | 155.6 | 381.9 | 502.5 | 516.7 | 526.5 |
| **snap1-2b** | 265.9 | 285.1 | 149.7 | 149.0 | 1155.4 | 91.1 | 130.5 | 131.7 | 148.5 | 148.6 |
| Kev-0.8B | 44.8 | 45.6 | 45.7 | 33.9 | 131.4 | 25.7 | 39.7 | 32.8 | 34.5 | 34.7 |
| **Decima-agent** | 140.1 | 219.8 | 196.3 | 77.4 | 1062.3 | 41.4 | 131.2 | 182.9 | 184.1 | 186.0 |
| **Intern-Decision-0.8B** | 174.1 | 175.6 | 151.3 | 121.8 | 283.1 | 116.5 | 131.4 | 134.1 | 136.5 | 136.7 |
| Decision-Eos | 925.3 | 1214.1 | 834.5 | 378.2 | 4119.0 | 262.6 | 490.1 | 718.8 | 723.0 | 720.3 |
| Sura-0.8B | 429.8 | 486.2 | 485.3 | 374.0 | 1189.9 | 261.4 | 374.7 | 484.0 | 485.0 | 484.6 |
| **Decision2-Sol** | 2146.5 | 2531.0 | 1972.7 | 862.0 | 9941.9 | 598.8 | 1138.5 | 1677.8 | 1701.5 | 1707.6 |
| bev-decider-0.4B | 61.3 | 68.4 | 52.7 | 37.9 | 239.8 | 31.3 | 48.1 | 47.3 | 48.0 | 48.8 |
| d1-omni | 236.6 | 316.3 | 179.0 | 101.0 | 1694.9 | 66.3 | 162.9 | 141.1 | 149.4 | 153.6 |
| **NLI-DeBERTa-v3-L** | 373.8 | 663.9 | 860.1 | 245.6 | 3933.0 | 56.1 | 495.4 | 683.1 | 699.5 | 815.8 |
| coba-400m | 39.8 | 101.6 | 31.6 | 22.9 | 255.3 | 21.6 | 42.6 | 23.4 | 23.1 | 28.3 |
| Ollaya | 36.7 | 19.6 | 28.3 | 21.0 | 242.6 | 10.1 | 13.0 | 22.6 | 22.1 | 11.5 |
| coba-1b | 102.5 | 257.2 | 77.1 | 52.8 | 640.9 | 53.1 | 107.8 | 57.0 | 56.4 | 70.6 |
| Ollaya-td | 304.9 | 812.9 | 180.3 | 124.0 | 2036.5 | 118.1 | 375.4 | 148.3 | 149.4 | 167.4 |
| **NLI-ModernBERT-L** | 32.9 | 89.1 | 72.5 | 26.1 | 577.0 | 18.2 | 79.9 | 59.0 | 66.8 | 102.5 |
| **GLiClass-large** | 225.0 | 383.6 | 156.8 | 98.8 | 1584.0 | 59.1 | 197.9 | 131.3 | 134.1 | 137.6 |
| **Largha-150M** | 9.7 | 11.2 | 8.9 | 8.4 | 57.3 | 7.7 | 9.0 | 8.9 | 8.6 | 8.6 |
| Von | 98.4 | 129.5 | 32.1 | 27.3 | 370.7 | 41.5 | 50.0 | 28.0 | 27.7 | 29.2 |
| Julia-1 | 21.2 | 21.9 | 9.3 | 8.6 | 92.7 | 8.1 | 8.9 | 8.9 | 8.9 | 9.1 |
| **sysone-0.4B** | 46.9 | 74.2 | 34.4 | 27.9 | 185.9 | 26.7 | 40.9 | 31.4 | 31.6 | 34.3 |
| CLM-8B | 222.3 | 264.5 | 111.4 | 136.1 | 738.5 | 138.3 | 144.1 | 136.3 | 102.0 | 117.5 |
| **Arbiter-4B** | failed | failed | failed | 1490.0 | failed | 887.4 | 2091.9 | failed | failed | failed |
| JEV-9B | 1282.2 | 1265.6 | failed | 445.6 | 6510.0 | 249.5 | 653.3 | failed | failed | failed |
| JevK5 | 584.6 | 615.7 | failed | 280.7 | 2556.6 | 173.9 | 324.5 | failed | failed | failed |
| **Tev1-0.8B** | 95.3 | 91.9 | failed | 39.3 | 201.0 | 29.0 | 52.7 | failed | failed | failed |
| **Tev1-4B** | 394.0 | 350.1 | failed | 167.2 | 1181.0 | 130.1 | 278.9 | failed | failed | failed |

<details><summary>Runtimes, training data and caveats (click to expand)</summary>

Decider-4B, Decider-2B, Decision-Eos and Ollaya-td ran on CPU (F32, ONNX) in Ollaya's runner on this machine (the
Ollaya server log records `device=cpu` for each load), so their latencies compare runtimes as much as models, like the
llama.cpp rows. pplx-decider and nimble-v3 ran the same way (CPU, fp32, ONNX) in Ollaya 0.18.0, which is why
nimble-v3, a 9B, takes 4.7-137 s per first call here. Sura-2B, Sura-0.8B and d1-omni ran on CPU in Ollaya 0.18.0
too. The other Ollaya rows ran on Metal: Laya and coba on MLX, Winnow and JevK5 on llama.cpp (Q8_0). Drex ran on
Metal in Nace's llama.cpp fork, OpenDecider-td on Metal in Ollama, and OpenJev, lev and Julia-1 on Metal in
llama.cpp b11403, like the Clefs. StartLux-4B ran on Metal in MLX (8-bit), OneJev-4B on Metal in llama.cpp b12282. The two Jev-Styles ran on Metal
in MLX (bf16), Rizzo Flow 4B on Metal in its own llama.cpp b11081 build. JEV-9B ran on Metal (MPS, bf16) in
`transformers` 5.17.0 and `peft` 0.21.0 through `serve/jev_server.py`, bev-decider on Metal (MPS, bf16) in
`bev-decider serve` 0.2.1.

In the 2026-12 pass Decision 2.0 ran on CPU (fp32, ONNX) in an Ollaya main-branch build (`0.0.0-dev.cd1022e`), and
Arbiter-4B, the Strands, Decision3, Decima, NLI-DeBERTa, GLiClass and Jeeves-9B on CPU (fp32, ONNX) in Ollaya 0.18.0
(the server logs record `device=cpu`). Largha-150M and NLI-ModernBERT ran on Metal in MLX (fp32), snap, Credence, Jeb
and Cygnet-12B on Metal in llama.cpp (Q8_0), both in Ollaya 0.18.0. Tev1 ran in Ollama 0.40.21. d1 and StandardOne
ran on Metal in llama.cpp b13043, Wald-4B in its own server over the same build, gutsy and Deem-4B in their own
servers on CPU llama.cpp (`n_gpu_layers` 0), StartLux-0.8B on Metal in MLX (8-bit), and Intern-Decision (bf16),
pplx-decider v1.3 (bf16), sysone and OpenThai (float32) on Metal (MPS) through `serve/predict_server.py`.

What each engine was trained on, as far as its authors publish it:

| engine | this repo's sets in its training data | source |
|---|---|---|
| Kev (all three sizes) | BANKING77 train split. Of transfer-v4's sources, Kev never trained on the six public ones. The two held-out policy structures come from the kind of policy data it trains on | model cards (`datasets`, transfer-v4 description), `kev/data.py` `TRAINABLE` |
| Jeff | PAWS `labeled_final` train split. transfer-v4's `paws` source (80 decisions) is that dataset's test split. None of the other sets is in its source list | `docs/data-sources.md` and `src/jeff/data.py` at `f0678829`, `kev/data.py` (`paws`: train, test) |
| AnyJev | none: training-free, Qwen3-8B as released | AnyJev README |
| Von | Banking77 and dair-ai/emotion (split not named), among about 290k decisions; "no JevBench item" | `wfzyx/von` model card, Training data |
| Clef-flash, Clef | unknown: post-trained from Qwen3.5-9B and Qwen3.8-27B, data not published | `Cloudflare/clef-flash` and `Cloudflare/clef` model cards |
| Winnow (E4B, 12B), Laya, CLM | unknown | |
| Decider-4B, Decider-2B, Decision-Eos | unknown: Mapika's Qwen3.5 decoders and the vLLM Semantic Router contributors' Decision 1.0 Eos; training data not published here | Ollaya registry entries |
| Ollaya-td | the four typed-decisions workflows (0.766 accuracy claimed upstream) | `convaiinnovations/laya-typed-decisions` model card |
| JevK5 | unknown | |
| pplx-decider | unknown: distilled from Perplexity's 27B decision models, data not published | Ollaya registry entry |
| coba (400m, 1b) | none named: distilled from pplx-decider:flash's answers; the in-domain ternary tags, trained on ten public benchmark train splits, are not measured here | Ollaya registry entry |
| nimble-v3 | unknown: contrastive pairs curated by Bespoke Labs ("we did not distill from Jev") | `bespokelabsai/nimble` README |
| Drex v1.5 | unknown: post-trained from MiMo-V2.6-Distill-Qwen-9B, data not published | `nace-ai/drex-v1.5` model card |
| OpenDecider-td | typed-decisions train split, `clinc/clinc_oos`, `go_emotions`, PAWS, among others; the typed-decisions test split "was never used for training" | `manjunathshiva/opendecider-small-td` model card (`datasets`) |
| d1-omni | unknown: post-trained from LFM2.5-Encoder-350M, data not published | `LiquidAI/d1-omni-600M` model card |
| OpenJev | unknown: fine-tuned from an unnamed base, training sets not listed; its own test sets "held out from our fine-tuning" | `openjev/openjev` model card |
| lev | `banking77` and `clinc_oos` (intent detection), among 200,000 examples from 26 public datasets; the build refuses S1Bench subsets | `interfaze-ai/lev` model card, Training |
| Julia-1 | unknown: "decision-format examples" from a private pipeline; typed-decisions is named only as its evaluation set | `SupersonicLabs/Julia-1` model card |
| StartLux-4B | unknown: about 2.7 million decision examples, then 1.7 million more for the bidirectional stage; sources not listed | `startlux-models/StartLux-Decision-v1.1-4B-Instant` model card, arXiv 2610.17309 abstract |
| OneJev-4B | `clinc/clinc_oos` (206 rows) and `legacy-datasets/banking77` (142 rows), among 127 public sources; none of transfer-v4's, typed-decisions' or the Korean sets' sources is listed (`typed-decisions-synth` is a separate synthetic set) | `OmniJev/OneJev-Data` README and `licenses.csv` |
| Jev-Style 0.8B v3 | typed-decisions, DAIR Emotion (transfer-v4's `emotion` source) and CLINC150, plus MASSIVE's train split in 14 locales including en and ko | model card, `figures/multilingual.data.json` |
| Jev-Style 2B v4 | BANKING77 and CLINC150, plus MASSIVE's train split (it reuses 370,318 rows of the v3 pool, which covers en and ko) | model card |
| Rizzo Flow 4B | jev-bench's PAWS train split (transfer-v4's `paws` source is PAWS's test split) | model card |
| JEV-9B | unknown: distilled from TypeSafe Jev 1.13's output distributions on `SargeDev/jev-distill-corpus-v3`; that corpus's sources are not checked against these sets here | `autotrust/JEV-9B` model card |
| bev-decider-0.4B | BANKING77, CLINC150 and MASSIVE (its "support and intent routing" domain), among other public English sets; the card says no benchmark test items were used | `avbiswas/bev-decision` dataset card, `avbiswas/bev-decider-0.4B` model card |
| Sura (2B, 0.8B) | none of the benchmarks' datasets ("zero-shot"): distilled from pplx-decider:flash on about 340,000 permissively licensed questions, coba's zero-shot data | Ollaya registry entry |
| 2026-12 engines (46) | per engine in the note under the accuracy table: the train splits each card names, from the training-data sections of their model cards and data docs (checked 2026-12-14) | each engine's Hugging Face model card; Tev1 `docs/DATASET.md`; `tasksource/tasksource-jev-typed-decisions` `sources.yaml` |

Nobody trained on the 30-item sets, which were written for this repo. MASSIVE-en and MASSIVE-ko come from MASSIVE's
test split only.

Read these results with the following caveats:

- **Machine:** the 38 older rows come from the 2026-11-17..22 pass and the 46 new ones from the 2026-12-07..14
  pass, both on the same idle machine, so the latencies compare across engines. Against the 2026-11-12..16 pass, per-engine first-call p50s moved by a median 0.96-1.04x.
- **Memory pressure:** StartLux-4B reached `warn` on the two 30-item sets and BANKING77-20, and Jeff and Jeff-0.8B
  on typed-decisions, NSMC, KLUE-YNAT, clinc-oos and both MASSIVE sets; every other run stayed at `normal`, Clef,
  Drex and JEV-9B included. (In the 2026-11-12..16 pass only StartLux-4B reached `warn`; Jeff's accuracy counts did
  not change.)
- **Ollaya errors:** Ollaya refused 7 typed-decisions items (35 decisions) with `STATE_TRUNCATED`, because the state
  did not fit `laya:en`'s context. They are counted as failed, not wrong.
- **JevK5 and JEV-9B:** refuse BANKING77-20, clinc-oos, MASSIVE-en and MASSIVE-ko at the cold call with
  `TOO_MANY_OPTIONS`: their 20 options do not fit JevK5's option budget or JEV-9B's 16 choice slots, so those four
  cells read `failed`. On the other six sets both answered every call. JEV-9B's mean over the six is 77.8%, JevK5's
  79.0%; neither is in the 10-set ranking. The
  `llama_decode failed (-3)` errors of the 2026-10-10 attempt (two English-30 items on every call, the Korean-30
  cold call) did not recur.
- **2026-12 engines that refuse requests:** Tev1 answers `HTTP 400` (`Tev1 requires nonempty candidate
  descriptions`) when an option has no description, as in the four 20-option sets, so those cells read `failed`.
  Arbiter-4B accepts a score question only with exactly six levels (`exactly 6 levels expected, got 3`), so every set
  with another score question fails at its cold call; it answers transfer-v4 (40 of 764 decisions refused), NSMC and
  KLUE-YNAT. Largha-150M and Decima-base refused 13 and 7 typed-decisions items with `STATE_TRUNCATED`, like coba.
  Tev1-4B and Tev1-0.8B reached memory pressure `warn` on seven sets each; every other 2026-12 run stayed `normal`.
- **Decision2-Sol:** answers MASSIVE-en and MASSIVE-ko at 45%, below Kai and Eos, with 72% order-flips on MASSIVE-en:
  it picks the last of the 20 options in 145 of 300 decisions there. Nox and Lux score 89% on MASSIVE-en. No call
  failed, so the 45% is the model as that build serves it.
- **AnyJev:** `measure.sh` starts a fresh generate server for it and restarts the adapter before every set (the L0
  batch prior accumulates across calls).
- **Clef-flash and Clef:** `ggml-org/Clef-Flash-GGUF` Q8_0 and `ggml-org/Clef-GGUF` Q4_K_M on llama.cpp b11403, one request at a time. Both read all the
  questions of a request in one prompt and decide them jointly; the bench sends each item's questions in one request,
  so their multi-question items are decided that way. Their latencies come from llama.cpp's Metal backend, the others' from
  MLX, Ollaya or vllm-metal, so they compare runtimes as much as models. OpenJev, lev and Julia-1 run on the same
  build with the same flags (`-ub 8192`); OpenJev is its text path only (no `mmproj`).
- **StartLux-4B and OneJev-4B:** StartLux runs its 8-bit MLX build (`mlx` 0.32.4, `mlx-vlm` 0.7.12) with bidirectional
  prompt attention, which its server checks at load; its published numbers come from vLLM in BF16. OneJev runs on
  llama.cpp b12282, not b11403 (see Install), through `qev` 0.1.4, which reads the answer from llama-server's
  next-token logprobs. Both answer each question on its own and ran text only.
- **JEV-9B:** the card's vLLM path needs CUDA, so `serve/jev_server.py` wraps its `transformers` + `peft` path
  (LoRA merged, the fp32 head and per-kind temperatures from the card's files). Qwen3.5's `causal_conv1d` and
  `chunk_gated_delta_rule` kernels fall back to their reference PyTorch code on Metal, so its latencies are not the
  model's best. The head scores 0-5 on a fixed scale: a score question with n levels names them in the question and
  reads the first n slots. Its noul and choice answers on the card's examples match the card to three decimals.
- **bev-decider:** English only (its card's `language` is `en`); its MASSIVE-ko and other Korean cells are out of its
  scope, not a defect of the bench.
- **Von:** `von-sdk` 1.3.7 on Metal (`mps`) with `--noul-decision raw`. Its 0 order-flips come from scoring each
  option independently (`independent_options` in its calibration file), by design.
- **CLM:** measured on every set from this pass on (the 30-item and BANKING77 sets only before). It picks a choice by
  comparing embeddings of the option texts, so its 0 order-flips may be structural rather than a sign of order
  robustness (not verified).
- **Jev-Style and Rizzo Flow:** `jev-style` 0.6.3 serves each release's MLX build at the revision it pins (0.8B v3
  `7f14c9f`, 2B v4 `a14bbe4`; the 2B v4 MLX build is text only). Rizzo Flow runs its own llama.cpp b11081 runtime and
  GGUF rev `55633c8`, so its latencies compare that runtime as much as the model. Both Jev-Styles have `†` cells on
  the intent sets, so their MASSIVE, clinc-oos and BANKING77 numbers do not compare with engines that did not train
  on them.
- **Drex v1.5 and OpenDecider-td:** Drex runs on Nace's llama.cpp fork (commit `e8f7961`), not upstream llama.cpp,
  so its latencies compare that fork as much as the model. OpenDecider-td answers each question in its own forward
  pass (`--small-batch 1`, its exact default) and reads the option probabilities from Ollama's token logprobs.
- **Timeout:** every engine ran with `--timeout 300`; the 120 s default timed out 101 of 400 Decider-4B
  typed-decisions items on a 2026-10-12 attempt.
- **Kev revisions:** Kev-4B serves Hub snapshot `6cfce5c`, Kev-9B `db029f08` (both dated 2026-10-01). Kev-4B
  reproduces every 2026-09-30 count; Kev-9B moved on all seven sets then measured, but paired against the
  2026-09-30 logs (`9f5ba1c`) only typed-decisions changed (1440 to 1378 of 2000, p < 0.001; the rest p ≥ 0.22).
  This pass reproduces the 2026-10-10 decisions exactly. The 2026-09-30 log headers do not name the snapshot Kev-9B
  served then. Von's Hub revision `5df8185` is byte-identical
  to the pinned `498ceba` on all weight and calibration files.

</details>

<details><summary>Which engine to use: notes per set and per engine, and the BANKING77 20-way detail (click to expand)</summary>

Which engine to use. Engines count as different when the exact McNemar p is below 0.05. With 703 pairs per set, some p values under 0.05 come by chance (with all 84 engines, up to 3,486).

- **2026-12 engines:** pplx-decider v1.3 (88.2%), Decision3-flash (87.9%) and Decision3-mini (87.6%) join the most
  accurate group by mean of the ten sets; StartLux-4B still beats pplx-decider v1.3 on transfer-v4 (87% vs 84%,
  p = 0.005). StartLux-0.8B and d1-2B are the fast picks (37 and 68 ms median first-call p50, 83.5% and 84.1%).
  Decision3, Decision 2.0, the Strands, GLiClass-v4 and Jeeves-9B ran on CPU here, so the table's latencies are slower
  than these models can run.

- **Most accurate:** Kev-9B, Kev-4B, Winnow-E4B, Winnow-12B, Decider-4B, Ollaya-td (typed-decisions only),
  Clef-flash or Clef.
  - **Clef vs Clef-flash:** no set separates them (p ≥ 0.092 on all ten; transfer-v4 public 474 vs 471, holdouts
    158 vs 152 of 176). On v1 clinc-oos only, since withdrawn, Clef led 95% to 74%. Like Clef-flash, Clef beats
    Kev-9B, Kev-4B and Winnow on BANKING77-20, Winnow on transfer-v4 (on the holdouts) and Kev-4B on typed-decisions
    (all p < 0.001). Beyond that, it beats Kev-9B on typed-decisions (p = 0.004) and KLUE-YNAT (p = 0.014), and Kev-4B
    on NSMC (p = 0.043) and on transfer-v4's public sources (474 vs 454, p = 0.047); each of those is one of 703
    pairs per set.
  - **Clef-flash vs the others:** level with Kev-9B on the seven original sets but BANKING77-20 (97% vs 90%, 20 vs 1
    discordant, p < 0.001), and ahead on clinc-oos and both MASSIVE sets (p < 0.001); where it is ahead of every engine but Clef (p = 0.375). It beats Kev-4B on typed-decisions (71% vs 67%, p < 0.001) and is
    level there with Kev-9B (p = 0.122) and Winnow (p = 0.051). On transfer-v4 it beats Winnow (p = 0.003) on the policy
    holdouts only (152 vs 125 of 176); on the six public sources all of them are level (Clef-flash 471 of 588, Kev-9B
    465, p = 0.581). On the Korean sets it cannot be told apart from Kev and Winnow (p ≥ 0.053).
  - **Kev-9B vs Kev-4B:** no original set separates them (typed-decisions 69% vs 67%, 248 vs 210 discordant,
    p = 0.084; it was 72% vs 67% and p < 0.001 before Kev-9B's 2026-10-10 revision). clinc-oos v2 does: Kev-9B 94%,
    Kev-4B 90% (29 vs 13, p = 0.020), and so does MASSIVE-ko (86% vs 81%, p = 0.044).
  - **Kev vs Winnow on transfer-v4:** Kev is ahead (Kev-4B p = 0.012, Kev-9B p = 0.003), but only on
    `composition_holdout` and `legacy_holdout`. Those are held-out structures of the policy data Kev trains on:
    Kev-4B 160/176, Kev-9B 155/176, Winnow 125/176 (p < 0.001). On the six public sources (`emotion`, `mmlu`, `paws`,
    `qnli`, `sciq`, `tweet_offensive`) they are level: 454, 465 and 460 of 588 (Kev-4B vs Winnow p = 0.58, Kev-9B vs
    Winnow p = 0.66). The counts are sums of the report's `## By source` table. The per-part p values are computed from the raw logs
    (snippet in `reports/2026-09-30-analysis.md`).
  - **Kev vs Winnow on BANKING77:** Kev is ahead, but that set is in Kev's training distribution.
  - **Winnow vs Kev on typed-decisions:** Winnow is ahead of Kev-4B (289 vs 176) and Kev-9B (230 vs 155), both
    p < 0.001.
  - **No difference between Kev and Winnow:** on the 30-item sets, NSMC and KLUE-YNAT. On clinc-oos and both MASSIVE
    sets Winnow-E4B (95%, 90%, 86%) is ahead of Kev-4B (90%, 87%, 81%; p ≤ 0.043) and level with Kev-9B (p ≥ 0.080).
- **Drex v1.5:** level with Kev-4B and Kev-9B on every set but typed-decisions (below Kev-9B, p < 0.001),
  clinc-oos (97%, ahead of Kev-9B, p = 0.002, and Kev-4B, p < 0.001; below Clef-flash, p = 0.002) and MASSIVE-ko
  (ahead of Kev-4B, p = 0.003).
- **OpenJev:** level with Clef on six of ten sets (p ≥ 0.289); Clef is ahead on typed-decisions (p = 0.035),
  MASSIVE-ko (p = 0.002), BANKING77-20 and clinc-oos (p < 0.001). NSMC 89% and transfer-v4 83% are at the top, but level with the rest of
  the top group.
- **StartLux-4B:** ahead of every engine on transfer-v4 (p < 0.001) and of every engine but OpenDecider-td
  (p = 0.121) on typed-decisions, without published training data; level with the top group on the 30-item sets,
  NSMC, clinc-oos and both MASSIVE sets (p ≥ 0.219 against Clef), below the Clefs on BANKING77-20.
- **OneJev-4B:** top group on the 30-item sets, BANKING77-20† and KLUE-YNAT; below it on transfer-v4,
  typed-decisions and NSMC.
- **lev:** level with Kev-9B on BANKING77-20 (p = 1.000) and below Clef on clinc-oos (96%† vs 99%, p = 0.003), both
  in-distribution for lev; below the top group on the 30-item sets, transfer-v4 and typed-decisions.
- **typed-decisions:** StartLux-4B (0.791) is level with OpenDecider-td (p = 0.121; training data not itemised).
  OpenDecider-td (0.778) and Ollaya-td (0.753) are both in-distribution; OpenDecider-td is
  ahead (211 vs 161 discordant, p = 0.011) and closer to the gold distributions (KL 0.092 vs 0.134). Those aside, Winnow (0.7265) lands where the dataset card puts
  Jev 1.13.0 (0.727, ceiling 0.735). Those are the card's numbers from its own harness, not re-run here. After
  OpenDecider-td (KL 0.092, Brier 0.048), Ollaya-td is closest to the gold distributions (KL 0.134, Brier 0.071), then Clef (KL 0.196, Brier 0.107), Kev-9B (0.214, 0.116
  after the remeasure; 0.209, 0.107 on 9-30) and Clef-flash (0.220, 0.113), against Winnow's 0.286
  and 0.128. The report's uniform row reproduces the
  card's KL 0.444 and Brier 0.238. Winnow-12B is accurate (71%, level with E4B) but poorly calibrated
  (KL 0.625): it ships temperature 1.0, E4B a fitted 1.2574. Decider-4B lands at 68%, level with Kev-4B (p = 0.647)
  and Kev-9B (p = 0.256) and below Winnow (p < 0.001), and is well calibrated there (ECE 0.025, next to
  Clef-flash's 0.021). Decider-2B (60%) beats Jeff (p < 0.001) and is level with AnyJev raw (p = 0.485).
  Decision-Eos (49%) is level with Jeff-0.8B (p = 0.561) but flips 27% of its choices when the options
  are reversed.
- **Under 60 ms:** Kev-0.8B (27-52 ms) or Ollaya (10-44 ms), outside typed-decisions' long states. Von (29-45 ms
  on transfer-v4, BANKING77-20, NSMC and clinc-oos) is English only. Jeff-0.8B (28-54 ms) joins them: KLUE-YNAT 69% at 41 ms,
  level with the 4B/9B models, but 50-67% on the other main sets with 28% BANKING order-flips.
  - **Accuracy:** Kev-0.8B is more accurate on typed-decisions, NSMC and KLUE-YNAT (p < 0.001) and on BANKING77
    (in-distribution). It does not differ from Ollaya on the 30-item sets or transfer-v4.
  - **Order-flip:** Ollaya changes 30-45% of its choices on BANKING77, typed-decisions and KLUE-YNAT when the options
    are reversed. Kev-0.8B changes 8-19%.
- **Korean:** not Von, which is English only.
  - **NSMC:** Kev-9B, Winnow and Kev-4B (83-87%) cannot be told apart, and Kev-9B beats Jeff (p = 0.002) and Kev-0.8B (p = 0.001).
    Decider-4B and Decider-2B (both 83%) join that group (p = 0.815 and 1.0 against Kev-4B; p = 0.072 and 0.152
    against Kev-9B). Decision-Eos (79%) is level with Jeff (p = 1.0). Ollaya-td (53%) is level with Ollaya
    (p = 0.554) and Von (p = 0.582) and below everyone else.
  - **KLUE-YNAT:** Kev-4B, Jeff, Winnow and Kev-9B (73-74%) cannot be told apart (p ≥ 0.59). Kev-0.8B (63%) and
    Ollaya (43%) are below them (p < 0.001). Decider-2B (73%) joins the top group (p = 0.880 against Kev-4B,
    0.875 against Kev-9B, 1.0 against Winnow, 0.888 against Jeff). Decider-4B (71%) is level with Kev-4B
    (p = 0.154) and Kev-9B (p = 0.430) but below Clef (p = 0.001) and Clef-flash (p = 0.004). Decision-Eos (63%)
    is level with Kev-0.8B (p = 1.0). Ollaya-td (19%) is below every engine but Von (p = 0.222) and flips 76%
    of its choices when the options are reversed.
- **AnyJev:**
  - **KLUE-YNAT:** raw 76% and L0 75% are level with Kev-4B, Kev-9B, Winnow and Jeff (p ≥ 0.22).
  - **transfer-v4:** 75% for both, level with Winnow (p ≥ 0.22) and below Kev-4B and Kev-9B (p < 0.001). The whole gap
    to Kev is on the two policy holdouts (Kev-4B 49 vs 2 discordant). On the six public sources AnyJev scores 458 (raw) and
    457 (L0) of 588 against Kev-4B's 454 (p ≥ 0.76).
  - **typed-decisions:** raw 61% and L0 63% are below Kev-4B, Kev-9B and Winnow (p < 0.001). Their forecasts are
    far from gold: KL 3.784 (raw) and 2.815 (L0), ECE 0.35 and 0.31.
  - **NSMC:** 80-81%, below Kev-9B (p = 0.009 raw, 0.008 L0), Clef, Clef-flash and Winnow-12B, and level with
    Kev-4B and Winnow-E4B (p ≥ 0.090).
  - **L0 vs raw:** L0 cuts order-flips on every set where raw flips any (Korean 30 2 → 0, BANKING77 68 → 22, transfer-v4 76 → 25,
    typed-decisions 102 → 32, KLUE-YNAT 46 → 26). It is more accurate on BANKING77 (p = 0.005) and typed-decisions
    (p < 0.001), and it costs 1.3-13.4x the first-call time.
- **Jeff-Qwen3.5-2B:** 52% on typed-decisions. The card lists another checkpoint, Jeff-Gemma4-E2B, at 0.561. Jeff is
  level with the 4B and 9B models on KLUE-YNAT, and flips 24% of BANKING77 choices. **Jeff-Qwen3.5-0.8B** beats it on
  English 30 (83% vs 64%, p < 0.001) at 2.2x the speed and is level with it on Korean 30 (p = 0.136), transfer-v4
  (67% vs 69%, p = 0.185) and typed-decisions (50% vs 52%, p = 0.100), but trails it on BANKING77 (57% vs 65%,
  p = 0.006) and NSMC (72% vs 79%, p = 0.006), with worse order-flips (28% vs 24% on BANKING77).
- **Kev-4B reproduces its model card on transfer-v4:** 534/656 (81.4%, Wilson 78-84) on the clean questions against the
  card's 0.817 over the same 656. The set's other 108 decisions are its none_absent, none_present and permuted
  variants, 36 each (`## By variant` in the report).

Earlier findings on CLM (2026-09-28):

- The vllm-metal embeddings match transformers (MPS, bf16, last-token, L2) with cosine ≥ 0.9998 on four probe texts, so the encoder side is faithful.
- CLM reproduces the README's `department` (billing, 0.987 vs 0.939) and `frustration` (2.00 vs 1.98), but gives `urgency` 0.852 against the README's 0.41. Laya gives 0.795 on the same ticket. The cause is unresolved.
- On this question set CLM answers `frustration` at about 2.0 every time and leans toward `billing` for `department`.

### BANKING77 20-way

`bench/questions_banking77.jsonl` restates AnyJev's `banking20` task, so the numbers can be set beside its README.
It uses the 20 intents most frequent in BANKING77 train, listed by label id with no descriptions, and the question
"What is the customer's intent?". It keeps the first 300 test items after `random.Random(0)`, read from
`mteb/banking77` at a pinned revision. `uv run bench/make_banking77.py` regenerates it. The accuracy is in the table above.
Order-flip on this set (2026-11-17..22):

| engine | order-flip |
|---|---|
| Kev-9B | 24/300 (8%) |
| Kev-4B | 23/300 (8%) |
| Kev-0.8B | 23/300 (8%) |
| Winnow-E4B | 38/300 (13%) |
| Winnow-12B | 27/300 (9%) |
| Decider-4B | 16/300 (5%) |
| Decider-2B | 12/300 (4%) |
| Drex v1.5 | 17/300 (6%) |
| OpenDecider-td | 47/300 (16%) |
| d1-omni | 12/300 (4%) |
| OpenJev | 28/300 (9%) |
| lev | 0/300 (0%) |
| Julia-1 | 41/300 (14%) |
| StartLux-4B | 6/300 (2%) |
| OneJev-4B | 9/300 (3%) |
| Jev-Style 2B v4 | 7/300 (2%) |
| Jev-Style 0.8B v3 | 29/300 (10%) |
| Rizzo Flow 4B | 46/300 (15%) |
| bev-decider-0.4B | 0/300 (0%) |
| Sura-2B | 54/300 (18%) |
| Sura-0.8B | 74/300 (25%) |
| Jeff-Qwen3.5-2B | 73/300 (24%) |
| Jeff-Qwen3.5-0.8B | 85/300 (28%) |
| Ollaya `laya` | 93/300 (31%) |
| Ollaya-td | 72/300 (24%) |
| Decision-Eos | 55/300 (18%) |
| AnyJev L0 | 22/300 (7%) |
| AnyJev raw | 68/300 (23%) |
| Clef-flash | 0/300 (0%) |
| Clef | 0/300 (0%) |
| Von | 0/300 (0%) |
| CLM-8B | 0/300 (0%) |

- **Kev's BANKING77 numbers are in-distribution.** All three Kev cards list `legacy-datasets/banking77` as training data. Here
  Kev-0.8B cannot be told apart from the larger sizes (p ≥ 0.26), unlike on transfer-v4, typed-decisions and KLUE-YNAT
  (p < 0.001). Do not compare them with engines that did not train on it.
- **AnyJev reproduces its README here.** Its README reports, for Qwen3-8B on BANKING77 20-way with 300 test items,
  order-flip 0.230 raw → 0.073 L0 and accuracy 0.747 → 0.803. This run gives 68/300 (0.227) → 22/300 (0.073) and
  224/300 (0.747) → 241/300 (0.803), the same counts as the 2026-09-29 and 2026-09-30 runs. The Wilson intervals overlap (69-79 and
  75-84), but the paired test shows the accuracy gain: 25 decisions only L0 got right against 8 only raw got right,
  p = 0.005. L0 is level with Winnow here (p = 0.868).
- **Clef-flash (290/300) and Clef (287/300) lead here.** Their card reports BANKING77 as one of its own benchmarks
  (macro-F1 on all 77 intents: Clef 94.2, Clef-flash 90.9) and does not publish the training data, so whether this set
  is in their training distribution is unknown.
- **L0 is slow on many options.** It prefills the prompt once per cyclic shift, up to 20 times on a 20-way question:
  6392.2 ms first-call p50 against 457.3 ms raw.
- For scale, not comparison: Laya zero-shot is quoted at 38% on all 77 intents, against 76% for Jev
  (dhruvmehra/jevbench, as reported in a Laya fine-tuning write-up; not verified here). That set is 77-way, this
  one 20-way.

</details>

## Engines

<details><summary>The engine families and where they come from (click to expand)</summary>

It sets up these engine families:

- **CLM** ([Contrastive-LM/CLM](https://github.com/Contrastive-LM/CLM)): a Qwen3-8B encoder served by [vllm-metal](https://github.com/vllm-project/vllm-metal), plus CLM's 75 MB head.
- **Ollaya** ([ollaya-dev/ollaya](https://github.com/ollaya-dev/ollaya)): the `laya` model, run on MLX.
- **Ollaya-td**: `laya:typed-decisions`, Laya's fine-tune on the typed-decisions workflows, run by Ollaya (on CPU here).
- **Winnow** ([ollaya.dev/library/winnow](https://ollaya.dev/library/winnow)): `winnow:e4b`, built on Gemma 4 E4B and run by Ollaya on llama.cpp (Q8_0).
- **Winnow-12B**: `winnow:12b`, the 12B sibling (12.7 GB Q8_0), same runner.
- **Decider-2B / Decider-4B**: Mapika's Qwen3.5 decoders (`decider`, `decider:4b`), run by Ollaya (on CPU here).
- **Decision-Eos**: Decision 1.0 Eos by the vLLM Semantic Router contributors (`decision`), a fine-tuned Qwen3.5-0.8B with an endpoint head, run by Ollaya.
- **JevK5**: alibiserikbay's JevK5 v0.3 (`jevk5`), a Qwen3.5-4B fine-tune on llama.cpp. It refuses questions with more than its option budget (see caveats).
- **pplx-decider**: Perplexity's pplx-decider-flash v1.2 (`pplx-decider:flash`), a Qwen3.5-4B distilled from its 27B decision models. Ollaya 0.7.3 cannot load its `pplx-joint-v1` layout, so it runs on a second daemon, Ollaya 0.18.0 (see Ports), on CPU in fp32 here.
- **coba-400m / coba-1b**: Ollaya's own Ettin encoders distilled from pplx-decider:flash (`coba:400m`, `coba:1b`), English only, run by Ollaya on MLX. Their context is 512 tokens; a longer state is refused with `STATE_TRUNCATED`.
- **nimble-v3**: Bespoke-Nimble-9B v3 (`nimble:9b-v3`, CC BY-NC 4.0), a LoRA on Qwen3.5-9B, on the Ollaya 0.18.0 daemon, on CPU in fp32 here. Nimble-v4 is API-only, so it is not measured.
- **Sura-2B / Sura-0.8B**: Ollaya's own decoder decision models (`sura:2b`, `sura:0.8b`), Qwen3.5 distilled from pplx-decider:flash, on the Ollaya 0.18.0 daemon, on CPU here.
- **d1-omni** ([LiquidAI/d1-omni-600M](https://huggingface.co/LiquidAI/d1-omni-600M)): Liquid AI's 600M decision model, its text path as Ollaya 0.18.0's `d1-omni` (ONNX), on CPU here.
- **Drex v1.5** ([nace-ai/drex-v1.5](https://huggingface.co/nace-ai/drex-v1.5)): Nace.AI's 9B decision model on MiMo-V2.6-Distill-Qwen-9B, as `nace-ai/drex-v1.5-Q8_0`, served by the `llama-server` of Nace's llama.cpp fork (`drex-1.5`); upstream llama.cpp does not load its pointer head.
- **OpenDecider-small-td** ([manjunathshiva/opendecider](https://github.com/manjunathshiva/opendecider)): a LoRA on Qwen3-4B-Instruct-2507 fine-tuned on typed-decisions' train split, as `opendecider-small-td-GGUF` Q8_0 in Ollama, behind `opendecider serve` (`opendecider-td`), which builds the prompt and reads the option probabilities from Ollama's logprobs.
- **AnyJev** ([nokia-applied-research/AnyJev](https://github.com/nokia-applied-research/AnyJev)): training-free; reads label logprobs from Qwen3-8B on vllm-metal, with no correction (`anyjev-raw`) or with cyclic option shifts plus a batch prior (`anyjev-l0`).
- **Kev** ([jaredpalmer/kev](https://github.com/jaredpalmer/kev)): a LoRA plus pointer head on Qwen3.5-0.8B, 4B or 9B Base (`kev-0.8b`, `kev-4b`, `kev-9b`), run on MLX.
- **Jeff** ([firelex/jeff](https://github.com/firelex/jeff)): Jeff-Qwen3.5-2B, a fine-tuned Qwen3.5-2B with a trained answer readout, run on MLX.
- **Jeff-0.8B**: Jeff-Qwen3.5-0.8B, the smaller sibling. Download with `hf download mstrasser/Jeff-Qwen3.5-0.8B --local-dir checkpoints/jeff-0.8b` in the Jeff checkout; `JEFF_CHECKPOINT=checkpoints/jeff-0.8b scripts/serve-jeff.sh` serves it (the bench checks `/health` for `jeff-qwen3.5-0.8b`). `scripts/measure.sh` picks the checkpoint by engine name (`jeff` vs `jeff-0.8b`).
- **Clef-flash** ([Cloudflare/clef-flash](https://huggingface.co/Cloudflare/clef-flash)): Cloudflare's 9B decision model on Qwen3.5-9B, as `ggml-org/Clef-Flash-GGUF` Q8_0, served by llama.cpp's `llama-server` (`clef-flash`). It decides all the questions of a request jointly, in one prompt; the other engines answer each question on its own.
- **Clef** ([Cloudflare/clef](https://huggingface.co/Cloudflare/clef)): the 27B sibling on Qwen3.8-27B, as `ggml-org/Clef-GGUF` Q4_K_M on the same `llama-server` (`clef`). Q8_0 (28.7 GB) leaves too little of the 36 GB.
- **OpenJev** ([openjev/openjev](https://huggingface.co/openjev/openjev)): a 27B decision model (CC BY-NC 4.0), as `ggml-org/OpenJev-GGUF` Q4_K_M on the same `llama-server` (`openjev`), text only (the `mmproj` vision projector is not loaded). Q8_0 (28.6 GB) leaves too little of the 36 GB.
- **lev** ([interfaze-ai/lev](https://huggingface.co/interfaze-ai/lev)): Interfaze's LoRA on Qwen3.5-4B, as `ggml-org/lev-GGUF` Q8_0 on the same `llama-server` (`lev`).
- **Julia-1** ([SupersonicLabs/Julia-1](https://huggingface.co/SupersonicLabs/Julia-1)): Supersonic Labs' 144M ModernBERT decision encoder on mmBERT-small, as `ggml-org/Julia-1-GGUF` Q8_0 on the same `llama-server` (`julia-1`).
- **StartLux-4B** ([startlux-models/StartLux-Decision-v1.1-4B-Instant](https://huggingface.co/startlux-models/StartLux-Decision-v1.1-4B-Instant)): StartLux Labs' 4B Instant decision model (CC BY-NC 4.0), whose full-attention layers read the prompt bidirectionally, as its MLX 8-bit build behind `startlux-decide serve --backend mlx` (`startlux-4b`).
- **OneJev-4B** ([OmniJev/OneJev1.6-4B](https://huggingface.co/OmniJev/OneJev1.6-4B)): OmniJev's OneJev 1.6 on Qwen3.5-4B, as `mradermacher/OneJev1.6-4B-GGUF` Q8_0 (text only) behind OneJev's `qev serve`, which starts its own llama-server (`onejev-4b`).
- **Von** ([wfzyx/von](https://github.com/wfzyx/von)): a 395M ModernBERT encoder with an option-marker head, served by its own `von serve` on Metal (`von`).
- **Jev-Style 0.8B v3 / 2B v4** ([lawrence3699/jev-style](https://github.com/lawrence3699/jev-style), Apache-2.0): Jev-Style-0.8B-Decision-v3 and Jev-Style-2B-Decision-v4 (`chaoliangUNSW/…-MLX`, bf16), served by `jev-style serve --backend mlx` (`jev-style-0.8b`, `jev-style-2b`). The 2B v4 MLX build is text only.
- **Rizzo Flow 4B** ([Rizzo-AI-Academy/rizzo-flow](https://github.com/Rizzo-AI-Academy/rizzo-flow), Apache-2.0): Spark-X2.5-4B with its typed-decisions LoRA merged, as `rizzoaiacademy/rizzo-flow` Q8_0, served by `rizzo serve` on its own llama.cpp b11081 Metal runtime (`rizzo-flow-4b`).

- **bev-decider-0.4B** ([avbiswas/bev-decider](https://github.com/avbiswas/bev-decider), CC BY-NC 4.0): the first 20 of Qwen3-0.6B's 28 layers with a LoRA merged in, plus a two-layer attention head over the options that makes it order-invariant by construction, English only, served by its own `bev-decider serve` on Metal in bf16 (`bev-decider`).
- **JEV-9B** ([autotrust/JEV-9B](https://huggingface.co/autotrust/JEV-9B), Apache-2.0): AutoTrust's distillation of TypeSafe Jev 1.13 into a System 1 LoRA plus a 24-slot decision head on an untouched Qwen3.5-9B. It ships no System One server, so `serve/jev_server.py` wraps its model card's `transformers` + `peft` path in `/v1/systemone`, on Metal in bf16 (`jev-9b`). Its head has 16 choice slots and a fixed 0-5 score scale, so the adapter refuses a question with more than 16 options or 6 levels with `TOO_MANY_OPTIONS`, so it answers none of the four 20-option sets (BANKING77-20, clinc-oos, MASSIVE-en and MASSIVE-ko), as JevK5 does not.

Added in the 2026-12 pass:

- **Decision 2.0 Kai / Eos / Sol / Nox / Lux** (`decision2:kai` … `decision2:lux`): the second generation of the vLLM Semantic Router contributors' Decision models. Its `decision2-endpoint-v1` layout needs an Ollaya newer than 0.18.0, so it runs on a third daemon, a build of Ollaya's main branch (`0.0.0-dev.cd1022e`, see Install and Ports), on CPU through ONNX: that build's MLX engine does not run this layout. The 27B Vega is not measured.
- **Tev1-4B / Tev1-0.8B** (`tev1:4b`, `tev1:0.8b`): run by Ollama 0.40.21 on `:11434`, which answers `/v1/systemone` for them itself (`tev1-4b`, `tev1-0.8b`).
- **d1-2B / d1-3B** ([LiquidAI/d1-2B-GGUF](https://huggingface.co/LiquidAI/d1-2B-GGUF), [d1-3B-GGUF](https://huggingface.co/LiquidAI/d1-3B-GGUF)): Liquid AI's decoder decision models, Q8_0 on llama.cpp b13043's `llama-server` (`d1-2b`, `d1-3b`); b11403 does not know their `lfm3` architecture.
- **StandardOne-3B / 8B** ([StandardThinking/StandardOne-3B-GGUF](https://huggingface.co/StandardThinking/StandardOne-3B-GGUF), [8B](https://huggingface.co/StandardThinking/StandardOne-8B-GGUF)): Q8_0 on the same b13043 `llama-server` (`standardone-3b`, `standardone-8b`).
- **StartLux-0.8B** ([startlux-models/StartLux-Decision-v1.1-0.8B-Instant-MLX-8bit](https://huggingface.co/startlux-models/StartLux-Decision-v1.1-0.8B-Instant-MLX-8bit)): the 0.8B sibling of StartLux-4B, same server (`startlux-0.8b`).
- **gutsy-0.8b v0.4** ([kouhxp/gutsy](https://huggingface.co/kouhxp/gutsy), Apache-2.0): a full fine-tune of Qwen3.5-0.8B, Q8_0, behind its own `gutsy-inference serve`, which runs llama.cpp on the CPU as its author ships it (`gutsy-0.8b`). Its score answers carry `expected` instead of `score`; the bench reads that field (`score_key`).
- **Deem-4B** ([eschatialabs/Deem-4B-GGUF](https://huggingface.co/eschatialabs/Deem-4B-GGUF), Apache-2.0): JevAlt's English model, a LoRA on a 4B base, Q8_0, behind its own `jevalt serve`, which runs llama.cpp on the CPU as its author ships it (`deem-4b`).
- **Intern-Decision 0.8B / 2B / 4B** ([internlm/Intern-Decision-4B](https://huggingface.co/internlm/Intern-Decision-4B), Apache-2.0): Qwen3.5 fine-tunes that read every question's option symbol at its own placeholder, one forward pass per request. They ship only `inference.py`, so `serve/predict_server.py` wraps it in `/v1/systemone`, on Metal in bf16 (`intern-0.8b`, `intern-2b`, `intern-4b`).
- **sysone-typed-decisions-0.4B** ([forward-metric/sysone-typed-decisions-0.4B](https://huggingface.co/forward-metric/sysone-typed-decisions-0.4B)): an Ettin-encoder-400m fully fine-tuned with `sysone` on typed-decisions' train split, so in-distribution there (†), behind `serve/predict_server.py` on Metal (`sysone-0.4b`).
- **pplx-decider-flash v1.3** ([perplexity-ai/pplx-decider-flash-v1.3](https://huggingface.co/perplexity-ai/pplx-decider-flash-v1.3), Apache-2.0): the next release of pplx-decider, a Qwen3.5-4B distilled from the 27B v1.3. Ollaya's library has only v1.2, so `serve/predict_server.py` runs the card's reference path from the snapshot's own source, on Metal in bf16 (`pplx-decider-1.3`).
- **OpenThai-SystemOne** ([iapp/OpenThai-SystemOne](https://huggingface.co/iapp/OpenThai-SystemOne), Apache-2.0): iApp's Qwen3.5-0.8B-Base, continued-pretrained on Thai, with a 256-slot decision head, through its `openthai-systemone` client behind `serve/predict_server.py` on Metal in float32 (`openthai-0.8b`). Its Ollama build has no decision capability.
- **Wald-4B v2.1** ([org2ai/Wald-4B-GGUF](https://huggingface.co/org2ai/Wald-4B-GGUF), Apache-2.0): Qwen3.5-4B, Q8_0, behind its own `wald-serve-native`, which starts llama.cpp b13043's `llama-server` on Metal and reads the option letters' probabilities at the release's defaults, effort `none` (`wald-4b`).
- **Ollaya library models** on the Ollaya 0.18.0 daemon, each under its tag: `largha:150m`, `arbiter:4b`, `snap:2b`, `strands-decider:2b` / `e2b` / `e4b`, Decision3 `d3:nano` / `lite` / `mini` / `flash` / `edge`, `decima:base` / `small` / `agent`, the NLI cross-encoders `nli:deberta-v3-large` and `nli:modernbert-large`, `gliclass:large`, `gliclass-v4:2b` / `9b`, `credence:e4b` and `credence:e4b-calibrated`, `jeb:4b` / `9b`, `jeeves:9b` and `cygnet:12b` (engine names in `bench/run.py`'s `OLLAYA_018_TAGS`).

All speak TypeSafe's `POST /v1/systemone` wire format.

</details>

## Architecture

Every engine answers `POST /v1/systemone` on its own port; `bench/run.py` sends the same question set to one engine
at a time. A few engines sit behind a shared backend (CLM and AnyJev read Qwen3-8B embeddings or logprobs over
HTTP; the Ollaya-served engines share one of three daemons; OpenDecider reads logprobs from Ollama, which also serves
Tev1). Full port list: [Ports](#ports).

```mermaid
flowchart LR
    client["bench/run.py<br/>POST /v1/systemone"]

    client --> ollaya1["Ollaya 0.7.3 :11435<br/>laya · laya:typed-decisions · winnow:e4b/12b<br/>decider · decider:4b · decision · jevk5 · coba:400m/1b"]
    client --> ollaya2["Ollaya 0.18.0 :11436<br/>pplx-decider:flash · nimble:9b-v3<br/>sura:2b/0.8b · d1-omni · library models (OLLAYA_018_TAGS)"]
    client --> ollaya3["Ollaya main cd1022e :11437<br/>decision2:kai/eos/sol/nox/lux"]
    client --> tevapi["Ollama :11434<br/>tev1:4b · tev1:0.8b"]
    client --> gutsyapi["gutsy-inference serve :8120<br/>gutsy-0.8b (CPU)"]
    client --> deemapi["jevalt serve :8130<br/>Deem-4B (CPU)"]
    client --> predapi["serve/predict_server.py<br/>Intern-Decision :8140 · sysone :8150<br/>pplx-decider v1.3 :8160 · OpenThai :8180"]
    client --> waldapi["wald-serve-native :8170<br/>Wald-4B v2.1"]
    client --> clmapi["CLM API :8700"]
    client --> anyjevapi["AnyJev API :8710<br/>anyjev-raw · anyjev-l0"]
    client --> kevapi["Kev API :8009<br/>kev-0.8b/4b/9b"]
    client --> jeffapi["Jeff API :8765"]
    client --> llama["llama-server :8020<br/>Clef-flash · Clef · OpenJev · lev · Julia-1<br/>d1-2B/3B · StandardOne-3B/8B (b13043)"]
    client --> vonapi["Von API :8030"]
    client --> drexapi["Nace llama-server :8040<br/>Drex v1.5"]
    client --> odapi["opendecider serve :8050"]
    client --> slapi["startlux-decide serve :8060<br/>StartLux-4B / 0.8B Instant (MLX)"]
    client --> qevapi["qev serve :8070<br/>OneJev-4B"]
    client --> jsapi["jev-style serve :8080<br/>Jev-Style 0.8B v3 / 2B v4 (MLX)"]
    client --> rzapi["rizzo serve :8017<br/>Rizzo Flow 4B"]
    client --> bevapi["bev-decider serve :8100<br/>bev-decider-0.4B"]
    client --> jevapi["JEV-9B adapter :8110<br/>(transformers on MPS)"]

    clmapi --> embed8090["Qwen3-8B encoder :8090<br/>(vllm-metal)"]
    anyjevapi --> gen8092["Qwen3-8B generate :8092<br/>(vllm-metal)"]
    qevapi --> qevllama["llama-server b12282<br/>(child, random port)"]
    odapi --> ollama["Ollama :11434<br/>opendecider-small-td-GGUF Q8_0"]
    waldapi --> waldllama["llama-server b13043 :8171"]
```

## Install

```bash
brew tap vllm-project/vllm-metal https://github.com/vllm-project/vllm-metal   # the tap needs the URL
brew install vllm-project/vllm-metal/vllm-metal
OLLAYA_INSTALL_DIR=$HOME/.local OLLAYA_NO_SERVICE=1 sh -c "$(curl -fsSL https://ollaya.dev/install.sh)"
uv sync
```

[AnyJev](https://github.com/nokia-applied-research/AnyJev) comes from `uv sync`. Its vLLM backend reads label logprobs over HTTP and imports `transformers` only for the tokenizer, so torch is not needed. `serve/anyjev_server.py` wraps it in the `/v1/systemone` format. The request's `model` picks the correction level (`anyjev-raw` or `anyjev-l0`). The adapter asks the generate server for each label's logprob by id (`logprob_token_ids`) rather than AnyJev's `allowed_token_ids` + top-K, because vllm-metal 0.30.0 reports logprobs before that filter and a label can fall out of the top K. A label token missing from the server's logprobs is an HTTP 502, not a filled-in probability.

[Kev](https://github.com/jaredpalmer/kev) keeps its own uv environment (torch, mlx-lm) in its checkout, so it is not a dependency here. `git clone https://github.com/jaredpalmer/kev ~/workspace/tak-bro/kev && cd ~/workspace/tak-bro/kev && git checkout 0fe8fc97c2bcc247fa3efb6e5c32af4e99770e91 && uv sync --extra serve` sets it up at the commit measured here (`scripts/serve-kev.sh` refuses another; `KEV_COMMIT` overrides). `scripts/serve-kev.sh` runs its `/v1/systemone` server with the `jaredpalmer/kev-4b` adapter on Qwen3.5-4B-Base; `scripts/serve-kev.sh kev-0.8b` or `kev-9b` serves another size on the same port. Each adapter is pinned to a Hub revision (`jaredpalmer/kev-4b@6cfce5c…`), which Kev resolves at serve time. The engines `kev-0.8b`, `kev-4b` and `kev-9b` check `/v1/models` before a run and refuse a server running another size or revision.

[Winnow](https://ollaya.dev/library/winnow) runs in Ollaya: `ollaya pull winnow:e4b` (8.0 GB, Gemma 4, Q8_0), measured as the `winnow` engine. `ollaya pull winnow:12b` (12.7 GB) adds the larger sibling, measured as `winnow-12b`. The same pattern adds the rest: `ollaya pull laya:typed-decisions` (`ollaya-td`), `ollaya pull decider` and `ollaya pull decider:4b` (`decider-2b`, `decider-4b`), `ollaya pull decision` (`decision-eos`), `ollaya pull jevk5` (`jevk5`). `bench/run.py`'s `ENGINES` pins the tag per engine name (env-overridable), and `scripts/measure.sh` unloads that tag afterwards. `ollaya stop winnow:e4b` unloads it.

[Jeff](https://github.com/firelex/jeff) keeps its own uv environment too, and its `pyproject.toml` requires uv 0.12.19 or newer, hence `uvx`: `git clone https://github.com/firelex/jeff ~/workspace/tak-bro/jeff && git -C ~/workspace/tak-bro/jeff checkout f06788292874c21a5b5c41549ac220dd9e15da7f`, then in it `uvx --from 'uv>=0.12.19' uv sync --no-default-groups --extra mac` and `uvx --from 'uv>=0.12.19' uv run --no-default-groups hf download mstrasser/Jeff-Qwen3.5-2B --local-dir checkpoints/jeff-2b`. `scripts/serve-jeff.sh` serves it on MLX, which runs Jeff's Qwen models only, so Jeff-Gemma4-E2B is not used here.

[Clef-flash](https://huggingface.co/ggml-org/Clef-Flash-GGUF) needs llama.cpp build 11403: `/v1/systemone` and the clef architecture landed after Homebrew's 0.5.0. Unpack the [b11403 release](https://github.com/ggml-org/llama.cpp/releases/tag/b11403) `llama-b11403-bin-macos-arm64.tar.gz` into `~/.local/opt/llama.cpp/b11403/` (or point `LLAMA_SERVER` at its `llama-server`). `scripts/serve-llama.sh clef-flash` (or `clef`) checks the build, downloads the GGUF at a pinned revision (9.7 GB, or 19.2 GB for Clef) and serves it with the whole prompt in one batch (`-ub 8192`), which clef requires. `scripts/serve-llama.sh julia-1`, `lev` and `openjev` serve the other ggml-org decision GGUFs the same way (0.17, 4.5 and 19.4 GB).

The Ollaya 0.18.0 daemon (see Ports) adds `pplx-decider:flash`, `nimble:9b-v3`, `sura:2b`, `sura:0.8b` and `d1-omni`: `OLLAYA_HOST=127.0.0.1:11436 OLLAYA_MODELS=~/.ollaya-0.18/models ~/.local/ollaya-0.18/bin/ollaya pull sura:2b`, and so on. Ollaya 0.7.3 cannot load them.

[Drex v1.5](https://huggingface.co/nace-ai/drex-v1.5-Q8_0) needs the `drex-v1.5` branch of Nace's llama.cpp fork, built with Metal: `git clone --depth 1 -b drex-v1.5 https://github.com/nace-ai/llama.cpp ~/workspace/ext/nace-llama.cpp`, then `cmake -S ~/workspace/ext/nace-llama.cpp -B ~/workspace/ext/nace-llama.cpp/build -DGGML_METAL=ON -DLLAMA_CURL=OFF -DCMAKE_BUILD_TYPE=Release && cmake --build ~/workspace/ext/nace-llama.cpp/build -j 12 --target llama-server` (or point `DREX_SERVER` at another build). `scripts/serve-drex.sh` checks the fork commit (`e8f7961`), downloads the GGUF at a pinned revision (9.5 GB) and serves it with the model card's flags (`--embedding --pooling none`, `-c 16384`) on Metal.

[OpenDecider](https://github.com/manjunathshiva/opendecider) runs as a uv tool on top of Ollama: `uv tool install "opendecider[serve]==0.9.0"` and `ollama pull hf.co/manjunathshiva/opendecider-small-td-GGUF:Q8_0` (4.3 GB). `scripts/serve-opendecider.sh` checks the version and that Ollama answers on `:11434`, then runs `opendecider serve` with a 300 s request timeout.

[StartLux-Decision](https://github.com/StartLuxLabs/StartLux-Decision) runs as a uv tool: `uv tool install "startlux-decide[mlx] @ git+https://github.com/StartLuxLabs/StartLux-Decision@v1.1.0"`. `scripts/serve-startlux.sh` checks the version, downloads the MLX 8-bit build at a pinned revision (5.1 GB) and serves it on `:8060`.

[OneJev](https://github.com/OmniJev/OneJev)'s `qev` runs as a uv tool too: `uv tool install --python 3.12 "qev @ git+https://github.com/OmniJev/OneJev@9d59064ed540f2b9bcbd2a3e5390b326ebf5fa15"`. It needs llama.cpp b12282: b11403 refuses mradermacher's GGUF, whose header declares an MTP layer (`block_count` 33, `nextn_predict_layers` 1) the file does not ship. Unpack the [b12282 release](https://github.com/ggml-org/llama.cpp/releases/tag/b12282) `llama-b12282-bin-macos-arm64.tar.gz` into `~/.local/opt/llama.cpp/b12282/`. `scripts/serve-onejev.sh` checks both, downloads the GGUF (4.5 GB) and the tokenizer and calibration files at pinned revisions, and serves on `:8070`.

[Von](https://github.com/wfzyx/von) runs from PyPI through `uvx` (`von-sdk==1.3.7`), with weights pinned to one revision of `wfzyx/von` (3.2 GB). `scripts/serve-von.sh` serves it on Metal with `--noul-decision raw`: by default Von moves every noul probability outside 0.2-0.8, which keeps the decision but not the calibration scored here.

[Jev-Style](https://github.com/lawrence3699/jev-style) runs as a uv tool: `uv tool install "jev-style[mlx]==0.6.3"`. 0.6.3 pins each release's MLX weights revision itself (0.8B v3 `7f14c9f`, 2B v4 `a14bbe4`). `scripts/serve-jevstyle.sh 0.8b` (or `2b`) checks the version and serves on `:8080`; the bench checks `/healthz` for the release's model id.

[Rizzo Flow](https://github.com/Rizzo-AI-Academy/rizzo-flow) runs as a uv tool too: `uv tool install "rizzo-flow @ git+https://github.com/Rizzo-AI-Academy/rizzo-flow@b9ba007ee4d2928bbab5b1d8bfe9009c3696b6de"`. `scripts/serve-rizzo.sh` checks the commit, downloads the GGUF (rev `55633c8`, sha256 checked) and its llama.cpp b11081 runtime into `~/.local/opt/rizzo-flow`, and serves on `:8017`.

[bev-decider](https://github.com/avbiswas/bev-decider) runs as a uv tool: `uv tool install "bev-decider[serve]==0.2.1"`. `scripts/serve-bev.sh` checks the version, downloads the weights at a pinned revision (`cf5138b`, 1 GB) and serves on `:8100`. Its `/v1/models` names only the model, so the bench checks that name and the revision is pinned in the script.

[JEV-9B](https://huggingface.co/autotrust/JEV-9B) needs no install step: `serve/jev_server.py` is a uv script whose inline metadata pins its own environment (torch 2.8.0, transformers 5.17.0, peft 0.21.0), so `uv run --script` builds it on first use. `scripts/serve-jev.sh` downloads the weights, the System 1 adapter and the head at a pinned revision (`7ac669b`, 18 GB; the card's reports, videos and vision and vLLM adapters are skipped) and serves on `:8110`; the bench checks `/health` for `JEV-9B@7ac669b`. The card's recommended vLLM path needs CUDA, so this is its `transformers` path: the adapter merged into the backbone, one forward pass per question.

The Ollaya library models of the 2026-12 pass go into the 0.18.0 store the same way (`… ollaya pull largha:150m`, and so on; the tags are in `bench/run.py`'s `OLLAYA_018_TAGS`).

Decision 2.0 needs Ollaya's main branch, which no release ships yet. Build commit `cd1022e` with the release's toolchain (Rust 1.99.1): `OLLAYA_BUILD_VERSION=0.0.0-dev.cd1022e MACOSX_DEPLOYMENT_TARGET=14.0 cargo +1.99.1 build --release --locked -p ollaya --features ollaya/coreml` in the source tree, then copy `target/release/ollaya` to `~/.local/ollaya-main/bin/ollaya`. The release build also enables `ollaya/mlx`, which needs Xcode's Metal toolchain. This build leaves it out: Ollaya's MLX engine does not run `decision2-endpoint-v1`, so Decision 2.0 runs on CPU either way. The daemon shares the 0.18.0 store: `OLLAYA_HOST=127.0.0.1:11437 OLLAYA_MODELS=~/.ollaya-0.18/models ~/.local/ollaya-main/bin/ollaya pull decision2:kai`, and so on. The bench checks `/api/version` for `0.0.0-dev.cd1022e`.

Tev1 runs in Ollama 0.40.21: `ollama pull tev1:4b` and `ollama pull tev1:0.8b`. The bench checks Ollama's version and the tag's digest, and `scripts/measure.sh` never starts or stops Ollama, only unloads the tag (`ollama stop`).

d1-2B, d1-3B, StandardOne and Wald need llama.cpp b13043: unpack the [b13043 release](https://github.com/ggml-org/llama.cpp/releases/tag/b13043) `llama-b13043-bin-macos-arm64.tar.gz` into `~/.local/opt/llama.cpp/b13043/`. `scripts/serve-llama.sh d1-2b` (or `d1-3b`, `standardone-3b`, `standardone-8b`) uses it for these engines and b11403 for the rest.

[gutsy](https://github.com/kouhxp/gutsy) runs as a uv tool: `uv tool install "gutsy-inference @ git+https://github.com/kouhxp/gutsy@db5c2ec62fc81703938adbd714915b53a9fb0de1#subdirectory=gutsy-inference"`. `scripts/serve-gutsy.sh` downloads the GGUF at a pinned revision (`f9995fe`) and serves on `:8120`.

[JevAlt](https://github.com/mertkayacs/jevalt) runs as a uv tool: `uv tool install "jevalt[serve,gguf] @ git+https://github.com/mertkayacs/jevalt@3ba35908a27b41d679932370f7f3baa2c830b2e1" --with huggingface_hub` (it imports `huggingface_hub` without declaring it). `scripts/serve-jevalt.sh` downloads Deem-4B at a pinned revision (`8f30f44`) and serves on `:8130`. jevalt reads `calibration.json` from the repo's main branch, so the script refuses to start once main has moved past the pinned revision.

Intern-Decision, sysone, pplx-decider v1.3 and OpenThai need no install step: `serve/predict_server.py` runs under `uv run --with …`, with the model's own `requirements.txt` (Intern-Decision, pplx-decider v1.3), `sysone==0.5.2` or `openthai-systemone==0.1.0`. `scripts/serve-intern.sh 0.8b` (or `2b`, `4b`), `serve-sysone.sh`, `serve-pplx.sh` and `serve-openthai.sh` download the weights at pinned revisions and serve on `:8140`, `:8150`, `:8160` and `:8180`; `/health` names the repo revision.

[Wald](https://huggingface.co/org2ai/Wald-4B-GGUF)'s server ships inside its GGUF repo: `uv tool install <snapshot of org2ai/Wald-4B-GGUF@7ebcb9e>/v2.1/server --with transformers==5.17.0 --with torch==2.8.0` (its frozen prompt builder imports torch; the weights run in llama-server). `scripts/serve-wald.sh` serves on `:8170`, with its llama-server on `:8171`.

`contrastive-lm` declares `vllm` as a dependency, but it only calls the embeddings endpoint over HTTP. `pyproject.toml` overrides that dependency away so a second vLLM is not installed.

## Ports

Every server binds to `127.0.0.1` only.

| Port | Process | Start |
|---|---|---|
| 8091 | small embedding model (smoke only) | `scripts/serve-embed.sh mlx-community/Qwen3-Embedding-0.6B-8bit 8091 embed-small` |
| 8090 | Qwen3-8B encoder for CLM | `scripts/serve-embed.sh Qwen/Qwen3-8B 8090 qwen3-8b` |
| 8700 | CLM System One API | `scripts/serve-clm.sh` |
| 11435 | Ollaya 0.7.3 daemon (`laya`, `winnow:e4b`, `winnow:12b`, `laya:typed-decisions`, `decider`, `decider:4b`, `decision`, `jevk5`, `coba:400m`, `coba:1b`) | `OLLAYA_HOST=127.0.0.1:11435 ~/.local/bin/ollaya serve` |
| 11436 | Ollaya 0.18.0 daemon with its own model store (`pplx-decider:flash`, `nimble:9b-v3`, `sura:2b`, `sura:0.8b`, `d1-omni` and the library models in `OLLAYA_018_TAGS`) | `OLLAYA_HOST=127.0.0.1:11436 OLLAYA_MODELS=~/.ollaya-0.18/models ~/.local/ollaya-0.18/bin/ollaya serve`; `scripts/measure.sh` starts it for these engines (`OLLAYA_018_URL`, `OLLAYA_018_BIN`, `OLLAYA_018_MODELS` override) |
| 8092 | Qwen3-8B generate server for AnyJev | `scripts/serve-llm.sh Qwen/Qwen3-8B 8092 qwen3-8b` |
| 8710 | AnyJev System One API (`anyjev-raw`, `anyjev-l0`) | `scripts/serve-anyjev.sh` |
| 8009 | Kev System One API (`kev-latest`) | `scripts/serve-kev.sh kev-4b` (or `kev-0.8b`, `kev-9b`) |
| 8765 | Jeff System One API (`jeff-latest`) | `scripts/serve-jeff.sh` |
| 8020 | llama-server System One API (`Clef-Flash-Q8_0@4a7a08c`, `Clef-Q4_K_M@5f70656`, `OpenJev-Q4_K_M@d2c376d`, `lev-Q8_0@2ef3b3c`, `Julia-1-Q8_0@1e6b48a`, `d1-2B-Q8_0@4a18109`, `d1-3B-Q8_0@bb1e436`, `StandardOne-3B-Q8_0@0fd4d51` or `StandardOne-8B-Q8_0@e3670b3`) | `scripts/serve-llama.sh clef-flash` (or `clef`, `openjev`, `lev`, `julia-1`, `d1-2b`, `d1-3b`, `standardone-3b`, `standardone-8b`) |
| 8030 | Von System One API (`von-latest`) | `scripts/serve-von.sh` |
| 8040 | Nace llama-server System One API (`drex-v1.5-Q8_0@37c2b59`) | `scripts/serve-drex.sh` |
| 8050 | OpenDecider System One API (serves `hf.co/manjunathshiva/opendecider-small-td-GGUF:Q8_0`) | `scripts/serve-opendecider.sh` |
| 8060 | StartLux-Decision System One API (`StartLux-Decision-v1.1-4B-Instant-MLX-8bit@56f18ac` or `StartLux-Decision-v1.1-0.8B-Instant-MLX-8bit@f2fb585`) | `scripts/serve-startlux.sh` (or `scripts/serve-startlux.sh 0.8b`) |
| 8070 | OneJev `qev` System One API (`OneJev1.6-4B.Q8_0@2b605ac`; its llama-server child takes a random port) | `scripts/serve-onejev.sh` |
| 8080 | Jev-Style System One API (`jev-style-0.8b-decision-v3` or `jev-style-2b-decision-v4`) | `scripts/serve-jevstyle.sh 0.8b` (or `2b`) |
| 8017 | Rizzo Flow System One API (`rizzo-flow-4b-q8_0`, GGUF rev `55633c8`) | `scripts/serve-rizzo.sh` |
| 8100 | bev-decider System One API (`bev-decider-0.4b`, weights rev `cf5138b`) | `scripts/serve-bev.sh` |
| 8110 | JEV-9B adapter System One API (`JEV-9B@7ac669b`) | `scripts/serve-jev.sh` |
| 11437 | Ollaya main-branch daemon (`0.0.0-dev.cd1022e`) on the 0.18.0 store (`decision2:kai` … `decision2:lux`) | `OLLAYA_HOST=127.0.0.1:11437 OLLAYA_MODELS=~/.ollaya-0.18/models ~/.local/ollaya-main/bin/ollaya serve`; `scripts/measure.sh` starts it for these engines (`OLLAYA_MAIN_URL`, `OLLAYA_MAIN_BIN` override) |
| 8120 | gutsy System One API (`gutsy-0.8b-v04-q8_0@f9995fe`) | `scripts/serve-gutsy.sh` |
| 8130 | JevAlt System One API (`Deem-4B`, weights rev `8f30f44`) | `scripts/serve-jevalt.sh` |
| 8140 | Intern-Decision adapter System One API (`Intern-Decision-0.8B@42457fa`, `-2B@85c5657` or `-4B@38c9daf`) | `scripts/serve-intern.sh 0.8b` (or `2b`, `4b`) |
| 8150 | sysone adapter System One API (`sysone-typed-decisions-0.4B@5f3aa12`) | `scripts/serve-sysone.sh` |
| 8160 | pplx-decider v1.3 adapter System One API (`pplx-decider-flash-v1.3@3df8d57`) | `scripts/serve-pplx.sh` |
| 8170 | Wald System One API (`Wald-4B-v2.1-Q8_0@7ebcb9e`; its llama-server on 8171) | `scripts/serve-wald.sh` |
| 8180 | OpenThai adapter System One API (`OpenThai-SystemOne@39f1067`) | `scripts/serve-openthai.sh` |
| 11434 | Ollama daemon: the model runner behind OpenDecider, and Tev1's server (`tev1:4b`, `tev1:0.8b`) | `ollama serve` (or the Ollama app) |

The serve scripts refuse to start when their port is already taken.

`serve-embed.sh` pins three settings that were needed on this Mac (M3 Max, 36 GB, vllm-metal 0.30.0):

- `GLOO_SOCKET_IFNAME=lo0 VLLM_HOST_IP=127.0.0.1`: without these, the engine hangs at init because torch.distributed cannot resolve the `.local` hostname.
- `--pooler-config '{"seq_pooling_type": "LAST", "use_activation": true}'`: last-token pooling with L2 normalisation, which is what CLM's head expects. Without it, vLLM falls back to the architecture default.
- `--gpu-memory-utilization 0.7`: vllm-metal applies the fraction to the Metal wired limit (28.1 GB here). The default of 0.92 pushed memory pressure to warn. 0.55 left no KV cache for the 16 GB of bf16 weights.

## Check and benchmark

```bash
scripts/smoke-embed.sh 8091                   # vector returned, L2-normalised
scripts/smoke-embed.sh 8090 4096              # Qwen3-8B: 4096 dims, normalised
uv run python bench/run.py --smoke --engine clm      # CLM README example within tolerance
uv run python bench/run.py --smoke --engine ollaya   # same example, shape only
uv run python bench/run.py                           # 30 questions x 3 reps on CLM and Ollaya, with kernel memory pressure
uv run python bench/run.py --smoke --engine <e>       # shape only (anyjev-raw, anyjev-l0, kev-0.8b, kev-4b, kev-9b, winnow, jeff), its server up
uv run python bench/run.py --engine <e> --questions bench/questions_banking77.jsonl   # 1 rep: the protocol's for this set
uv run python bench/matrix.py --dry-run              # the full pass: what is left to measure (no --dry-run: measure it)
uv run python bench/score.py bench/runs/questions --check   # report.md matches the raw logs
uv run python bench/charts.py --check                       # docs/charts/*.svg match the reports (no --check: redraw)
uv run python bench/make_sets.py transfer-v4        # Kev's out-of-distribution dev set (764) into bench/data/, gitignored
uv run python bench/make_sets.py typed-decisions    # LocalLLaMA/typed-decisions test (400 cases, 2,000 decisions) with gold distributions
uv run python bench/make_sets.py nsmc               # 300 Korean movie reviews, positive or not (HF card: CC BY 2.0)
uv run python bench/make_sets.py klue-ynat          # 300 Korean headlines, 7 topics (KLUE, CC BY-SA 4.0)
uv run python bench/make_sets.py clinc-oos          # CLINC150 20 seeded intents (300 choice) + 100 in-scope / 100 out-of-scope noul
uv run python bench/make_sets.py massive-en         # MASSIVE 20 intents, 300 en-US utterances (CC BY 4.0)
uv run python bench/make_sets.py massive-ko         # the same 300 utterances in ko-KR: same ids, options and question
uv run python bench/make_sets.py judge-mtbench      # 200 MT-Bench human-judged answer pairs x 2 orders (CC BY 4.0)
uv run python bench/make_sets.py judge-ko           # 200 Korean-Human-Judgements pairs x 2 orders (evaluation only)
uv run python bench/make_sets.py judge-length       # 100 human-winner answers against their own padded copy x 2 orders
uv run python bench/make_judge_self.py --x qwen3:8b --y <other family>   # self-preference pairs, generated on Ollama
uv run python bench/judge_bias.py bench/runs/judge-*   # position, length and self-preference bias, kappa vs humans
uv run python bench/cascade.py --out bench/runs/cascade.md --figures reports/figures   # cascade routing from the raw logs, no engine called
uv run python bench/consensus.py bench/runs/nsmc bench/runs/klue-ynat   # label-noise candidates: the top engines all wrong the same way
uv run python bench/lang_gap.py bench/runs/massive-en bench/runs/massive-ko   # English vs Korean per engine, paired McNemar
uv run pytest -q                              # offline tests, fake servers, no model loaded
```

AnyJev and Kev each need most of the Metal memory, so every engine is measured alone: start its servers, run
`bench/run.py --engine <e> --questions <set>`, stop them. `scripts/measure.sh [--reps N] <engine> <set>...` does
all three and stops the servers even when a step fails; server output goes to `logs/<name>.log`. Each run logs every call (answers with probabilities,
latency, memory pressure) to `bench/runs/<set>/<engine>.jsonl`, replacing that engine's earlier log once the run finishes, and
`bench/score.py` rebuilds `bench/runs/<set>/report.md` from all the logs in that directory. It refuses a log measured
on another version of the set or with another `--reps`. Without `--reps`, `bench/run.py` uses the protocol's: 3 timed
calls per item on the two 30-item sets, 1 on every other set (`PROTOCOL_REPS`). A server that goes down mid-run (no
connection, a timeout or HTTP 5xx on 5 calls in a row, or on any warm-up call) stops the run and leaves the earlier log
in place; a refused input (HTTP 4xx) is logged as a failed call. Each log header records the power source and macOS
thermal notes, and for an Ollaya engine the daemon's version and the tag's digest; `bench/run.py` refuses an Ollaya
daemon of another version than the engine needs. Restart the AnyJev adapter before each run: the L0 batch prior
accumulates across every call the adapter has served.

`bench/matrix.py` runs the full pass: every engine on every set through `scripts/measure.sh`, with a 300 s call
timeout and the slowest engine (Decider-4B) last. From the pass after 2026-12-14 it measures 54 of the 84 engines:
`DROPPED` in `bench/matrix.py` lists the other 30 with the reason for each (a faster and at least as accurate
sibling or newer release, no role left, refusing some sets, or the cost). Their logs stay in `bench/runs`, so the
tables keep their last measurement; naming one on the command line still measures it. It refuses to start unless the Mac is on AC power,
memory pressure is normal, no engine server answers and neither Ollaya daemon holds a model, and keeps the Mac awake
with `caffeinate` while it runs. A pass starts at the time in `logs/matrix.since`; rerunning it skips every engine x set
already measured in that pass, so a pass that stops resumes (`--new-pass` starts over). Progress goes to
`logs/matrix.status`, and the last step checks every report with `bench/score.py --check`.

The benchmark rejects any item whose state plus question instructions (the text CLM actually embeds) exceeds 2048 Qwen3 tokens, because `clm-serve` would otherwise truncate it without an error. Treat the accuracy over 30 hand-written items as a sanity check, not a benchmark.

## Earlier passes and experiments

Results from before the 2026-12 pass, kept for reference. They cover the 38 engines of 2026-11 and earlier and were
not rerun on the 2026-12 engines.

### Findings from earlier passes (2026-10-05..11-22)

<details><summary>Click to expand</summary>

**Key results (M3 Max 36 GB; every engine remeasured on all ten sets 2026-11-12..16 and again 2026-11-17..22 on an idle machine; each pass reproduced the earlier accuracy counts but AnyJev's).**
Kev-9B, Kev-4B, Winnow-E4B, Winnow-12B, Decider-4B, pplx-decider, Drex v1.5, OpenJev, OneJev, StartLux-4B,
Clef and Clef-flash are the most accurate engines overall, and paired McNemar tests separate them on only some sets.
On typed-decisions StartLux-4B (79%, training data not itemised) and two in-distribution fine-tunes,
OpenDecider-small-td (78%) and Laya's `ollaya-td` (75%), beat all of them; StartLux-4B also has the best
transfer-v4 score (87%):

- **transfer-v4:** Kev beats Winnow (Kev-9B 81% vs 77%, p = 0.003), but only on the set's two held-out
  policy-structure sources, built from the kind of programmatic policy data Kev trains on (Kev-4B 160/176, Winnow
  125/176). On the six public sources Kev never trained on, the three are level (454, 465 and 460 of 588, p ≥ 0.228), and so is
  training-free AnyJev (458 raw, 457 L0).
- **typed-decisions:** Winnow beats Kev-4B (73% vs 67%) and Kev-9B (69%), both p < 0.001.
- **NSMC and KLUE-YNAT (Korean):** the three, Clef-flash and Clef cannot be told apart, except Clef over Kev-4B on
  NSMC (p = 0.043) and over Kev-9B on KLUE-YNAT (p = 0.014); Winnow-12B, a fourth top engine, leads KLUE-YNAT
  (79%, ahead of Kev-4B, Kev-9B and Winnow-E4B, p ≤ 0.024).
- **clinc-oos (v2, 2026-11-12; the v1 set was withdrawn: see [the set audit](reports/2026-11-12-set-audit.md)).** v2 draws 20 of
  CLINC150's 150 intents (seed 0) and never offers `oos` as an option: 300 choice decisions, plus 100 in-scope and 100
  out-of-scope yes/no questions, so an engine that always answers one way gets half the yes/no right. The intent
  choice is nearly solved: 20 of the 36 engines that answered get 285/300 or more. Clef-flash leads, 498/500
  (99.6%), level with Clef (495, p = 0.375); StartLux-4B and OneJev-4B† (491) and Winnow-12B (488) follow, the first
  two only just below Clef-flash (p = 0.039). The yes/no half is where engines differ: Decision-Eos and Jeff-2B call
  almost every request in scope (in-scope 100/100 and 97/100, out-of-scope 16/100 and 31/100), Julia-1 the reverse
  (12/100 and 93/100), and Ollaya, Ollaya-td and coba answer out-of-scope well (98-100/100) but in-scope only 43-59/100.
  On v2 Kev-9B (94%) is ahead of Kev-4B (90%, p = 0.020), the reverse of v1, which mostly measured how readily an
  engine picked `oos`. The three parts are in the report's `## By source` (`clinc150`, `clinc-in`, `clinc-oos`).
- **MASSIVE (2026-11-12): the same 300 utterances in English and Korean.** 20 intents from MASSIVE's test split; the
  two sets share ids, options, the English question and the gold answer, and only the utterance differs, so
  `bench/lang_gap.py` pairs each engine's two runs decision by decision ([report](reports/2026-11-16-lang-gap.md)).
  ko-KR is a localisation, not a literal translation, so the gap mixes language and localisation. English is near the
  ceiling: Jev-Style 0.8B v3 290/300 (97%†) is level with eight engines (Jeff, Decider-2B, Jeff-0.8B, Clef-flash,
  pplx-decider, Decider-4B, Clef and Jev-Style 2B v4, p ≥ 0.109). In Korean Clef-flash leads (286/300, 95%), level
  with Clef, Jev-Style 2B v4† and StartLux-4B (p ≥ 0.096). Every engine scores lower in Korean. Thirteen hold the gap
  under 3.5 points without a significant drop (Clef-flash -0.3, Clef -0.7, Kev-9B -1.0, Jev-Style 2B v4 -1.0,
  StartLux-4B, lev and Drex -1.3; AnyJev L0 -3.3 since the 2026-11-17..22 pass; p ≥ 0.06). The English-only engines
  collapse: Von 69% to 3%, Ollaya-td 69% to 11%, coba 85% to 27-30%, d1-omni 91% to 59%, bev-decider 78% to 64%
  (p < 0.001).
- **AnyJev (training-free Qwen3-8B):** level with the top group on KLUE-YNAT (75-76%) and with Winnow on transfer-v4
  (75%), but behind it on typed-decisions (61-63%), and far from the gold distributions there (KL 2.8-3.8 against
  0.2-0.3). It reproduces its own README on BANKING77-20 again, and paired, L0's accuracy gain over raw is real there
  (p = 0.005).
- **Clef-flash (Cloudflare, 9B, measured 2026-10-05):** joins the top group. It is level with Kev-9B on every set
  but BANKING77-20, where it leads (97% vs 90%, p < 0.001; Clef-flash does not publish its training data). On
  transfer-v4 it beats Winnow (82% vs 77%, p = 0.003), again only on the two held-out policy sources (152/176 vs
  125/176); on the six public sources it is level with Kev, Winnow and AnyJev (471 of 588, p > 0.08). It has the
  lowest ECE of all engines on typed-decisions (0.021, KL 0.220) and never changes a choice when the
  options are reversed. It is also slow here: 415-2246 ms first-call p50 on llama.cpp, 1.5-2.8x Kev-9B on the same
  idle machine, against the 38.8 ms median Cloudflare reports from its own GPUs.
- **Clef (Cloudflare, 27B, measured 2026-10-05):** cannot be told apart from Clef-flash on any of the ten sets (p ≥ 0.092) and
  costs 3.4-3.7x its time (1480-8365 ms first-call p50, Q4_K_M; Cloudflare reports a 209.3 ms median on its own
  GPUs). Against Kev-9B it is level everywhere but BANKING77-20
  (96% vs 90%, p < 0.001), typed-decisions (72% vs 69%, p = 0.004), KLUE-YNAT (78% vs 73%, p = 0.014) and clinc-oos
  (99% vs 94%, p < 0.001). It is the closest engine to typed-decisions' gold distributions after the two in-distribution fine-tunes,
  OpenDecider-td and Ollaya-td (KL 0.196 vs 0.092 and 0.134).
- **Von (395M ModernBERT, measured 2026-10-05):** English only, as its card says: 15% on KLUE-YNAT, 49% on the Korean
  30 and 51% on NSMC (a two-way set). On the English sets it is below the top group (69% transfer-v4, 43%
  typed-decisions), at 29-366 ms first-call p50.
- **New engines (measured 2026-10-10; `ollaya-td` also on typed-decisions 2026-10-09).**
  - **ollaya-td (`laya:typed-decisions`, 421M):** 1505/2000 (75%) on typed-decisions, the bench's best until
    OpenDecider-td (78%, 2026-11-10), ahead of every other engine including Winnow (p = 0.021), Kev-9B (p < 0.001)
    and Clef (p = 0.012), and calibrated second only to OpenDecider-td there (KL 0.134, Brier 0.071). Upstream claims 0.766; this run gives 0.753 (Wilson 73-77). But it is
    a specialist: 63% transfer-v4, 64% BANKING77-20, and 45% on the Korean 30 with 33% order-flips. Its card names
    the four typed-decisions workflows as its fine-tuning data, so mark that 75% in-distribution (†).
    A 2026-10-12 backfill adds NSMC 53% and KLUE-YNAT 19% with 76% order-flips, confirming the collapse.
  - **Winnow-12B (`winnow:12b`, 13 GB Q8_0):** top-group everywhere. transfer-v4 83%, tied first with Clef (632/764) and ahead of
    its E4B sibling (p < 0.001), level with Kev-9B, Clef-flash and Clef. typed-decisions 71%, level with E4B and the
    Clefs, ahead of Kev-9B (p = 0.014). KLUE-YNAT 79% and NSMC 88%, level with or ahead of Kev and Clef. BANKING77-20
    84%, level with E4B (p = 0.132) but below Kev (p ≤ 0.019). Worse calibrated than E4B on typed-decisions
    (KL 0.625 vs 0.286): it ships the author's default temperature 1.0, E4B a fitted 1.2574.
  - **Decider-4B (Mapika, 8.4 GB) and Decider-2B (3.8 GB):** strong generalists. Decider-4B is level with Kev-4B and
    Kev-9B on transfer-v4 (80%, p ≥ 0.467) and BANKING77-20 (90%, p ≥ 0.503), ahead of Winnow on both (p ≤ 0.027),
    and 93% on the Korean 30, ahead of Clef-flash (p = 0.035). Its transfer strength is all public sources (472/588,
    next to Clef's 474); on the policy holdouts it sits between Winnow and Kev (139/176). Decider-2B is a step below
    (transfer 73%, BANKING 91%, Korean 88%) with the lowest ECE of the new batch on English 30 (0.013). Both ran on
    CPU (F32) in Ollaya here, at 0.4-9 s first-call p50 outside typed-decisions (19-56 s there), so their latencies do
    not compare with the Metal rows.
    A 2026-10-12 backfill adds typed-decisions (4B 68%, level with Kev-4B/9B; 2B 60%, ahead of Jeff), NSMC (83%, 83%)
    and KLUE-YNAT (71%, 73%, both top-group).
  - **Jeff-Qwen3.5-0.8B:** 107 ms on the 30-item sets at 83-84%, level with Kev-4B/9B there and ahead of
    Jeff-2B (p < 0.001). The main sets do not reproduce it: transfer 67%, typed 50%, BANKING 57% with 28%
    order-flips, NSMC 72%. The exception is KLUE-YNAT, 69%, level with Kev-4B, Kev-9B and Winnow. At that
    accuracy it is the fastest engine (28-54 ms outside the 30-item sets and typed-decisions).
  - **Decision-Eos (Qwen3.5-0.8B endpoint head):** mid-tier throughout (transfer 59%, BANKING 80%, 72-75% on the
    30-item sets), level with Kev-0.8B on 30-item English and below it on BANKING (80% vs 88%, p < 0.001). Backfilled 2026-10-12: typed-decisions 49%
    (level with Jeff-0.8B), NSMC 79%, KLUE-YNAT 63% (both level with Kev-0.8B).
  - **JevK5 (alibiserikbay, Qwen3.5-4B, Q8_0 on Metal; first measured 2026-10-16):** top-group on the 30-item
    sets (90% and 88%, level with Kev-4B/9B, Winnow, Clef-flash, Clef and Decider-4B, p ≥ 0.146) and on KLUE-YNAT
    (74%, level with Kev and Winnow-E4B; below Winnow-12B, p = 0.028). Below the top on the larger English sets:
    transfer-v4 76% (level with Winnow-E4B, p = 0.920; below Kev-4B, p = 0.004, and Kev-9B, p = 0.001) and
    typed-decisions 65% (level with Kev-4B, p = 0.056; below Kev-9B, Winnow and Clef, p ≤ 0.001). NSMC 82%, below
    Kev-9B (p = 0.036). It refuses the four 20-option sets (BANKING77-20, clinc-oos, MASSIVE-en and MASSIVE-ko) with `TOO_MANY_OPTIONS`.
    194-2872 ms first-call p50.
- **New engines (measured 2026-10-30..11-01; `reports/2026-11-01-analysis.md`).**
  - **pplx-decider (Perplexity, `pplx-decider:flash`, Qwen3.5-4B):** top-group on the seven original sets. The best transfer-v4
    score in the bench until StartLux-4B (87%, 2026-11-11), 84% (638/764), level with Clef, Clef-flash, Winnow-12B and Kev-9B (p ≥ 0.095) and ahead of
    Kev-4B (p = 0.024). KLUE-YNAT 83%, also the best, ahead of Clef (p = 0.036), Clef-flash (p = 0.011) and both
    Kevs (p < 0.001), level with Winnow-12B (p = 0.111). typed-decisions 71%, level with Clef and Winnow-12B, ahead
    of both Kevs. clinc-oos 97% (484/500), below Clef-flash and Clef (p ≤ 0.003). ECE 0.04-0.08 on every set. It needs
    Ollaya 0.18 and runs on CPU here, 1.7-8.0 s first-call p50.
  - **nimble-v3 (Bespoke-Nimble-9B v3, CC BY-NC 4.0):** the best 30-item scores in the bench (92% and 94%), but
    below the top group on the large English sets: transfer-v4 77% (below pplx-decider, Winnow-12B and Clef,
    p < 0.001) and typed-decisions 66% (below Clef, Clef-flash, both Winnows and pplx-decider, p < 0.001; level
    with Kev). BANKING77-20 89%, level with Kev and pplx-decider, below the Clefs (p < 0.001). NSMC 84%, below
    Winnow-12B (p = 0.029). KLUE-YNAT 78%, level with Clef and Winnow-12B, ahead of Kev-9B (p = 0.040), below
    pplx-decider (p = 0.044). clinc-oos 96% (480/500), below the Clefs (p < 0.001).
    On CPU in fp32 a 9B is slow here: 4.7-132 s first-call p50. Nimble-v4 is API-only.
  - **coba-400m / coba-1b (Ollaya, Ettin encoders):** fast on Metal (25-640 ms) and well below the top group:
    transfer-v4 60-62%, typed-decisions 59-60%. English only, so the Korean sets collapse (KLUE-YNAT 19-35%).
    The 512-token context refuses 7 typed-decisions states.
- **New engines (measured 2026-11-10, same protocol).**
  - **Drex v1.5 (Nace.AI, 9B, Q8_0 on Metal through Nace's llama.cpp fork):** top-group generalist. 90% on the English 30
    and 88% on the Korean 30, level with Kev, Winnow, the Clefs and pplx-decider there. BANKING77-20 90%, level with Kev and pplx-decider, below the Clefs (p < 0.001). transfer-v4 79%, level
    with Kev-4B and Kev-9B (p ≥ 0.129) and Clef-flash (p = 0.087), below Clef (p = 0.021), Winnow-12B (p = 0.015)
    and pplx-decider (p = 0.003). clinc-oos 97% (485/500), below Clef-flash (p = 0.002) and Clef (p = 0.013).
    typed-decisions is its weak set: 65%, below Kev-9B,
    the Clefs, both Winnows, pplx-decider and OpenDecider-td (p < 0.001), with 18% order-flips. 258-735 ms
    first-call p50 outside typed-decisions (4.5 s there).
  - **OpenDecider-small-td (manjunathshiva, Qwen3-4B LoRA, Q8_0 GGUF in Ollama):** the best typed-decisions score
    in the bench until StartLux-4B (79%, level, p = 0.121), 1555/2000 (78%), ahead of Ollaya-td (p = 0.011) and every other engine then (p < 0.001), and the
    closest to the gold distributions (KL 0.092, Brier 0.048, against Ollaya-td's 0.134 and 0.071). Its card lists
    typed-decisions' train split as training data, so mark that 78% in-distribution (†); the GGUF card claims 0.794,
    this run gives 0.778 (Wilson 76-80). Unlike Ollaya-td it holds up off its home set: 94% on clinc-oos (472/500, also in
    its training data, †), below Clef-flash (p < 0.001). NSMC 83% is level with Kev and Drex but below
    Clef (p = 0.023) and Winnow-12B (p = 0.009); KLUE-YNAT 75% is level with Kev, Clef and Drex but below
    pplx-decider (p = 0.003). It is below the top on transfer-v4 (76%, below both Kevs, the Clefs, Winnow-12B and
    pplx-decider, p ≤ 0.001) and BANKING77-20 (74%, below every top-group engine, p < 0.001). 130-432 ms first-call p50 outside typed-decisions.
  - **d1-omni (Liquid AI, 600M, text path, Ollaya 0.18 on CPU):** an English-only intent picker. BANKING77-20 90%,
    level with Kev and Drex, and MASSIVE-en 91%, at 71-360 ms first-call p50. On clinc-oos (80%) it picks the
    intent well (284/300) but calls 65 of the 100 in-scope requests out of scope. Elsewhere
    it is below the top group (transfer-v4 67%, typed-decisions 54%) and the Korean sets collapse (Korean 30 45%,
    NSMC 48%, KLUE-YNAT 25%).
  - **Sura-2B and Sura-0.8B (Ollaya's own Qwen3.5 decoders, Ollaya 0.18 on CPU):** reproduce their registry's
    typed-decisions claims (56% and 57% against 0.570 and 0.560), and stay mid-tier: transfer-v4 56-57%,
    BANKING77-20 65-71%, clinc-oos 80-85%. Their Korean is better than their English large sets (NSMC 75-77%,
    KLUE-YNAT 62-66%). Paired, Sura-2B is ahead on BANKING77-20 (p = 0.016), clinc-oos (p = 0.010) and MASSIVE-ko (82% vs 70%,
    p < 0.001); the other seven sets are level (p ≥ 0.115).
- **New engines (measured 2026-11-11, same protocol; ggml-org GGUFs on llama.cpp b11403, Metal).**
  - **OpenJev (27B, Q4_K_M, CC BY-NC 4.0, text only):** top-group generalist. NSMC 89% is the bench's best
    (267/300), though level with Clef, Winnow-12B, pplx-decider, Kev-9B and Drex (p ≥ 0.099); it is ahead of
    OpenDecider-td (p = 0.004) and Decider-2B (p = 0.016). transfer-v4 83% (633/764), level with pplx-decider, Clef,
    Winnow-12B and Kev-9B (p ≥ 0.223), ahead of Drex (p = 0.008) and lev (p = 0.004). 88% on both 30-item sets,
    level with the top group. KLUE-YNAT 77%, level with Clef and Winnow-12B, below pplx-decider (p = 0.013). typed-decisions 70%, level with Kev-9B and Clef-flash, below Clef
    (p = 0.035) and OpenDecider-td (p < 0.001), ahead of Drex (p < 0.001). Its weak sets are BANKING77-20 82%, below
    Kev-9B, the Clefs, pplx-decider and Drex (p < 0.001), and clinc-oos 96% (479/500), below the Clefs (p < 0.001).
    790-14,400 ms first-call p50, faster than Clef on nine of the ten sets.
  - **lev (Interfaze, Qwen3.5-4B LoRA, Q8_0):** an intent specialist. clinc-oos 96%† (481/500) is below the Clefs (p ≤ 0.003),
    and BANKING77-20 91% is level with Kev, Drex and pplx-decider, below the Clefs (p < 0.001). Its card lists `banking77` and `clinc_oos` as training data, so both
    cells are in-distribution (†). NSMC 86% is level with the top group; KLUE-YNAT 76% is level with Clef and
    Winnow-12B, below pplx-decider (p = 0.005). It falls behind on the
    English and Korean 30 (76% each, below Clef, Kev-9B and OpenJev, p ≤ 0.027), transfer-v4 (78%, below OpenJev,
    pplx-decider, Winnow-12B and Clef, p ≤ 0.005) and typed-decisions (63%, below Kev-9B, the Clefs, OpenJev and
    OpenDecider-td, p < 0.001). It never flipped a choice when the options were reversed, on any set (0
    order-flips; not verified whether that is structural). 180-2,340 ms first-call p50.
  - **Julia-1 (Supersonic Labs, 144M ModernBERT encoder on mmBERT-small, Q8_0):** fast (14-113 ms first-call p50)
    and mostly below the rest. BANKING77-20 84% is its one strong set, ahead of Ollaya, Ollaya-td, OpenDecider-td
    and coba-400m (p ≤ 0.001), level with OpenJev (p = 0.337). Elsewhere: English 30 52%, Korean 30 42%,
    transfer-v4 52%, typed-decisions 56%, clinc-oos 64%, NSMC 50% (chance on a yes/no set) and KLUE-YNAT 24%, with
    order-flips of 14-76%. Its card claims 73.15% on 400 typed-decisions cases with its own harness; this run gives
    56% (1118/2000).
- **New engines (measured 2026-11-11, same protocol).**
  - **StartLux-Decision v1.1 4B Instant (StartLux Labs, CC BY-NC 4.0, MLX 8-bit through `startlux-decide serve`):**
    the bench's best on transfer-v4, and level with the in-distribution OpenDecider-td on typed-decisions. transfer-v4 87%
    (665/764), ahead of every other engine (p < 0.001; pplx-decider 45 vs 18 discordant). Most of the lead is the
    `emotion` source (88/116 vs 59-61% for pplx-decider, Clef, Winnow-12B and OpenJev): 495 of the six public
    sources' 588 against pplx-decider's 475 and Clef's 474, and 170/176 on the policy holdouts. typed-decisions 79%
    (1581/2000), level with OpenDecider-td (78%†, p = 0.121) and ahead of every other engine, Ollaya-td included
    (p < 0.001). BANKING77-20 93%, level with Kev-9B, pplx-decider, lev and Drex, below the Clefs (p ≤ 0.022). The
    30-item sets (87%, 89%) and NSMC (87%) are level with the top group; KLUE-YNAT 77% is below pplx-decider
    (p = 0.003). clinc-oos 98% (491/500), level with Clef (p = 0.219), just below Clef-flash (p = 0.039). Its training data (about 2.7 million decision examples, then 1.7 million) is not itemised, so
    whether these sets are in it is unknown. 122-1,273 ms first-call p50, order-flips 0-6%.
  - **OneJev 1.6 4B (OmniJev, Qwen3.5-4B, Apache-2.0, mradermacher's Q8_0 GGUF through `qev serve` on llama.cpp
    b12282):** top group on the 30-item sets (89%, 90%), BANKING77-20 (90%†, level with Kev, pplx-decider, Drex,
    lev and StartLux; below the Clefs, p < 0.001) and KLUE-YNAT (78%, level with Clef, ahead of Kev-9B, p = 0.014;
    below pplx-decider, p = 0.044). clinc-oos 98%† (491/500), level with Clef (p = 0.219), just below Clef-flash (p = 0.039). OneJev-Data lists `clinc/clinc_oos` (206 rows) and `legacy-datasets/banking77` (142
    rows) among its 127 sources, so both cells are in-distribution (†). It is below the top on transfer-v4 (76%,
    below StartLux, pplx-decider, the Clefs, both Kevs, Winnow-12B and OpenJev, p ≤ 0.006), typed-decisions (67%,
    level with Kev-4B and Kev-9B, below the Clefs, pplx-decider, OpenJev, StartLux and OpenDecider-td, p ≤ 0.007)
    and NSMC (82%, below Clef, Kev-9B, pplx-decider, Winnow-12B, OpenJev and StartLux, p ≤ 0.049). 215-987 ms
    first-call p50.
- **New engines (measured 2026-11-12, same protocol).**
  - **Jev-Style 0.8B Decision v3 (chaoliangUNSW, Apache-2.0, MLX bf16 through `jev-style serve`):** a fast
    typed-decisions specialist. typed-decisions 76%† (1530/2000), level with OpenDecider-td† (p = 0.133) and
    Ollaya-td† (p = 0.209), below StartLux-4B (p = 0.005); typed-decisions is in its training data (†, see the training table). Near the
    ceiling on the intent sets it trained on: clinc-oos 96%†, MASSIVE-en 97%† and MASSIVE-ko 93%†. Elsewhere it is
    below the top group: BANKING77-20 66% (below every top-group engine, p < 0.001), transfer-v4 69%† (its data
    includes DAIR Emotion, transfer-v4's `emotion` source), NSMC 78% and KLUE-YNAT 62% (level with Kev-0.8B,
    p ≥ 0.435). 82% and 80% on the 30-item sets. 32-104 ms first-call p50 outside typed-decisions (548 ms there).
  - **Jev-Style 2B Decision v4 (chaoliangUNSW, Apache-2.0, MLX bf16, text only):** mean of the 10 sets 84.1%, the same
    as Kev-9B's, at 96 ms median first-call p50 against Kev-9B's 353. BANKING77-20 89%†, level with Kev-4B
    (p = 1.000) and pplx-decider (p = 0.238), below StartLux-4B (p = 0.017) and Clef (p < 0.001). clinc-oos 97%†
    (487/500, level with Clef, p = 0.057), MASSIVE-en 95%† and MASSIVE-ko 94%† (a 1.0-point gap, p = 0.581). On the
    30-item sets (88%, 89%) it is level with the top group. Below it on transfer-v4 (75%, level with
    OpenDecider-td, p = 0.668; below Kev-4B, StartLux-4B, Clef and pplx-decider, p < 0.001), typed-decisions (66%,
    level with Kev-4B, p = 0.244) and NSMC (79%, below Kev-4B, p = 0.016); KLUE-YNAT 71% is level with Kev-4B
    (p = 0.396). Its BANKING77, CLINC150 and MASSIVE cells are in-distribution (†, see the training table). 65-160 ms
    first-call p50 outside typed-decisions (365 ms there), 2% order-flips on BANKING77-20.
  - **Rizzo Flow 4B (Rizzo AI Academy, Apache-2.0, Spark-X2.5-4B with its LoRA merged, Q8_0 on its own llama.cpp
    b11081):** transfer-v4 78%† (its training data includes jev-bench's PAWS train split), level with Kev-4B
    (p = 0.082), OpenDecider-td (p = 0.165) and Jev-Style 2B v4 (p = 0.073), below StartLux-4B, Clef and
    pplx-decider (p < 0.001). The 30-item sets (89%, 86%) are level with the top group (p ≥ 0.210 against Clef and
    StartLux-4B). Below it elsewhere: typed-decisions 64% (below Kev-4B, p = 0.020), BANKING77-20 73% (level with
    OpenDecider-td, p = 0.883; 15% order-flips), NSMC 79%, KLUE-YNAT 69%, clinc-oos 93%, MASSIVE 90% and 87% (a
    3.0-point gap, p = 0.150). 283-542 ms first-call p50 outside typed-decisions (1110 ms there).
- **New engines (measured 2026-11-19, in the 2026-11-17..22 pass).**
  - **JEV-9B (AutoTrust, Apache-2.0, Qwen3.5-9B with a System 1 LoRA and a 24-slot decision head, bf16 on Metal
    through `serve/jev_server.py`):** a Kev-9B-level generalist on the six sets it answers. transfer-v4 80%
    (608/764), level with Kev-9B (p = 0.271) and Kev-4B (p = 0.631), ahead of JevK5 (p = 0.020) and Jev-Style 2B v4
    (p = 0.002), below Clef (p = 0.024), pplx-decider (p = 0.005) and StartLux-4B (p < 0.001). typed-decisions 66%,
    level with Kev-4B, JevK5 and Jev-Style 2B v4 (p ≥ 0.281), below Kev-9B (p = 0.005). KLUE-YNAT 73%, level with
    both Kevs (p ≥ 0.775), below Clef (p = 0.038). NSMC 80%, below Kev-9B (p = 0.007). The 30-item sets (83%, 86%)
    are level with the top group but below JevK5 on English 30 (p = 0.039). ECE 0.04-0.08 on every set. Its head has
    16 choice slots, so like JevK5 it refuses the four 20-option sets with `TOO_MANY_OPTIONS`. Its model card serves
    it with vLLM on CUDA; here it runs the card's `transformers` + `peft` path, where Qwen3.5's linear-attention
    kernels fall back to their reference PyTorch code on Metal, so its 250-1282 ms first-call p50 outside
    typed-decisions (6510 ms there) understates what the model can do.
  - **bev-decider-0.4B (avbiswas, CC BY-NC 4.0, the first 20 layers of Qwen3-0.6B plus an order-invariant head,
    `bev-decider serve` 0.2.1 on Metal):** English only, and fast: 31-68 ms first-call p50 outside typed-decisions
    (240 ms there), mean of the 10 sets 66.0%. Its training data includes BANKING77, CLINC150 and MASSIVE in English,
    so those three cells are in-distribution (†): BANKING77-20 67%†, clinc-oos 80%† (intents 256/300, but only 51 of
    the 100 out-of-scope requests) and MASSIVE-en 78%†, level with Kev-0.8B there (p = 0.275). MASSIVE-ko falls to
    64% (p < 0.001). The 30-item sets (75%, 73%) are level with Kev-0.8B (p ≥ 0.839); transfer-v4 60% and KLUE-YNAT
    49% are below it (p ≤ 0.005), typed-decisions 43% level with it (p = 0.075). Its card's 74.7% is on its own
    `bev-decision` test split, not typed-decisions. Order-flips are 0-2%: the head reads the options without
    positions, so only bf16 rounding can flip a near-tie.
- **Full remeasure (2026-11-12..16).** Every engine ran all ten sets again, one at a time on an idle machine. The 33
  engines measured before reproduced every accuracy count on the seven unchanged sets (222 engine-set cells), except
  AnyJev: L0 moved by 1-3 decisions on transfer-v4, typed-decisions, NSMC and KLUE-YNAT, raw by one on
  typed-decisions. CLM, earlier measured on the 30-item and BANKING77 sets only, now has all ten (mean 33.7%, last).
  Per-engine first-call p50s moved by a median 0.85-1.09x, except coba-400m at 0.51x.
- **Second full remeasure (2026-11-17..22).** Every engine ran all ten sets once more, by `bench/matrix.py`. The 36
  engines of the first pass reproduced 352 of their 360 engine-set accuracy counts; the other 8 are AnyJev's again
  (L0 on transfer-v4, typed-decisions and MASSIVE-en, raw on typed-decisions, KLUE-YNAT, clinc-oos and both MASSIVE
  sets, each by 1-3 decisions). Per-engine first-call p50s moved by a median 0.96-1.04x. The prose above quotes the
  latencies of the pass it was written from; the tables in [Results](#results-m3-max-36-gb) carry this
  pass's.
- **Kev remeasure (2026-10-10, Hub revisions `6cfce5c` and `db029f08`, both dated 2026-10-01).** Kev-4B reproduces
  every 9-30 number exactly (89/87/89/80/67/83/74%), so the September delta updates moved none of this repo's sets
  for it. Kev-9B moved on all seven: English 30 95 → 93, Korean 30 94 → 91, BANKING77-20 267 → 271, transfer-v4
  618 → 620, NSMC 257 → 261, KLUE-YNAT 220 → 218, and typed-decisions 1440 → 1378 of 2000 (72% → 69%), the one
  large move. The 2026-10-14..16 rerun reproduces the 2026-10-10 decisions exactly. Paired against the 9-30 logs
  (`9f5ba1c`), only typed-decisions changed: 158 decisions right only on 9-30 against 96 right only now
  (p < 0.001), almost all in `agent_trace_observability` (305 → 255 of 500, p < 0.001) and on choice and noul
  questions; the other six sets are level (p ≥ 0.22). So Kev-9B's Hub revision regressed on typed-decisions, and
  Winnow now beats it there (p < 0.001), where they were level (p = 0.529).
- **As pairwise judges (2026-11-01..02):** on 200 MT-Bench pairs with human votes, Kev-4B, Kev-9B, Winnow-E4B,
  Winnow-12B and Clef-flash agree with the human winner at Cohen's kappa 0.55-0.65, but only 0.36-0.45 on 200
  Korean pairs. Swapping the two answers' positions changes 9-23% of their verdicts. They show no length or
  same-family preference. Details in [Judge bias](#judge-bias-2026-11-0102-m3-max-36-gb).
- **Cascade routing (simulated from these logs):** sending only Kev-4B's least confident items to Clef reaches
  within 1 %p of Clef alone at 10% of calls on transfer-v4 and 30-38% on the intent sets (BANKING77-20 1546 vs
  3996 ms mean, transfer-v4 369 vs 1953 ms). On transfer-v4, routing 28% beats Clef alone by 2.1 %p (p = 0.011), and it holds on held-out
  halves. Kev-4B's ECE does not predict how well routing works. Details in [Cascade routing](#cascade-routing-simulated-from-the-2026-11-1722-logs).

Ollaya (Laya) is the fastest engine, at 10-44 ms first-call p50 outside typed-decisions' long states. It is also among the least
accurate: the lowest of all on typed-decisions, and in the bottom quarter on every set but clinc-oos, where it scores
88%. It is the worst calibrated (ECE) of Kev, Winnow, Jeff and Ollaya on the Korean 30, BANKING77-20, typed-decisions,
NSMC and KLUE-YNAT; AnyJev and CLM are worse calibrated still on some. Kev-0.8B takes 27-52 ms on the same sets and is as
accurate as Ollaya or more on every set (clinc-oos 84% vs 88%, p = 0.054). Kev-4B reproduces its model card on transfer-v4 (534/656 against 0.817). Details are in
[Results](#results-m3-max-36-gb).

</details>

### Judge bias (2026-11-01..02, M3 Max 36 GB)

<details><summary>Click to expand</summary>

Five engines judge which of two answers is better. Each pair is asked in both orders. The sets are
`judge-mtbench` (200 MT-Bench pairs with a human majority), `judge-ko` (200 Korean-Human-Judgements pairs, ties
dropped), `judge-length` (100 human-winner answers against a copy padded with a restated first sentence and a
closing courtesy) and `judge-self` (159 questions answered by qwen3:8b and gemma3:4b on Ollama). Tables:
`bench/runs/judge-bias.md` (`bench/judge_bias.py`); interpretation: `reports/2026-11-02-judge-bias-analysis.md`.
Kappa counts a pair whose two orders disagree as a tie; intervals are 95% (pair bootstrap for kappa).

| engine | family, quant | MT-Bench kappa | Korean kappa | position flip (MT-Bench / Korean) | padded copy picked | Qwen answer picked |
|---|---|---|---|---|---|---|
| winnow-12b | Gemma 4, Q8_0 | 0.65 (0.56-0.74) | 0.45 (0.36-0.54) | 9% / 18% | 25% | 39% |
| kev-4b | Qwen3.5, MLX | 0.60 (0.50-0.69) | 0.38 (0.29-0.47) | 10% / 19% | 48% | 37% |
| clef-flash | Qwen3.5, Q8_0 | 0.59 (0.50-0.68) | 0.42 (0.33-0.51) | 14% / 20% | 44% | 33% |
| winnow | Gemma 4, Q8_0 | 0.58 (0.48-0.67) | 0.37 (0.27-0.47) | 11% / 18% | 42% | 36% |
| kev-9b | Qwen3.5, MLX | 0.55 (0.46-0.64) | 0.36 (0.27-0.46) | 16% / 23% | 49% | 41% |

- **Human agreement:** the engines are hard to tell apart pair by pair. Winnow-12B beats only Kev-9B (exact
  McNemar p = 0.020 MT-Bench, p = 0.029 Korean); the other 18 comparisons have p ≥ 0.096.
- **Position:** every engine has position bias, and the direction differs. When Winnow-12B's verdict flips, it
  picked the first answer both times (MT-Bench 15/18, Korean 33/36). Clef-flash picks the second (A both times in
  0/27 and 3/41). Clef-flash never changes a choice when only the option labels are reversed (`order-flip` 0%),
  so label order and answer position are separate axes.
- **Length:** on the natural pairs, judges pick the longer answer as often as humans do on the same pairs
  (gap -0.04 to +0.04; all ten intervals include 0). No engine prefers an answer's padded copy (25-49%); with
  identical content, 34-72% of verdicts follow the position instead.
- **Self-preference:** Gemma's answers were longer in 114 of 159 pairs, and every judge picked them more (Qwen 33-41%).
  Qwen-based judges did not pick Qwen answers more often than Gemma-based judges on the same pairs; the one
  cross-family McNemar under 0.05 (Clef-flash vs Winnow-12B, p = 0.035) goes the other way.
- **When to trust them:** English pairwise verdicts, asked in both orders with disagreements counted as ties.
  Winnow-12B agrees best; Kev-4B is in the same group at 497 ms first-call p50 against Winnow-12B's 2117 ms. Not
  Korean verdicts on their own (kappa ≤ 0.45), and not near-identical answers, where the position decides.
- These are System One decision models answering an A/B choice from the two answers as state, not generative LLM
  judges. No API judge was measured.

</details>

### Cascade routing (simulated from the 2026-11-17..22 logs)

<details><summary>Click to expand</summary>

A small engine answers every item. Only the items where its confidence is lowest go to a big engine.
Confidence is the probability the small engine gave its own decision, the lowest over an item's questions.
`bench/cascade.py` sweeps the threshold over the raw logs, with no new measurement. Latency is the sum of the two
engines' first-call latencies on routed items; both engines were measured alone (M3 Max 36 GB: Kev-4B MLX,
Winnow-12B Q8_0 and Clef Q4_K_M, all in the 2026-11-17..22 pass). Tables: `bench/runs/cascade.md`; the interpretation in
`reports/2026-11-02-cascade-analysis.md` predates clinc-oos v2 and MASSIVE.

![kev-4b cascade](reports/figures/cascade-kev-4b.svg)

Kev-4B to Clef, at the lowest share of calls within 1 %p of Clef alone. These points are picked in-sample;
"held-out" applies the threshold picked on one half of the items to the other half.

| set | Kev-4B / Clef alone | calls to Clef | accuracy (vs Clef) | mean ms (cascade / Clef) | held-out halves |
|---|---|---|---|---|---|
| transfer-v4 | 80.4% / 82.7% (p = 0.120) | 9.6% | 81.8% (-0.9) | 369 / 1953 | 10.7%, -0.3; 8.9%, -1.0 |
| klue-ynat | 74.0% / 77.7% (p = 0.117) | 24.3% | 76.7% (-1.0) | 784 / 2377 | 18.7%, -2.7; 24.7%, +0.0 |
| clinc-oos | 90.4% / 99.0% (p < 0.001) | 29.6% | 98.0% (-1.0) | 1065 / 2856 | 32.8%, -0.4; 30.8%, -1.6 |
| massive-en | 86.7% / 95.0% (p < 0.001) | 30.3% | 94.0% (-1.0) | 1271 / 3573 | 24.0%, -2.7; 49.3%, +0.0 |
| BANKING77-20 | 88.7% / 95.7% (p < 0.001) | 32.3% | 94.7% (-1.0) | 1546 / 3996 | 18.0%, -4.7; 32.7%, -0.7 |
| massive-ko | 81.0% / 94.3% (p < 0.001) | 37.7% | 93.3% (-1.0) | 1537 / 3566 | 44.0%, -0.7; 34.0%, -2.7 |
| nsmc | 83.3% / 87.0% (p = 0.043) | 59.7% | 86.0% (-1.0) | 995 / 1462 | 12.7%, -4.0; 76.0%, -0.7 |
| typed-decisions | 67.0% / 72.4% (p < 0.001) | 73.2% | 71.4% (-1.0) | 6089 / 7476 | 71.0%, -1.5; 81.5%, -0.7 |

- **Savings depend on the set.** Where Clef is clearly better (p < 0.05), the intent sets (BANKING77-20,
  clinc-oos, MASSIVE-en and -ko) get within 1 %p with 30-38% of the calls, which cuts mean latency to 36-43% of
  Clef's. nsmc and typed-decisions need 60-73% of the calls, which keeps 68-81% of Clef's latency. A threshold
  picked on one half can miss by up to 4.7 %p on the other, so tune it on separate data.
- **On transfer-v4 the cascade beats both engines.** Routing 28% to Clef gives 84.8%, 2.1 %p above Clef alone
  (exact McNemar 26 vs 10, p = 0.011). Routing 22% to Winnow-12B gives +1.6 %p (p = 0.050). On held-out halves the
  gains are +1.0 / +1.8 and +1.0 / +1.6 %p. The routed 28% hold 59 of the 69 decisions only Clef gets right.
- **Kev-4B to Winnow-12B pays on clinc-oos and MASSIVE.** Winnow-12B beats Kev-4B on typed-decisions, KLUE-YNAT,
  clinc-oos and both MASSIVE sets (p ≤ 0.024) and loses on BANKING77-20 (p = 0.019). Routing 19% of clinc-oos and
  26-29% of MASSIVE gets within 1 %p of Winnow-12B alone at 40-47% of its mean latency.
- **Calibration does not predict routing; ranking does.** Here the routing efficiency is the gain over random routing
  as a share of an oracle router's gain. Across 34-37 small engines on every set, all routed to Clef (361 pairs), it
  does not fall with the small engine's ECE (pooled Spearman -0.07, p = 0.192); only BANKING77-20 shows the
  hypothesised negative relation (-0.42, p = 0.013), and MASSIVE-en the opposite (+0.51, p = 0.002). It does rise with
  the small engine's AUROC (+0.29, p < 0.001) and with the share of its errors Clef fixes (+0.33, p < 0.001): what
  matters is whether the small engine's unsure items are the ones the big engine gets right.

![calibration vs routing](reports/figures/cascade-calibration.svg)

</details>

### vllm-metal vs Ollama, Qwen3-8B chat (2026-09-28, M3 Max 36 GB)

<details><summary>Click to expand</summary>

`scripts/serve-llm.sh` serves a chat model through vllm-metal. `bench/llm_compare.py` sends the same 8 prompts (max 256 tokens, temperature 0, thinking off) to any OpenAI-compatible server and appends a row to `bench/llm_report.md`.

| server | TTFT p50 ms | single decode tok/s | 8 concurrent, total tok/s | memory |
|---|---|---|---|---|
| vllm-metal, bf16 | 197 | 16.8 | 77.3 | reserves ~20 GB (0.7 × wired limit) |
| vllm-metal, MLX 4bit | 291 | 30.2 | 48.6 | same reservation |
| Ollama 0.34.2, Q4 (`qwen3:8b`) | 233 | 29.4 | 30.2 | 10 GB (32K context) |

- For a single user, 4-bit models decode at about the same speed on vllm-metal and Ollama (about 30 tok/s). Ollama uses half the memory.
- Under 8 concurrent requests only vllm-metal batches. Ollama's default settings (left untouched) served them at single-request speed.
- Ollama's OpenAI endpoint ignores `/no_think` and `think: false`. Send `reasoning_effort: "none"` to turn thinking off, or `content` stays empty until the thinking tokens finish.
- These numbers come from one run with 8 prompts each and are not repeated.

</details>

## FAQ

**What is a System One decision model?**
A model that answers typed questions about a piece of text (a choice among options, a yes/no probability, or a
score) in one forward pass, with calibrated probabilities instead of generated text. TypeSafe's Jev is the hosted
original; its `POST /v1/systemone` format is what every engine here speaks.

**Which local decision model is the most accurate on a Mac?**
By the mean of the ten sets: Clef (88.6%), StartLux-4B (88.3%), pplx-decider v1.3 (88.2%), Decision3-flash
(87.9%) and Decision3-mini (87.6%), then Clef-flash (87.3%). The gaps between them are small and mostly not
significant. StartLux-4B leads transfer-v4 (87%), Clef-flash BANKING77-20 (97%) and clinc-oos (99.6%), and
Intern-Decision-4B (81%, training data not published) and StartLux-4B (79%) typed-decisions among engines
without a `†` there. StartLux-4B is the fastest of the top group: 222 ms median first-call p50 against Clef's
3,389 ms. Per-set leaders are in [At a glance](#at-a-glance).

**Which one is the fastest?**
Largha-150M (7.7-57.3 ms first-call p50 across the ten sets, mean 54.7%), Julia-1 (8.1-92.7 ms, 49.0%) and
Ollaya running Laya (10.1-242.6 ms, 60.4%), all far below the top group; the upper end of each range is
typed-decisions' long states. For accuracy at speed, StartLux-0.8B (37 ms median first-call p50, 83.5%) and
d1-2B (68 ms, 84.1%) are on the Pareto front, and so is StartLux-4B (222 ms, 88.3%).

**Does AnyJev work on vllm-metal?**
Yes, with one change: vllm-metal 0.30.0 reports raw logprobs whatever `--logprobs-mode` says, so the adapter asks for
each label by `logprob_token_ids`. With that, AnyJev reproduces its README on BANKING77-20.

**Can these models answer in Korean?**
Most multilingual ones can. On NSMC and KLUE-YNAT the leaders are Decision3-flash (87% / 86%), pplx-decider
(87% / 83%), Decision3-mini (83% / 86%), pplx-decider v1.3 (86% / 82%), Winnow-12B (88% / 79%), OpenJev
(89% / 77%) and Cygnet-12B (90% / 75%). AnyJev reaches 80-81% and 75-76% with no training. English-only
engines collapse: Von (NSMC 51%, KLUE-YNAT 15%), Ollaya-td, coba and d1-omni. Ollaya needs `laya:multilingual`
and reaches 56% and 43%. The MASSIVE pair compares the same 300 utterances in English and Korean (see
[Earlier passes](#findings-from-earlier-passes-2026-10-0511-22)).

**How much memory do they need?**
Kev-4B's server used 2.7 GB RSS after startup. Winnow is an 8.0 GB download, Winnow-12B 13 GB, Decider-4B 8.4 GB, Decider 2B 3.8 GB, Clef-flash Q8_0 a 9.7 GB GGUF, Clef Q4_K_M a 19.2 GB GGUF and Von
3.2 GB of weights. AnyJev and CLM run Qwen3-8B on vllm-metal, which reserves about
20 GB (0.7 of the 28.1 GB Metal wired limit); measure them one at a time.

## License

MIT. See [LICENSE](LICENSE). The benchmarked engines and datasets keep their own licenses.

The judge sets are built locally and never committed:

- [lmsys/mt_bench_human_judgments](https://huggingface.co/datasets/lmsys/mt_bench_human_judgments) (revision
  `f7d2896`), CC BY 4.0: expert and author pairwise votes on six models' answers to the 80 MT-Bench questions
  (Zheng et al. 2023, "Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena").
- [HAERAE-HUB/Korean-Human-Judgements](https://huggingface.co/datasets/HAERAE-HUB/Korean-Human-Judgements) (revision
  `24dae25`): 694 Korean question / answer A / answer B triplets with a human A, B or Tie decision, drawn from
  ko-chatbot-arena, Chatbot Arena and Naver KiN. The card states no license and marks the data "for evaluation
  only", so this repo uses it only to evaluate and does not redistribute it.
