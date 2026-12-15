# 소형(1B 미만/encoder 기반) Jev-style "System One" 결정 모델의 공개 벤치마크 주장과 typed-decisions 리더보드

## Key Question 1: 각 엔진이 공개한 정확도/레이턴시 수치는 무엇이고, 어떤 벤치마크·하네스에서 나왔나

### Takeaway
대부분의 엔진은 typed-decisions가 아닌 자체 split·자체 하네스에서 수치를 내며, typed-decisions에서 직접 측정한 경우도 "오염 제거 전/후" 버전이 섞여 있다. 이 레포(local-jev-bench)의 400-case/2,000-decision typed-decisions 테스트와 직접 비교 가능한 저자 발표치는 Julia-1, Largha-150M, bev-decider, sysone-0.4B, Ollaya-td 정도뿐이다.

### Cited Findings
- **Julia-1 (SupersonicLabs, 144M, mmBERT-small 기반):** 모델카드가 2026-09-24 측정 기준 "typed decisions: 1,463/2,000 73.15%"를 명시적으로 발표한다(choice 71.33%, noul 80.67%, score 68.88% 세부 분해 포함). 같은 카드가 AG News 94.00%, DAIR Emotion 86.00%, Banking77 파일럿 64.00%, MASSIVE(52개 로케일) 71.50%도 보고한다. 레이턴시 수치는 카드에 없다 — [SupersonicLabs/Julia-1 모델카드](https://huggingface.co/SupersonicLabs/Julia-1).
- **Largha-150M (Phocinae-Largha-150M-v1, 144.3M, mmBERT-small, Ollaya `largha:150m`):** 현재 헤드라인 수치는 typed-decisions 영어 기준 "0.791 accuracy (the curated clean re-score)"이며, 학습 데이터가 전혀 본 적 없는 1,500개 decision에서는 0.989를 보고한다. 중국어(번역된 케이스)에서는 0.848 — [BENCHMARKS.md](https://github.com/Phocinae/Phocinae-Largha-150M-v1/blob/main/BENCHMARKS.md).
- **Largha-150M의 "이전에 일부만 본 split" 주석(README가 지목한 바로 그 캐비어):** BENCHMARKS.md는 이전 헤드라인 0.906이 "measured on a partly-seen split"이었고 지금은 "withdrawn as a headline"이라고 명시한다. 원인은 "the v1.1 fine-tune mix included a 500-item correction pool mined from test-split predictions"로, 2,000개 중 500개가 오염되어 있었다. 이를 제거하자 0.906 → 0.791로 떨어졌고, 저자들이 2026-10-10에 스스로 공개한 뒤 벤치마크 관리자가 재채점했다 — [BENCHMARKS.md](https://github.com/Phocinae/Phocinae-Largha-150M-v1/blob/main/BENCHMARKS.md).
- **bev-decider-0.4B (avbiswas):** 모델카드/데이터셋카드가 인용하는 74.7%는 typed-decisions가 아니라 avbiswas 자신의 `bev-decision` 테스트 split에서 나온 수치다(README 캐비어와 일치). WebFetch로 데이터셋카드를 직접 읽었으나 정확한 수치 재인용은 실패했고, 데이터셋카드는 "Support and intent routing" 도메인에 BANKING77/CLINC150/MASSIVE를 학습 소스로 명시한다 — [avbiswas/bev-decision 데이터셋카드](https://huggingface.co/datasets/avbiswas/bev-decision) (수치 74.7%는 이 repo README가 1차 인용원; 직접 재확인 못함, Gaps 참고).
- **Ollaya `laya:typed-decisions` (convaiinnovations, 421M 파인튠):** 외부 소스가 "laya:typed-decisions reaches 0.767 accuracy on typed-decisions, against 0.727 published for Jev 1.13 on the Laya card (Winnow's benchmark report has 0.738 for Jev on the same questions)"라고 인용한다. 베이스 체크포인트(`laya`, `laya:multilingual`)는 같은 소스에서 0.362/0.342로 훨씬 낮다 — 웹서치 결과(1차 출처 모델카드 URL은 검색 스니펫에 제공되지 않음, convaiinnovations/laya-typed-decisions로 추정).
- **sysone-typed-decisions-0.4B (forward-metric, Ettin-encoder-400m):** 모델카드가 "typed-decisions 테스트 셋(400 cases, 2,000 decisions)에서 accuracy 0.8025, KL from gold 0.0800, Brier 0.0438, ECE 0.1743"을 발표한다. 이 모델은 typed-decisions 학습 split으로 파인튠된 전문 모델이라고 카드가 명시한다 — [forward-metric/sysone-typed-decisions-0.4B](https://huggingface.co/forward-metric/sysone-typed-decisions-0.4B).
- **d1 계열 (Liquid AI):** 공식 블로그는 d1-3B와 d1-omni-600M에 대해 SQuAD 2.0·Civil Comments·MASSIVE intent·PubMedQA·BoolQ·XNLI·PAWS-X 7개 벤치마크의 평균 점수(d1-3B 82.9, d1-omni-600M 78.4)와 "Decision Index v0.2.1 (public split)"에서 d1-3B 48.57, d1-omni-600M 15.95를 보고한다. 레이턴시는 엣지(Jetson Orin Nano 등)와 GPU 표에서 8ms(RTX 4090, 단일 질문)부터 1,640ms(Jetson Orin Nano, 3.4K-토큰 state)까지 — [Liquid AI, "Open d1: Edge decision models for text, vision, and audio"](https://www.liquid.ai/blog/d1-open). 이 블로그는 d1-2B를 다루지 않는다; 이 repo README가 Hugging Face 저장소로 지목한 [LiquidAI/d1-2B-GGUF](https://huggingface.co/LiquidAI/d1-2B-GGUF), [d1-3B-GGUF](https://huggingface.co/LiquidAI/d1-3B-GGUF)의 구체적 숫자는 확인하지 못함(Gaps). 또 다른 블로그("Introducing d1: The most capable decision model, now with vision")는 d1이 "GPT-6.1 Sol의 4개 중 6개 실제 과업을 맞먹거나 능가, 비용은 19-200배 저렴"이라 주장한다 — [Liquid AI, "Introducing d1"](https://www.liquid.ai/blog/d1-decision-model).
- **gutsy-0.8b (kouhxp):** "JevBench 공개 항목에서 v0.3 0.723(47/48 easy tier, 61/72 original tier)" 및 "BoolQ 0.850, SNLI 0.879, CommonsenseQA 0.587", "BANKING77 테스트 split(제로샷, 77-way) 0.609"를 발표 — [kouhxp/gutsy GitHub](https://github.com/kouhxp/gutsy) (웹서치 스니펫 인용, 원문 재확인 필요).
- **OpenThai-SystemOne (iApp, 0.8B):** "Bespoke Labs의 공개 13-subset System One 벤치마크에서 v0.3 macro average 74.3", 태국어 held-out set에서 MASSIVE-th(60-way intents) 90.0, Prachathai topics 98.1, XNLI-th 77.1, SIB-200 Thai 77.9를 발표 — [iapp/OpenThai-SystemOne](https://huggingface.co/iapp/OpenThai-SystemOne), [iApp 블로그](https://iapp.co.th/en/blog/openthai-systemone-launch).
- **GLiClass v4 (knowledgator):** v4-edge는 "Balanced Accuracy 0.68, AUROC 0.75"를, v4-27b는 "Decision Index 0.3 Public index 61.74"와 "NLI 벤치마크 100.0% accuracy"를 발표 — [knowledgator/gliclass-v4-edge](https://huggingface.co/knowledgator/gliclass-v4-edge), [knowledgator/gliclass-v4-27b](https://huggingface.co/knowledgator/gliclass-v4-27b). 이 repo가 측정한 GLiClass-v4-2B/9B/large는 모델명이 다르므로(-2B/-9B/-large vs -edge/-27b) 직접 대응되지 않을 수 있음(Gaps).
- **DeBERTa-v3-large 제로샷 NLI (MoritzLaurer 계열):** MultiNLI-matched 0.912, MultiNLI-mismatched 0.908; 최신 `deberta-v3-large-zeroshot-v2.0`은 Amazon polarity 0.952, IMDB 0.923, app reviews 0.943, Yelp reviews 0.988을 발표한다. 이 숫자들은 모두 NLI/감성 분류이지 typed-decisions가 아니다 — [MoritzLaurer/DeBERTa-v3-large-mnli-fever-anli-ling-wanli](https://huggingface.co/MoritzLaurer/DeBERTa-v3-large-mnli-fever-anli-ling-wanli).
- **AnyJev (nokia-applied-research, training-free):** README가 "Qwen3-8B + BANKING77(20-way, 300 test items): raw 74.7% accuracy / flip 23.0%, L0 80.3% / flip 7.3%, L1 80.7% / flip 7.7%"를 발표한다 — [nokia-applied-research/AnyJev README](https://github.com/nokia-applied-research/AnyJev/blob/main/README.md).
- **Von (wfzyx, 395M ModernBERT):** 외부 소스가 "Banking77에서 0.803 accuracy, ECE 0.607"과 "jabr v2의 49개 과업에서 71.5% macro accuracy, 83.4% choice routing"을 인용하며, 모델카드가 Banking77을 학습 데이터로 명시한다고 전한다 — [wfzyx/von README](https://huggingface.co/wfzyx/von/blob/main/README.md), 정리 글 [Laya vs von: When the Vendor Benchmark Does Not Transfer](https://www.orcarouter.ai/blog/laya-vs-von).
- **sysone/Sura/coba:** 이 repo README 자체가 1차 출처로서 "Sura-2B/0.8B는 Ollaya 레지스트리의 typed-decisions 수치(0.570, 0.560)를 56%/57%로 재현한다"고 기록한다. Sura·coba의 독립된 공개 모델카드 수치는 웹서치로 확인하지 못함(Gaps).

### Inferences
- 공개 수치가 "typed-decisions 자체"를 가리키는 경우(Julia-1, Largha-150M, sysone-0.4B, Ollaya-td)는 모두 해당 저자가 typed-decisions 학습 split에 접근했거나(Largha, sysone, Ollaya-td) 최소한 typed-decisions를 평가 셋으로만 썼다고 주장(Julia-1)하는 모델들이다. 반대로 d1, GLiClass, DeBERTa-v3-large, OpenThai, gutsy처럼 "자체 벤치마크/Decision Index/NLI 벤치마크"를 쓰는 모델은 애초에 typed-decisions 수치를 발표하지 않는다 — 즉 저자가 typed-decisions 수치를 낸다는 것 자체가 그 모델이 typed-decisions에 더 가깝게 튜닝됐다는 신호로 읽을 수 있다.
- Largha-150M의 "0.906 → 0.791" 자진 철회 사례는, 저자가 직접 오염을 인정하고 공개 레포에서 헤드라인을 수정한 드문 사례다. 이 repo README의 "Largha's card says one of its earlier scores came from a partly seen split" 캐비어와 정확히 일치한다.

### Gaps
- bev-decider의 74.7% 수치를 WebFetch로 직접 재확인하지 못했다(데이터셋카드 본문에서 정확한 문구를 찾지 못함) — 이 repo README의 1차 인용("Its card's 74.7% is on its own `bev-decision` test split, not typed-decisions")을 그대로 신뢰해 인용했으나, 독립 2차 확인은 실패로 기록한다.
- LiquidAI/d1-2B-GGUF, d1-3B-GGUF HF 모델카드 자체의 수치(공식 블로그가 아닌 리포지토리 카드)는 확인하지 못했다.
- Tev1-0.8B/4B, Decima(base/small/agent), snap1-2b, CLM(Contrastive-LM)에 대해서는 신뢰할 만한 저자 발표 벤치마크 수치를 찾지 못했다. Tev1은 자체 `docs/DATASET.md`를 인용한다고 이 repo README가 적지만, 외부에서 그 문서의 구체적 수치는 확인하지 못했다.
- Ollaya `laya:typed-decisions`의 0.767/0.727/0.362/0.342 수치를 전한 웹 소스가 1차 모델카드 URL을 명시하지 않아, 원문 모델카드(`convaiinnovations/laya-typed-decisions`로 추정)에서 직접 재확인하지 못했다.

## Key Question 2: 저자 발표치와 이 repo 실측치 사이 격차는 얼마나 크고, 왜 나는가

### Takeaway
격차의 1차 원인은 거의 항상 "다른 테스트 셋"이다 — typed-decisions 동일 split을 쓴 극소수(sysone-0.4B, Largha, Ollaya-td)만 격차가 작거나 역전되고(학습 데이터 겹침 때문에 오히려 로컬 측정치가 더 높음), 그 외 전부(Julia-1, bev-decider, d1, GLiClass, DeBERTa, OpenThai, gutsy)는 애초에 비교 불가능한 벤치마크를 쓴다.

### Cited Findings
- **Julia-1:** 카드 73.15% vs 이 repo 측정 56%(1,118/2,000) — README가 명시. 같은 하네스(400 cases/2,000 decisions)에서 측정했다고 Julia-1 카드도 레포도 모두 말하지만, Julia-1 카드는 "decision-format examples from a private pipeline"를 학습 데이터로 쓴다고만 하고 정확히 무엇을 썼는지 공개하지 않는다 — [SupersonicLabs/Julia-1 모델카드](https://huggingface.co/SupersonicLabs/Julia-1), 로컬 README `bench/runs/typed-decisions/report.md`.
- **Largha-150M:** 공개 0.791(clean re-score) vs 이 repo 측정 87%†(1,935 of 1,935 graded, 13건 `STATE_TRUNCATED`로 제외) — 로컬 수치가 저자의 "clean" 수치보다 오히려 8%p 높다. 이는 Largha가 typed-decisions 학습 split으로 파인튠됐다고 양쪽 모두 명시하기 때문(in-distribution, `†`)이며, 저자가 "clean 재채점"에서 500건 오염 제거 후 보수적으로 낮춘 반면, 이 repo는 공개된 체크포인트를 그대로 테스트 split 전체(1,935건)에 돌려 다른 추출/채점 경로로 측정했다는 뜻이다. 두 수치가 같은 2,000-decision 코퍼스를 가리키지만 "클린 재채점 방법론"이 다르다.
- **bev-decider-0.4B:** 카드의 74.7%는 typed-decisions가 아니라 자체 `bev-decision` split이고, 이 repo의 typed-decisions 측정치는 43%다 — 두 숫자는 애초에 같은 벤치마크가 아니므로 "격차"라고 부를 수 없다. 영어 전용(BANKING77-20 67%†, clinc-oos 80%†, MASSIVE-en 78%†는 학습 데이터 in-distribution, 저자도 명시).
- **d1-omni-600M:** Liquid AI 블로그 평균 78.4(SQuAD/Civil Comments/MASSIVE/PubMedQA/BoolQ/XNLI/PAWS-X)와 이 repo의 10-set 측정(영어 30 85%, MASSIVE-en 91%, 한국어 전반 붕괴 — Korean 30 45%, KLUE-YNAT 25%, MASSIVE-ko 59%)은 과업 구성이 전혀 다른 벤치마크라 직접 비교가 불가능하다. 단, "d1-omni의 영어 지능은 멀쩡하고 한국어가 무너진다"는 공통 패턴은 Liquid AI 블로그가 다국어 수치를 별도로 보고하지 않는다는 점과 함께 보면, 한국어가 d1-omni 학습 분포 밖임을 시사한다(추론).
- **sysone-typed-decisions-0.4B:** 카드 0.8025 vs 이 repo 측정 79%† — 거의 일치(소수 % 차이), 둘 다 typed-decisions 테스트 split(400/2,000) 전체를 썼고 학습 데이터도 같은 train split이라고 모두 명시하므로, 이 조합이 이 repo에서 가장 "재현에 성공한" 사례다.
- **Ollaya-td (`laya:typed-decisions`):** 업스트림 주장 0.766/0.767 vs 이 repo 측정 75.3%(1,505/2,000, Wilson 73-77) — README가 직접 명시("Upstream claims 0.766; this run gives 0.753"). 거의 1%p 이내로, 역시 동일 테스트 split + 동일 train 분포 사례.
- **GLiClass:** knowledgator가 발표하는 수치(Balanced Accuracy 0.68, Decision Index 0.3 Public index 61.74, NLI 100%)는 모두 typed-decisions가 아닌 자체 벤치마크/Decision Index이며, 이 repo의 GLiClass-v4-2B(typed-decisions 57%)·v4-9B(64%)·large(47%)와는 비교 기준 자체가 다르다.
- **DeBERTa-v3-large / ModernBERT-large (NLI cross-encoder):** 저자 발표 91-98%는 MNLI/감성분류 NLI 과업이고, 이 repo의 typed-decisions 측정치(54%, 51%)는 완전히 다른 과업(typed yes/no·choice·score)이다. 격차의 원인은 "같은 벤치마크에서 못한 것"이 아니라 "애초에 다른 과업을 NLI 템플릿으로 우회해 푼 결과"다.

### Inferences
- 격차의 크기와 방향에는 뚜렷한 패턴이 있다: (1) 동일 split·동일 2,000-decision 코퍼스 + 학습 데이터 in-distribution(sysone, Ollaya-td, Largha) → 격차가 1-8%p로 작거나 로컬이 더 높음. (2) 다른 벤치마크/하네스(bev-decider, d1, GLiClass, DeBERTa, OpenThai, gutsy, Von) → "격차"라는 개념 자체가 성립하지 않고, 숫자를 나란히 두면 오해만 생긴다. (3) 같은 typed-decisions를 가리키지만 "평가 전용"이라 주장(Julia-1)하면서 실제로는 큰 폭(73.15% → 56%)으로 떨어지는 경우만 "순수한 일반화 격차"로 볼 수 있다 — 단, Julia-1 카드가 학습 데이터를 공개하지 않아 이것이 일반화 실패인지 숨은 오염 해소(저자가 Largha처럼 자진 공개하지 않았을 뿐)인지는 구분할 수 없다(Gaps로도 이어짐).

### Gaps
- Julia-1의 73.15% → 56% 격차가 순수 일반화 실패인지, Largha 사례처럼 아직 공개되지 않은 학습-테스트 오염/방법론 차이가 있는지는 카드가 학습 데이터를 비공개로 두는 한 판별 불가능하다.
- Tev1, Decima, snap1-2b, CLM, gutsy의 BANKING77/typed-decisions 관련 저자 수치를 충분히 찾지 못해 격차 분석을 할 수 없었다.

## Key Question 3: BANKING77·CLINC150·MASSIVE·PAWS·emotion·typed-decisions·NSMC·KLUE-YNAT와의 학습 데이터 중복

### Takeaway
이 repo README의 training-data 각주가 이미 가장 포괄적인 1차 출처 모음이며, 외부 검색은 그 내용을 벗어나지 않거나(Von, AnyJev, bev-decider, sysone) 확인하지 못한 모델(Tev1, Decima, snap1-2b, coba, gutsy의 정확한 소스 목록)에 대해 추가 정보를 주지 못했다.

### Cited Findings
- **Von:** 모델카드가 "Banking77과 dair-ai/emotion(split 미명시)"을 학습 데이터로 열거한다 — README 각주와 일치. 외부 소스는 "Banking77이 training data의 customer intent routing task cluster에 포함된다"는 것만 재확인했고 정확한 split은 명시하지 못했다 — [wfzyx/von README](https://huggingface.co/wfzyx/von/blob/main/README.md).
- **bev-decider / bev-decision 데이터셋카드:** "Support and intent routing" 도메인에 "CLINC150, BANKING77, MASSIVE"를, "hard_50k" 서브셋 설명에 "CLINC150/BANKING77/MASSIVE options with definitions"를 명시한다 — README의 "BANKING77, CLINC150 and MASSIVE among its English sources (MASSIVE-ko is not marked)"와 일치 — [avbiswas/bev-decision](https://huggingface.co/datasets/avbiswas/bev-decision).
- **AnyJev:** training-free(Qwen3-8B as released)라서 애초에 이 목록의 어떤 데이터셋도 학습에 쓰지 않는다 — README와 일치.
- **sysone-0.4B:** typed-decisions 학습 split으로 전체 파인튠됐다고 카드가 명시 — README와 일치.
- **gutsy:** "BANKING77 테스트 split(제로샷, 학습에 없음)"이라고 외부 소스가 전하는데, 이는 README가 "gutsy CLINC150 and MASSIVE"만 학습 데이터로 적은 것과 결이 맞는다(즉 BANKING77은 gutsy 학습 데이터가 아니라는 주장과 일치) — [kouhxp/gutsy](https://github.com/kouhxp/gutsy).
- **OpenThai-SystemOne:** README는 "OpenThai PAWS"만 학습 데이터로 적고, 외부 블로그는 태국어 데이터(MASSIVE-th, Prachathai, XNLI-th, SIB-200 Thai)를 "held-out, never in training"이라고 설명해 PAWS 외 다른 소스는 언급하지 않는다 — 상호 모순 없음, [iApp 블로그](https://iapp.co.th/en/blog/openthai-systemone-launch).

### Inferences
- 이 repo README의 training-data 각주(특히 "†" 표와 그 아래 표)가 사실상 이 영역에서 가장 신뢰할 수 있는 단일 소스다. 외부 검색은 그 내용을 재확인하는 데는 성공했지만(Von, bev-decider, AnyJev, sysone) 그 이상으로 새로운 사실을 추가하지 못했다.

### Gaps
- Tev1, Decima(base/small/agent), snap1-2b, coba(400m/1b), CLM, Jeff-Qwen3.5의 정확한 학습 데이터 목록(BANKING77/CLINC150/MASSIVE/PAWS/typed-decisions와의 중복 여부)을 보강하는 외부 소스를 찾지 못했다. README는 Jeff가 PAWS `labeled_final` train split을 썼다고 명시하지만, 이를 외부에서 재확인하지는 못했다(검색 예산 소진).
- NSMC·KLUE-YNAT과의 중복을 명시한 외부 소스는 전혀 찾지 못했다 — README가 지적하듯 lev만 `clinc_oos`/`banking77`을 "26개 공개 데이터셋 중 하나"로 공개할 뿐, 한국어 데이터셋과의 중복을 다루는 모델카드는 이번 조사에서 하나도 발견하지 못했다.

## Key Question 4: 공개 레이턴시/처리량 주장과 로컬 first-call p50 비교, Pareto front

### Takeaway
공개 레이턴시 주장은 거의 전부 벤더 자신의 GPU/서버 환경(Cloudflare 자체 GPU, Liquid AI의 RTX 4090/Jetson Orin Nano)에서 나온 것이라 이 repo의 "M3 Max, idle, 1개씩 직렬 측정" 조건과 런타임 자체가 다르다. Pareto front에 오른 5개 엔진(Largha-150M, Ollaya, coba-400m, StartLux-0.8B, d1-2B) 중 외부에서 저자 발표 레이턴시를 확인할 수 있었던 것은 d1(Liquid AI 블로그의 엣지/GPU 표)뿐이다.

### Cited Findings
- **d1-3B (Liquid AI 블로그):** RTX 4090에서 단일 질문 8ms, Jetson Orin Nano에서 3.4K-토큰 state 1,640ms라는 표를 발표한다 — [Liquid AI, "Open d1"](https://www.liquid.ai/blog/d1-open). 이 repo의 d1-2B(d1-3B 아님) first-call p50은 58.5-299.2ms(Metal, llama.cpp b13043, Q8_0)이며, d1-3B는 99.2-1,246.5ms다 — 로컬 README 표. 하드웨어(RTX 4090 GPU vs M3 Max 통합 Metal, llama.cpp Q8_0 양자화)가 다르므로 숫자를 그대로 나란히 비교할 수 없다.
- **Clef / Clef-flash (Cloudflare):** 이 repo README가 "Cloudflare reports a 209.3 ms median [Clef] / 38.8 ms median [Clef-flash] from its own GPUs"라고 인용하는 반면, 로컬 M3 Max의 llama.cpp Metal 측정치는 Clef 1,848.9-7,566.1ms, Clef-flash 523.2-2,150.6ms로 수십 배 느리다. README가 그 차이를 "자체 GPU 서버 vs 로컬 llama.cpp Metal"로 명시적으로 설명한다(1차 출처는 이 repo 자체이며, 이번 조사는 Cloudflare의 원문 발표치를 독립적으로 재확인하지 못함, Gaps).
- **Ollaya(`laya`):** 외부 소스가 "laya가 421M 파라미터"라고 재확인하지만, 공개된 지연시간 수치(ms 단위 벤더 발표)는 찾지 못했다. 이 repo의 측정치는 10.1-36.7ms(typed-decisions 제외)로, Pareto front에서 "가장 빠른" 엔진으로 README가 지목한다.

### Inferences
- 공개 레이턴시 주장은 벤더가 과업·하드웨어·배치 조건을 자유롭게 고를 수 있어, "이 repo의 idle M3 Max 단독 측정"과 근본적으로 다른 측정 대상이다. 특히 Cloudflare의 자체 GPU 클러스터 수치(Clef 209ms)와 로컬 llama.cpp Metal 수치(1,849-7,566ms) 사이 수십 배 격차는 "모델이 느려진 것"이 아니라 "서빙 스택(배치 크기, GPU 종류, quant)이 바뀐 것"임을 README 자체가 캐비어로 못박고 있다.
- Pareto front의 나머지 네 엔진(Largha-150M, Ollaya, coba-400m, StartLux-0.8B)은 이번 조사에서 벤더가 발표한 ms 단위 레이턴시 수치를 전혀 찾지 못했다 — 이들의 "빠르다"는 주장은 모델 크기(150M/400M/0.8B)에서 간접 추론되는 것이지, 1차 출처가 명시한 숫자가 아니다.

### Gaps
- Cloudflare Clef/Clef-flash의 "자체 GPU 38.8ms/209.3ms" 수치를 Cloudflare 1차 발표(블로그/모델카드)에서 직접 재확인하지 못했다 — 이 repo README의 재인용만 확보했다.
- Largha-150M, Ollaya, coba-400m, StartLux-0.8B, StartLux-4B, Clef(27B)에 대한 벤더 자체 레이턴시/처리량 숫자는 이번 조사의 검색 범위 안에서 찾지 못했다.

## Key Question 5: typed-decisions 공개 리더보드(LocalLLaMA/typed-decisions) 현황과 이 repo의 채점 방식 비교

### Takeaway
리더보드 상위권을 조회한 두 차례 검색이 서로 다른 모델명·점수를 반환해 신뢰도가 낮다 — 조회 시점/스냅샷이 다르거나 검색 요약이 불완전할 가능성이 있다. 두 결과 모두 공통적으로 알려주는 것은 "0.75-0.82 사이의 소수 모델이 최상위"라는 범위뿐이며, 어느 쪽도 이 repo가 측정한 84개 엔진 중 하나와 이름이 겹치지 않는다. 채점 방식은 이 repo가 400-case/2,000-decision 테스트 split 전체를 매 콜마다 첫 타임드 콜로 그레이딩하는 반면, 리더보드 자체의 정확한 채점·집계 방법은 확인하지 못했다.

### Cited Findings
- **WebSearch 스니펫 1(검색 요약, 1차 소스 아님):** "Quyet-1.0-Large (31B) at 0.791 accuracy", "meraGPT Decider 1 at 0.768 accuracy", "Baseten Mammoth 1 (27B) at 0.768 accuracy"를 상위권으로, 별도로 "Darwin-27B-ZTC-v5 Tops the Typed Decisions Leaderboard with a 0.81 Accuracy Score"라는 DEV Community 글 제목을 인용한다 — [DEV Community, Darwin-27B-ZTC-v5](https://dev.to/ai_openfree_b23025ef075cf/darwin-27b-ztc-v5-tops-the-typed-decisions-leaderboard-with-a-081-accuracy-score-1ol6).
- **WebFetch 결과(huggingface.co/datasets/LocalLLaMA/typed-decisions 직접 조회):** "onyul-ai/YURIS-ZS - 0.82", "FINAL-Bench/Darwin-27B-ZTC-v5 - 0.81", "FINAL-Bench/Darwin-27B-RSI-Decision - 0.78", "FINAL-Bench/Darwin-27B-ZTC - 0.74", "empiriolabsai/aplomb-1 - 0.74"를 상위 5개로 반환했다. 또한 "visible dataset"의 테스트 split을 "100 rows (from 300 training rows in agent_trace_observability subset), 5 distinct questions per case"로 요약했다 — [huggingface.co/datasets/LocalLLaMA/typed-decisions](https://huggingface.co/datasets/LocalLLaMA/typed-decisions).
- **두 결과의 불일치:** Darwin-27B-ZTC-v5는 두 조회 모두에서 0.81로 일치하지만, 1위(Quyet-1.0-Large 0.791 vs YURIS-ZS 0.82)와 2-3위 구성이 다르다. 두 결과 모두 "meraGPT Decider 1"·"Baseten Mammoth 1"과 "onyul-ai/YURIS-ZS"가 동시에 등장하지 않아, 같은 리더보드의 서로 다른 스냅샷을 본 것인지 요약 오류인지 구분할 수 없다.
- **이 repo의 채점 방식(1차 출처, README):** "30-item sets ran 3 reps; every other set ran 1 rep, plus a reversed-option call where the set has choice questions ... Accuracy is graded per decision (item x question) from each item's first timed call." typed-decisions는 400 cases/2,000 decisions 전체를 1회 돌리고(reversed-option 콜 포함), 첫 타임드 콜의 답으로 채점한다 — 로컬 README "Results" 섹션.
- **StartLux-4B가 이 repo typed-decisions에서 79%(1,581/2,000)로 1위**이고, Intern-Decision-4B가 81%로 StartLux-4B를 근소하게 앞서지만(p = 0.044, Holm 보정 후 유의하지 않음) 학습 데이터가 공개되지 않았다 — 로컬 README. 공개 리더보드의 0.74-0.82 상위권 점수대와 "같은 숫자 범위"라는 점은 두 평가가 유사한 난이도의 과업임을 시사하나, 리더보드의 모델(Quyet/Darwin/YURIS/Mammoth/aplomb-1 등) 중 어느 하나도 이 repo가 측정한 84개 엔진 목록에 포함되어 있지 않다.

### Inferences
- 두 차례의 서로 다른 리더보드 스냅샷이 전혀 겹치지 않는 모델명을 보여준다는 사실 자체가, 이 리더보드가 빠르게 갱신되거나(새 제출이 기존 상위권을 밀어냄) 검색 엔진의 요약이 신뢰할 수 없다는 신호다 — 어느 쪽이든 "현재 1위가 누구인가"를 자신 있게 말할 수 없다.
- 이 repo의 400-case/2,000-decision 테스트와 리더보드의 "visible dataset 100 rows, agent_trace_observability subset 5 questions"라는 설명이 서로 다른 규모를 가리킨다는 점에서, WebFetch가 본 것은 리더보드 데이터셋의 서브셋(또는 뷰어가 보여주는 일부 config)일 가능성이 높고, 전체 400-case/2,000-decision 테스트 split과 반드시 같은 대상이 아닐 수 있다.

### Gaps
- typed-decisions 리더보드의 정확한 현재 1위·2위·3위와 점수, 그리고 리더보드가 "accuracy" 외에 KL from gold·Brier·ECE를 어떻게 집계·정렬하는지(이 repo README가 언급하는 "KL from gold," Brier, ECE 메트릭과 리더보드 자체의 표시 방식) 확정하지 못했다 — 두 차례 조회가 서로 다른 모델/점수를 반환해 신뢰할 수 있는 단일 답을 주지 못했다.
- 리더보드의 테스트 split 정의(이 repo의 "400 cases, 2,000 decisions"와 동일한 것인지, 공개된 게 test split 전체인지 일부인지)를 1차 출처(데이터셋카드의 split 설명)로 명확히 확인하지 못했다.
- 리더보드 채점이 "첫 콜만 쓰는지," "reversed-option을 섞는지," "질문 단위로 채점하는지" 등 이 repo의 프로토콜과 정확히 어떻게 다른지 확인할 외부 자료를 찾지 못했다.
