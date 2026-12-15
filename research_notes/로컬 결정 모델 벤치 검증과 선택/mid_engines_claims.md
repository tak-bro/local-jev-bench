# 2B-4B Jev-style "System One" 결정 모델 — 저자 공개 수치 vs 로컬 측정치

## 저자가 어떤 벤치마크·수치를 공개하는가, 어떤 하네스로

### Takeaway
각 엔진은 서로 다른 벤치마크(JevBench public 231개, typed-decisions, Decision Index, Ollaya Bench, DecideBench, 자체 regression set, DecisionBench 등)로 숫자를 발표하며, 같은 엔진이라도 벤치마크가 다르면 숫자가 전혀 다르다. local-jev-bench 의 "typed-decisions" 세트와 겹치는 벤치마크를 쓰는 엔진(Decision3 계열, OpenDecider-td, lev, Rizzo Flow, Deem-4B, JevK5)은 로컬 수치와 거의 일치하거나(±1-2pt) 아주 가깝게 재현된다. typed-decisions 와 겹치지 않는 벤치마크(Decision Index, JevBench public, 자체 regression set)를 쓰는 엔진은 로컬 결과와 직접 비교가 안 된다.

### Cited Findings
- **StartLux-Decision v1.1 4B/0.8B Instant** — 0.8B 모델 카드: Decision Index 0.2.1 38.86, JevBench public 179/231, Intern-Decision 평균 정확도 비교 85.03%, yes/no 1문항 지연 8.3ms — [HF model card](https://huggingface.co/startlux-models/StartLux-Decision-v1.1-0.8B-Instant). 4B 모델: Decision Index 0.3(public subset) 67.88, DecisionPivot pair accuracy 41.5%, vLLM BF16 상에서 single-request median 지연 256토큰 31ms/1024토큰 41ms/4096토큰 72ms/8192토큰 142ms — [HF model card](https://huggingface.co/startlux-models/StartLux-Decision-v1.1-4B-Instant). 0.8B: Decision Index 0.3 53.75, DecisionPivot pair accuracy 8.1%. 학습 데이터는 "2단계: 1단계 약 270만 개 결정 예시로 전체 가중치 파인튜닝, 2단계 약 170만 개 추가 예시로 양방향 프롬프트 어텐션 어댑터 학습 후 병합"이라고만 서술하고 출처 데이터셋은 비공개 — arXiv 2610.17309 abstract, [HF model card](https://huggingface.co/startlux-models/StartLux-Decision-v1.1-4B-Instant).
- **pplx-decider-flash v1.2/v1.3 (Perplexity)** — v1.3 27B: Artificial Analysis Decision Index 2.1(독립, 2026-11-14) 70.4점(22개 중 6위), calibration error 0.064, 비용 $68/백만 task, 지연 289ms. Jev Decision Index 0.4.1(독립, 2026-11-12): 67.67점(301개 중 29위), calibration error 0.042 — [systemonemodels.org](https://systemonemodels.org/models/pplx-decider/). flash v1.3(4B): Artificial Analysis Index 64.1(22개 중 13위), calibration 0.112, $34/백만, 178ms; Jev Index 55.14(301개 중 103위), calibration 0.072. v1.2→v1.3 비교: "judge와의 일치율 93.98%(v1.3) vs 93.68%(v1.2)". 학습 데이터는 "여러 Index 벤치마크의 공식 train split 위에서 학습, test set에 대해 decontamination 수행"이라고만 서술, TaskSource 데이터셋도 개발에 포함되었다고 언급 — 같은 출처.
- **Decision3 nano/lite/mini/flash/edge (Ollaya library, vLLM Semantic Router 계열 Qwen3.5 파인튜닝)** — Ollaya 라이브러리 페이지: **typed-decisions(zero-shot, 400 state)** d3:edge 0.422, d3:lite 0.526, d3:nano 0.625, d3:mini 0.737, d3:flash 0.712; **Ollaya Bench(macro accuracy)** d3:edge 0.632, d3:lite 0.670, d3:nano 0.756, d3:mini 0.788, d3:flash 0.790; pooled ECE: edge 0.092, lite 0.077, nano 0.062, mini/flash 0.030; RTX 5090에서 5문항 지연: edge 28ms, lite 65ms, nano 89ms, mini 202ms, flash 317ms — [ollaya.dev/library/d3](https://ollaya.dev/library/d3). 카드는 "두 벤치마크 모두에 학습하지 않았다(zero-shot)"고 명시. 별도로 Ollaya Bench 14-task chance-corrected accuracy에서 pplx-decider:flash 73.7, jeb:27b 69.1, d3:mini 68.0, d3:flash 67.8 — [GitHub PR #146](https://github.com/ollaya-dev/ollaya/pull/146).
- **Decision 2.0 Kai/Eos/Sol/Nox/Lux(+Vega 27B, 로컬엔 없음) (vLLM Semantic Router)** — MI325X 단일 요청 지연: Vega 119.6ms, Lux 37.1ms, Nox 33.5ms, Sol 25.7ms, Eos 25.1ms, Kai 18.5ms. **JevBench public 231문항**에서 exact-label accuracy: Kai 단독 65.80%, Auto(라우팅) 82.25%, Vega 단독 87.88% — [GitHub PR #48](https://github.com/apolinario/decision-index/pull/48), [vllm-sr.ai blog](https://vllm-sr.ai/blog/vela-2-0-open-foundation-routing-models/). 개별 Eos/Sol/Nox/Lux 단독 JevBench 수치는 검색으로 못 찾음(gap).
- **Decision 1.0 Eos (vLLM Semantic Router, 구세대, local-jev-bench 의 "Decision-Eos" 행)** — Decision-1.0-Eos-0.8B 모델 카드: 54-task, 3,766문항 벤치마크에서 전체 61.89%, 세부 Decisions 65.94%, Composition 46.04%, Reading 70.31%, Inference 81.67%, Transfer 52.01%(가중치 Decisions 30%, Composition 25%, 나머지 각 15%). Decision 1.0 라인업에서 Eos가 Lux/Nox/Sol보다 낮은 순위라고 서술 — [HF model card](https://huggingface.co/vllm-sr/Decision-1.0-Eos-0.8B), arXiv 2611.18629.
- **OneJev 1.6 4B (OmniJev)** — Decision Index 0.3 public subset(37개 벤치, 140,178 요청)에서 62.01점(v1.5의 54.89에서 상승), "25B 미만에서 이보다 높은 점수는 없음". DecisionBench에서 primary accuracy 75.87%(23,900/23,900, 전부 응답). H200 1280x720 스크린샷 기준 질문 1개 64ms, 10개 한 요청 104ms(문항당 10.4ms) — [HF card](https://huggingface.co/OmniJev/OneJev1.6-4B), [HF card](https://huggingface.co/OmniJev/OneJev-4B), [GitHub PR #76](https://github.com/Hanno-Labs/decision-bench-results/pull/76).
- **Intern-Decision 0.8B/2B/4B (internlm)** — suite 평균: 0.8B 79.38%→2B 84.68%→4B 90.02%. Typed Decision 벤치마크 자체: 0.8B 77.35%, 2B 79.35%, 4B 80.55% — [arXiv 2610.22131](https://arxiv.org/pdf/2610.22131), [HF card](https://huggingface.co/internlm/Intern-Decision-0.8B).
- **Kev-4B / Kev-0.8B (jaredpalmer/kev)** — transfer-v4(6개 미학습 공개 소스 + held-out 정책 구조, 656문항)에서 Kev-4B 0.838, Kev-0.8B 0.697 — [systemonemodels.ai](https://systemonemodels.ai/jared-palmer/kev), model-card 페이지들. *주의*: 과제 설명문이 언급한 "Kev-4B 카드 0.817"은 이번 검색으로 재현하지 못했다 — 버전/리비전 차이일 수 있어 미검증으로 남긴다(gap).
- **Jev-Style 2B v4 / 0.8B v3 (chaoliangUNSW/lawrence3699)** — 2B v4: JevBench public 231문항 74.9%(easy 100%, standard 94.4%, hard 51.4%), MASSIVE 1.1 intent(59 intent, 51 locale) macro accuracy 74.3%. 2B v3: JevBench 73.6%(170/231), "Qwen3.5-2B 계열 중 최고"(decider-2b 71.0%, open-jev-zefan-2b 64.5%), 0.8B v3 대비 +9.5pt. 0.8B v3: BANKING77에서 공식 Laya 체크포인트 대비 +19.0pt, typed-decisions 2,000문항에서 79.2%(Laya 동일 split 학습 체크포인트 대비 +2.6pt) — [GitHub 미러 lawrence3699](https://github.com/lawrence3699/Jev-Style-2B-Decision-v4), [HF card](https://huggingface.co/chaoliangUNSW/Jev-Style-0.8B-Decision-v3).
- **Decider-4B/2B (Mapika)** — GraduallyBench 85.0%(4B). 저자 자체 28-task held-out "regression set": Decider-4B v2.1 78.4%, Decider-2B v11 75.2%(0.752). JevBench public hard tier: 4B 64.9%, 2B 57.7% — [gradually.ai](https://www.gradually.ai/en/ai-models/decider-4b/), [GitHub MODEL_CARD](https://github.com/Mapika/decider/blob/main/MODEL_CARD.md), [systemonemodels.ai](https://systemonemodels.ai/mapika/decider).
- **JevK5 (allebee/alibiserikbay)** — DecideBench v0.3(초기): 전체 68.0%, pair accuracy 44.0%, 비용 $73.02/백만 task, 지연 310ms; task별 action review 56.0%, agent routing 86.0%, claim support 80.0%, content moderation 68.0%, email triage 66.0%, returns policy 66.0%, rollout gate 36.0%, support intent 90.0%, ticket triage 64.0%. DecideBench v1(개정): 88.8%, pair accuracy 78.5%, $31.74/백만, 568ms(L4). **Ollaya Bench typed-decisions**: jevk5:4b 0.629, ECE 0.089(출하 온도 기준) — [GitHub choyiny/decidebench](https://github.com/choyiny/decidebench), [ollaya.dev/library/jevk5](https://ollaya.dev/library/jevk5).
- **Rizzo Flow 4B** — typed-decisions(Q8_0)에서 파인튜닝판 0.648, 베이스 Spark-X2.5-4B 0.574, 비교 기준 TypeSafe Jev 1.13.0 0.727. KL divergence 2.899→0.452, Brier 0.480→0.205, ECE 0.349→0.112(파인튜닝 전후). 약점: raw ASCII 보드만 주면 공간 추론 실패, agent trace/observability 판단이 가장 약함(~50% vs 고객서비스·인보이스·보안사고 ~70%) — [GitHub Rizzo-AI-Academy](https://github.com/Rizzo-AI-Academy/rizzo-flow/blob/main/results/README.md).
- **OpenDecider-small-td (manjunathshiva)** — typed-decisions test split 0.792(vs Laya typed-decisions 체크포인트 0.766, +0.026, 95% CI +0.008~+0.043; TypeSafe Jev 0.754). Q8_0 GGUF: top-answer 일치율 1,972/2,000(98.6%), 정확도는 동일 0.794로 카드에 기재 — [HF blog](https://huggingface.co/blog/manjunathshiva/opendecider-beats-laya-and-jev), [HF GGUF card](https://huggingface.co/manjunathshiva/opendecider-small-td-GGUF).
- **lev (Interfaze)** — BANKING77(held-out) 0.980(업데이트 전 0.818에서 +0.162, "2토큰으로 쪼개지는 code 스킵"이 원인), clinc_oos 0.968. typed-decisions: hosted model accuracy 0.736, soft accuracy 0.582, 리더보드 비교값 0.727/0.580 — [HF model card](https://huggingface.co/interfaze-ai/lev), [Interfaze blog](https://interfaze.ai/blog/jev-now-open-source-lev).
- **Wald-4B v2.1** — v1.2 카드 기준(v2.1 자체 수치는 못 찾음, gap): JevBench public 87.880%(203/231, JevBench 하네스 자가 채점), JevAdvBench 143문항 human-reviewed clean accuracy 76.2% — [HF card seamon67/Wald-4B](https://huggingface.co/seamon67/Wald-4B).
- **Deem-4B (JevAlt, mertkayacs)** — held-out 영어 decisions 94.7%(test-en suite 0.947, Brier 0.091). "학습이 못 본 suite"인 typed-decisions(2,000문항)에서 0.810 — JevAlt가 Deem-4B의 held-out 영어 정확도를 0.902→0.947로 개선했다고 주장 — [GitHub mertkayacs/jevalt release](https://github.com/mertkayacs/jevalt/releases/tag/v0.1.0).
- **Jeb-4B (szybkie.ai)** — Qwen3.5-4B를 176B 파라미터 teacher로부터 distill, typed-decisions 80.0% — [HF card](https://huggingface.co/szybkie-ai/jeb-4b), [bench.ollaya.dev/models/jeb:4b](https://bench.ollaya.dev/models/jeb:4b). Jeb-9B 단독 공개 수치는 검색으로 못 찾음(gap).
- **StandardOne-3B/8B (Standard Thinking, Ministral 3 기반 + LoRA)** — StandardOne-8B v2.2: JevBench public easy 100%, standard 98.61%, hard 56.76%; 자체 600문항 held-out set 82.50%; 53-151 옵션 문항 82.67%; 장문 문서 40.00%. StandardOne-8B-SH v3: easy 100.00%(48문항), original 95.83%(72문항), hard 74.77%(111문항), 장문 87.33%. StandardOne-3B: easy 100.00%, original 86.11%(48/72문항 분모 기준), hard 48.65% — [GitHub issue #74](https://github.com/fstandhartinger/jevbench/issues/74), [systemonemodels.ai](https://systemonemodels.ai/standard-thinking/standard-one).
- **Tev1-4B/0.8B (Together AI)** — Ollama 평가에서 4B 73.3%, 0.8B 63.5%로 보도됨; 다만 답변 형식이 A-X(최대 24지선다)로 제한되어 77지선다 BANKING77, 151지선다 CLINC150을 표준 방식으로 평가할 수 없다는 구조적 한계가 보도됨 — [sotaaz.com](https://sotaaz.com/post/ollama-decision-models-en), [systemonemodels.ai/together-ai/tev1](https://systemonemodels.ai/together-ai/tev1).
- **Credence-E4B, Strands 계열(E2B/E4B/2B)** — 공개 모델카드·블로그를 찾지 못했다(gap, 검색 쿼리 추가 필요).

### Inferences
- typed-decisions를 공유 벤치마크로 쓰는 엔진(Decision3 5종, OpenDecider-td, lev, Rizzo Flow 4B, Deem-4B, Jeb-4B, JevK5)은 로컬 재현성이 매우 높다 — 아래 질문 2 참조.
- Decision Index(Artificial Analysis, Jev Decision Index), JevBench public(231문항), DecisionBench, GraduallyBench, DecideBench는 서로 다른 채점 하네스이며, typed-decisions나 BANKING77/CLINC150/MASSIVE 같은 로컬 세트와 중첩되지 않는 자체 혼합 벤치다. 이 벤치들의 점수는 로컬 수치와 직접 비교할 근거가 없다.
- StartLux는 발표 지연(vLLM BF16)과 로컬 실행(MLX 8bit, bidirectional attention)이 다른 런타임이라 README 자체도 "발표 수치는 vLLM BF16에서 나온 것"이라고 캐비닛에 명시한다 — 지연 비교 불가.

### Gaps
- Decision 2.0의 Eos/Sol/Nox/Lux 각각의 JevBench 단독 점수는 못 찾음(Kai와 Vega, Auto 라우팅 점수만 확인).
- Wald-4B v2.1(과제가 지정한 버전) 자체 발표 수치는 못 찾음, v1.2 수치만 확인.
- Jeb-9B, Credence-E4B, Strands(E2B/E4B/2B) 단독 모델카드·벤치 수치는 검색으로 확인 못함.
- Kev-4B 모델카드의 "0.817" (과제 설명 인용치)과 이번에 찾은 0.838 사이 불일치 — 버전/스냅샷 차이 가능성, 추가 확인 필요.

## 같은 벤치마크가 로컬에 있을 때, 주장치와 측정치 차이와 그 이유

### Takeaway
typed-decisions를 공유하는 엔진들은 로컬 측정치가 저자 zero-shot 주장치와 거의 일치한다(±0-2pt) — 같은 400-item/2,000-decision 세트, 같은 "zero-shot" 전제이기 때문이다. 반대로 Kev, StartLux, Jev-Style, lev, Von, Jeff 처럼 로컬 세트의 일부를 학습에 썼다고 카드가 밝힌 엔진은 로컬의 해당 셀이 `†`로 표시되어 있고(README 표 각주), 비교 자체가 "같은 벤치마크, 다른 조건(in-distribution)"이 된다.

### Cited Findings
- **Decision3 전원 (typed-decisions, zero-shot 대 zero-shot)** — 로컬 정확 카운트(`bench/runs/typed-decisions/report.md`, 2,000 decisions): d3-edge 852/2000=42.6%, d3-lite 1072/2000=53.6%, d3-nano 1262/2000=63.1%, d3-flash 1424/2000=71.2%, d3-mini 1457/2000=72.85% — 저자 공개 zero-shot 수치(edge 0.422, lite 0.526, nano 0.625, flash 0.712, mini 0.737)와 비교하면 d3-flash·d3-nano·d3-edge는 소수점 한 자리까지 거의 동일, d3-lite도 ±1pt, d3-mini만 ±1.5pt 차이. 두 결과 모두 "학습하지 않은 zero-shot 세트"라는 조건이 같아 거의 그대로 재현된 사례다 — 로컬 `bench/runs/typed-decisions/report.md`, 저자 [ollaya.dev/library/d3](https://ollaya.dev/library/d3).
- **OpenDecider-td** — 저자 카드 0.792(bf16)/0.794(Q8_0 GGUF), 로컬 README 표의 typed-decisions 셀은 78%†(2,000문항 기준, OpenDecider-td가 typed-decisions train split을 학습했다고 카드가 명시하므로 `†`) — 저자치(0.792-0.794)와 로컬치(0.78)의 차이는 약 1-1.5pt로, 과제 설명이 제시한 "0.794 vs 0.778" 수준과 일치한다. 두 측정 모두 같은 typed-decisions test split을 쓰지만 train split 포함 여부가 다른 것이 아니라(둘 다 test split 평가), 하네스·추론 정밀도(bf16 vs 로컬 실행 스택)의 미세한 차이로 보인다 — README training-data 각주, 저자 [HF blog](https://huggingface.co/blog/manjunathshiva/opendecider-beats-laya-and-jev).
- **lev** — 저자 카드: typed-decisions hosted-model accuracy 0.736(리더보드 비교치 0.727). 로컬 README typed-decisions 셀: 63%(2,000문항 중). 두 수치 사이 10pt 이상 차이 — 저자는 "hosted model"(아마 호스팅 서버에서의 양자화·프롬프트)을, 로컬은 자체 하네스로 측정한 것이라 하네스·프롬프트 차이가 크다. lev 카드는 banking77/clinc_oos를 학습했다고 밝히지만 typed-decisions는 학습 데이터로 명시되지 않았는데도 저자 수치가 로컬보다 10pt 이상 높다는 것은, 저자의 "hosted" 평가 조건(옵션 설명 포맷, few-shot 여부 등)이 로컬 하네스와 다를 가능성을 시사한다(미검증 추정) — 저자 [HF model card](https://huggingface.co/interfaze-ai/lev), 로컬 README.
- **Rizzo Flow 4B** — 저자 카드: typed-decisions(Q8_0) 0.648. 로컬 README typed-decisions 셀: 64%(Rizzo Flow 4B 행, `†`는 PAWS 학습에 대한 것이고 typed-decisions 자체엔 각주 없음). 이 둘은 거의 정확히 일치 — 같은 Q8_0 GGUF, 같은 typed-decisions test split로 보인다.
- **Deem-4B** — 저자 카드: "학습이 못 본" typed-decisions에서 0.810. 로컬 README typed-decisions 셀: 81%†(README 각주가 Deem-4B를 typed-decisions train split 학습 목록에 포함시킴 — 즉 로컬 각주와 저자의 "학습이 못 봤다"는 설명이 모순된다). 로컬 측정치(81%)는 저자 주장치(0.810)와 완전히 일치하지만, 로컬 README는 이 셀이 in-distribution(`†`)이라고 보는 반면 저자 블로그는 "학습이 못 본 suite"라고 서술 — 두 출처가 데이터 오염 여부에서 정면으로 충돌한다. 어느 쪽이 맞는지는 Deem-4B의 정확한 train split 목록을 봐야 하며 이번 조사로는 확정 불가(아래 Gaps).
- **JevK5** — 저자(Ollaya Bench) typed-decisions 0.629. 로컬 README typed-decisions 셀 65%(2026-11 enumeration, "failed" 표시 없음). 두 수치는 1-2pt 차이로 거의 재현.
- **Kev-4B** — 저자 카드 transfer-v4 0.838(656문항, 6개 미학습 공개 소스 + held-out policy로 한정된 "clean" 서브셋). 로컬 README transfer-v4 셀은 80%(764문항 분모, BANKING77 등 Kev가 학습한 소스 포함). 분모가 656 대 764로 다르고(로컬은 Kev가 학습한 BANKING77 소스까지 포함), 저자 쪽이 오염원을 제외한 더 좁은 "clean" 서브셋이라서 저자 수치가 더 높게 나오는 구조 — README의 transfer-v4 각주("Kev는 BANKING77 train split 학습, transfer-v4의 공개 6개 소스는 학습한 적 없음")가 이 차이를 설명한다. 다만 정확한 656/764 분모 일치 여부, "534/656 clean"이라는 과제 설명 속 구체 카운트는 로컬 `bench/runs/transfer-v4/report.md`를 열어 직접 대조하지 못했다(gap — 시간 제약으로 해당 report.md를 읽지 못함).
- **StartLux-4B** — 저자: Decision Index 0.3(public subset) 67.88, 이는 혼합 다중 벤치 집계 지표로 transfer-v4나 typed-decisions 단일 세트가 아니다. 로컬: transfer-v4 87%(665/764, "StartLux-4B의 best per set"), typed-decisions 79%. 공통 단일 세트 숫자가 저자 카드에 없어 직접적인 claim-vs-measured 비교가 불가능 — README도 "저자 공개 수치는 vLLM BF16, 로컬은 MLX 8bit 양방향 어텐션"이라고 못박아 런타임 차이를 지적한다.
- **Jev-Style 0.8B v3** — 저자: typed-decisions 2,000문항 79.2%(Laya 동일 split 학습 체크포인트 대비 +2.6pt). 로컬 README typed-decisions 셀: 76%†(README 각주가 Jev-Style 0.8B v3를 typed-decisions 학습 목록에 포함 — in-distribution). 저자치(79.2%)와 로컬치(76%)는 약 3pt 차이인데, 둘 다 같은 "학습에 typed-decisions 포함" 조건이므로 차이는 평가 하네스(온도, 디코딩, 옵션 제시 순서)에서 올 가능성이 높다.

### Inferences
- zero-shot(학습 데이터에 없는) 세트에서는 저자 주장치와 로컬 측정치가 거의 항상 1-2pt 이내로 재현된다(Decision3 5종, Rizzo Flow, JevK5). 이는 typed-decisions가 공용으로 배포되는 고정 test split이라 하네스 차이의 영향이 작기 때문으로 보인다.
- in-distribution(`†`) 세트에서는 저자-로컬 차이가 더 크고 방향이 들쭉날쭉하다(lev는 로컬이 10pt+ 낮음, Jev-Style 0.8B v3는 로컬이 3pt 낮음, Deem-4B는 거의 같지만 오염 여부 자체가 출처 간 모순) — 같은 train split을 썼다는 사실만으로는 저자-로컬 차이를 예측할 수 없고, 프롬프트/디코딩/버전 차이가 더 크게 작용하는 것으로 보인다.
- "저자 claim이 로컬보다 높다"는 패턴(OpenDecider-td, lev, Jev-Style 0.8B v3, Kev-4B)이 "로컬이 저자보다 높다"는 패턴(Decision3-mini, Deem-4B)보다 많다 — 저자가 자사에 유리한 하네스/서브셋을 고르는 경향일 수 있으나, 표본이 적어 일반화하기엔 근거가 약하다(추정, 미검증).

### Gaps
- transfer-v4의 정확한 로컬 카운트(534/656 같은 과제 설명 속 구체 수치)를 `bench/runs/transfer-v4/report.md`에서 직접 확인하지 못했다 — 시간/호출 예산 제약.
- Deem-4B가 실제로 typed-decisions train split을 학습했는지(README 각주) 저자 블로그가 "학습 안 함"이라고 하는지 상충하는 두 출처를 화해시킬 1차 자료(Deem-4B 모델카드 원문의 `datasets` 필드)를 직접 열람하지 못했다.
- Ollaya-td(0.766 저자 claim vs 0.753 로컬), Sura(저자 claim 재현) 등 과제가 "이미 알려진 로컬 사례"로 제시한 항목은 README에 이미 있는 1차 출처이므로 이 노트에서는 중복 조사하지 않았다 — README `training-data table`/각주가 원출처다.

## 학습 데이터 공개 여부와 BANKING77/CLINC150/MASSIVE/PAWS/dair-ai-emotion/typed-decisions/NSMC/KLUE-YNAT 과의 중첩

### Takeaway
로컬 README의 Results 절 각주(학습 데이터 표, 1286줄 중 194-222줄, 334-364줄)가 이미 각 엔진의 학습 데이터 출처(모델카드 `datasets` 필드 등)를 1차 소스로 인용해 정리해 두었다 — 이 섹션은 그 표를 외부 검색으로 재검증한 결과를 보탠다.

### Cited Findings
- **StartLux(4B/0.8B)** — 학습 데이터 출처 미공개("약 270만+170만 개 결정 예시", 출처 데이터셋 이름 없음) — arXiv 2610.17309 abstract, [HF card](https://huggingface.co/startlux-models/StartLux-Decision-v1.1-4B-Instant). README도 "Not published" 목록에 StartLux를 포함시켜 이 조사 결과와 일치한다.
- **pplx-decider(v1.2/v1.3)** — "여러 Index 벤치마크의 공식 train split + decontamination"이라고만 서술, 구체적 데이터셋명(BANKING77 등) 비공개 — [systemonemodels.org](https://systemonemodels.org/models/pplx-decider/). README도 "Not published" 목록에 포함 — 일치.
- **Decision3(d3) 전 라인업** — 모델카드가 "두 벤치마크(typed-decisions, Ollaya Bench) 모두 학습 안 함(zero-shot)"이라고 명시 — [ollaya.dev/library/d3](https://ollaya.dev/library/d3). README도 "Not published"로 분류하면서도 zero-shot이라는 서술과 일치하게 `†` 없이 표기.
- **lev** — BANKING77, clinc_oos 둘 다 held-out 평가에 쓰면서 "26개 공개 데이터셋 중 하나로 학습" — [HF model card](https://huggingface.co/interfaze-ai/lev). README 각주와 일치(`lev's card lists banking77 and clinc_oos among its 26 training datasets`).
- **Jev-Style 0.8B v3 / 2B v4** — 0.8B v3 카드: typed-decisions, DAIR Emotion(=dair-ai/emotion, transfer-v4의 emotion 소스), CLINC150, MASSIVE train split(14개 로케일, en/ko 포함)가 학습 데이터. 2B v4는 BANKING77, CLINC150, MASSIVE train split을 학습 — README 각주와 정확히 일치.
- **Kev(전 사이즈)** — BANKING77 train split만 학습, transfer-v4의 공개 6개 소스는 학습한 적 없음 — [systemonemodels.ai](https://systemonemodels.ai/jared-palmer/kev), README 각주와 일치.
- **OpenDecider-small-td** — typed-decisions train split, clinc/clinc_oos, go_emotions, PAWS 등을 학습 데이터로 명시, "typed-decisions test split은 학습에 쓴 적 없음"이라고 카드가 부인 — [HF card](https://huggingface.co/manjunathshiva/opendecider-small-td) `datasets` 필드(README 인용과 일치).
- **Deem-4B(JevAlt)** — 저자 블로그는 "typed-decisions는 학습이 못 본 suite"라고 서술하는 반면, README 각주는 Deem-4B를 typed-decisions train split 학습 목록에 넣는다 — 직접 충돌([GitHub mertkayacs/jevalt release](https://github.com/mertkayacs/jevalt/releases/tag/v0.1.0) vs 로컬 README). 두 출처 중 어느 것이 1차 소스(모델카드 `datasets` 필드)와 일치하는지 이번 조사로는 확정 못함(gap).
- **Rizzo Flow 4B** — 학습 데이터에 대한 명시적 공개 문구(typed-decisions 포함 여부)를 저자 results README에서 찾지 못함; README 로컬 각주는 jev-bench의 PAWS train split만 명시(typed-decisions는 `†` 없음) — 저자 쪽 1차 소스 직접 확인은 못함(gap).
- **Von(README에 이미 언급, 재검증)** — "Banking77과 dair-ai/emotion을 학습 데이터에 포함, split 미명시; no JevBench item" — 이 조사에서 Von 카드 자체를 재검색하지 않았으나 README의 1차 인용(wfzyx/von 모델카드)이 이미 명확하다.
- **CLINC150, MASSIVE, PAWS, NSMC, KLUE-YNAT 과의 중첩** — 검색된 엔진 중 NSMC·KLUE-YNAT(한국어 세트)와의 중첩을 명시한 카드는 발견하지 못했다 — 대부분 영어권 데이터셋(BANKING77/CLINC150/MASSIVE/PAWS/dair-ai-emotion)만 학습 데이터로 공개한다. 즉 한국어 세트(NSMC, KLUE-YNAT) 오염 가능성은 이번 조사 범위의 엔진 중 보고된 사례가 없다(단, Jev-Style 0.8B v3/2B v4의 MASSIVE train split이 ko 로케일을 포함한다는 점은 MASSIVE-ko에는 해당하지만 NSMC/KLUE-YNAT에는 해당하지 않는다).

### Inferences
- 학습 데이터를 공개하는 엔진(lev, Kev, Jev-Style, OpenDecider-td, bev-decider 등 README 표에 이미 나열)은 대개 BANKING77/CLINC150/PAWS/dair-ai-emotion/MASSIVE 중 하나 이상과 교집합이 있다고 스스로 인정한다 — 이는 이 생태계의 흔한 관행(공개 벤치마크 train split을 학습에 포함)을 보여준다.
- "학습 데이터 비공개"(StartLux, pplx-decider, Decider, JevK5, Winnow, Clef/Clef-flash, nimble-v3, Drex, Julia-1, OneJev-4B의 일부 소스, JEV-9B 등)인 엔진들은 오염 여부를 외부에서 검증할 수 없다 — README가 이를 "Not published" 로 명시한 것과 일치.

### Gaps
- Deem-4B의 typed-decisions 학습 여부가 저자 블로그와 로컬 README 각주 사이에서 모순되어, 1차 소스(HF 모델카드 `datasets` YAML)를 직접 열람하지 못해 확정 불가.
- Credence-E4B, Strands(E2B/E4B/2B), Jeb-9B, Wald-4B v2.1의 학습 데이터 공개 여부는 검색으로 확인하지 못함(로컬 README 각주 외 외부 1차 소스 미확인).

## 어떤 엔진의 순위가 주로 in-distribution(†) 셀에 의존하는가

### Takeaway
로컬 README의 "At a glance"/"Results" 절이 이미 이 질문에 직접 답하는 1차 분석을 제공한다 — 외부 저자 공개 자료로는 "순위가 †에 의존하는지" 자체를 독립적으로 검증할 수 없으므로(그건 로컬 벤치의 교차표 분석이다), 이 섹션은 README의 서술을 그대로 인용하고 외부 학습 데이터 공개 사실로 보강한다.

### Cited Findings
- README "At a glance": Jeeves-9B(8위)에 `†`표시, OneJev-4B†(14위)에 `†` — 상위 15위 안에 두 엔진이 in-distribution 셀을 일부 포함 — 로컬 README 1286줄 중 16-36줄.
- README "Best typed-decisions" quick pick: "OpenDecider-td(78%†), Largha-150M(87%†), Deem-4B(81%†)와 Jeb-4B(80%†)는 그 train split을 학습했다"고 명시 — 즉 typed-decisions 순위 상위권이 주로 in-distribution 엔진들로 구성된다는 것을 README가 직접 지적한다 — 69줄.
- README "Same in English and Korean(MASSIVE)" quick pick: "Jev-Style 2B v4†"가 최상위권에 `†`로 표시 — MASSIVE 순위도 일부 in-distribution — 72줄.
- README transfer-v4 quick pick: StartLux-4B가 1위이고 `†` 없음 — OneJev-4B†는 98.2%clinc-oos에서 `†` — transfer-v4 자체 최상위는 in-distribution 아님.
- Largha-150M은 README 본문에서 "card says one of its earlier scores came from a partly seen split"이라고 직접 인용되어, 저자 스스로 오염 이력을 인정한 사례 — 208-209줄.

### Inferences
- typed-decisions과 MASSIVE 순위는 상위권에 `†` 표시 엔진이 다수 섞여 있어, "가장 정확한 엔진"으로 보이는 랭킹 일부가 in-distribution 효과로 부풀려졌을 가능성이 높다 — README 저자도 이를 quick-picks에서 명시적으로 경고한다.
- transfer-v4, BANKING77-20, clinc-oos, NSMC, KLUE-YNAT 의 최상위권은 `†` 없는 엔진(Clef, Clef-flash, StartLux-4B, pplx-decider, OpenJev 등)이 차지해 비교적 덜 오염된 순위로 보인다(단, OneJev-4B†가 clinc-oos에서 2위권에 걸쳐 있는 예외 있음).

### Gaps
- "주로 †에 의존"을 정량적으로(예: † 셀 제거 시 순위가 몇 계단 떨어지는가) 계산한 자료는 README에도, 외부 자료에도 없다 — 이는 로컬 `bench/runs/*/report.md`의 원시 로그를 다시 집계해야 답할 수 있는 질문이며, 이번 조사에서는 추가 집계를 수행하지 않았다(시간/범위 제약, 1차 원문 재분석은 report-writer 또는 후속 조사가 필요).
