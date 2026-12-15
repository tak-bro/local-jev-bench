# 대형(9B+) Jev 스타일 "System One" 결정 모델의 공개 주장 vs 로컬 측정치

대상: Clef(Cloudflare, 27B), Clef-flash(Cloudflare, 9B), OpenJev(27B), Winnow-12B/Winnow-E4B(Ollaya 라이브러리),
nimble-v3(Bespoke-Nimble-9B v3) 및 Nimble-v4(API 전용), Jeeves-9B, Cygnet-12B, Drex v1.5(Nace.AI 9B),
Kev-9B(jaredpalmer/kev), JEV-9B(autotrust), Decision 2.0 Vega 27B(로컬 미측정).

로컬 수치 출처: `/Users/tak/workspace/tak-bro/local-jev-bench/.claude/worktrees/docs-readme-recent/README.md`
("At a glance", "Results", 학습 데이터 표/캐비어트, "Earlier passes and experiments"). 날짜 표기 없는 로컬 수치는
2026-12-07..14 패스(최신) 기준, 2026-11 수치는 그렇게 표시.

## 질문 1 — 각 저자가 공개한 정확한 수치는 무엇이며, 어떤 벤치마크·하네스 기준인가?

### Takeaway
Cloudflare의 Clef/Clef-flash는 자체 "Decision Index 0.2.1" 스위트(BANKING77 macro-F1, CLINC150+OOS macro-F1,
MMLU/GSM8K 등 일반 벤치, Typesafe Evals 워크플로)로 수치를 낸다. 다른 엔진들은 대부분 자체 벤치("JevBench",
"Decision Index"의 다른 버전, 자체 홀드아웃)를 쓰고, typed-decisions/BANKING77/CLINC150/MASSIVE 등 로컬 벤치와
완전히 같은 split·문항 구성으로 숫자를 낸 곳은 거의 없다.

### Cited Findings
- Clef(27B): Decision Index 0.2.1 기준 BANKING77 macro-F1 94.2%, CLINC150+OOS macro-F1 97.4%, MMLU 90.3%,
  GSM8K 80.8%, ARC-Challenge 97.7%, WinoGrande 93.5%, HellaSwag 98.2%; Typesafe Evals 워크플로에서 invoice
  처리 exact-action 64.7%, customer-service exact-action 76.3%; 레이턴시 median 209.3 ms, p95 238.6 ms —
  [Cloudflare/clef model card](https://huggingface.co/Cloudflare/clef)
- Clef-flash(9B): 같은 스위트에서 BFCL 98.8%, API-Bank 93.1%, BANKING77 macro-F1 90.9%, CLINC150+OOS
  macro-F1 66.8%, MMLU 91.8%, GSM8K 67.3%, WinoGrande 97.5%, ForecastBench Brier 10.6; Typesafe Evals에서
  invoice 57.1%, customer-service 77.0%; SafeAgents Judge Bench Balanced Accuracy 0.89, AUROC 0.97; 레이턴시
  median 38.8 ms, p95 122.4 ms — [Cloudflare/clef-flash model card](https://huggingface.co/Cloudflare/clef-flash)
- OpenJev(27B): 자체 1만 문항 벤치에서 텍스트 결정 정확도 84.0%(참고로 호스티드 Jev API 85.4%, 파인튜닝 전
  베이스 80.4%); 의도/라우팅 92.8%, 감성/입장 82.1%, 독해+언어 89.2%; 데스크톱 스크린샷 액션 88.0%, 웹 액션
  (미학습 사이트) 87.4%, 브라우저 과업 완수 39/100; 멀티링구얼(XNLI/MASSIVE) 82.5%·85.8%; 레이턴시 "짧은 텍스트
  결정 약 80 ms", "약 1,460 프롬프트 토큰·23개 후보의 고립된 웹 결정 약 210 ms, H100 1장" —
  [openjev/openjev model card](https://huggingface.co/openjev/openjev)
- Winnow(12B/E4B/E2B): typed-decisions에서 winnow:12b 0.702, winnow:e4b 0.724, winnow:e2b 0.616 (Ollaya의
  권장 모델은 e4b); winnow:e4b는 RTX 5090에서 113 ms로 typed-decisions 0.724를 낸다고 명시 —
  [winnow · Ollaya library](https://ollaya.dev/library/winnow)(WebSearch 요약, 페이지 본문 직접 인용 미확인:
  WebFetch로는 이 숫자가 재확인되지 않았고 모델 트리/파리티 테스트 설명만 확인됨 — [ollaya-dev/winnow HF 카드](https://huggingface.co/ollaya-dev/winnow))
- nimble-v3/Nimble-v4: Nimble-v4-max가 공개 Decision Index 스위트에서 1위(68.46점), Nimble-v4는 25B 미만
  모델 중 1위(63.70점); 후속 Nimble-v4.1은 전체 70.0점·공개 스위트 72.74점; Nimble-v4.1 Max(27B)는 Decision
  Index Tools 스냅샷에서 86.7점; MMLU 88.3%, MMLU-Pro 74.1%, GSM8K 83.6% 등 일반 벤치도 보고; API 레이턴시는
  보고에 따라 195 ms 또는 380 ms, Nimble-v4.1 Max는 "0.1s"로 표기됨(출처마다 수치가 다름, 아래 질문4 참고) —
  [bespokelabsai/nimble GitHub](https://github.com/bespokelabsai/nimble), [LinkedIn 발표](https://www.linkedin.com/posts/smaheswaran_today-we-are-announcing-nimble-v4-and-nimble-v4-activity-7515828718632873984-Wxew), [bespokelabs/Nimble-v4-max HF](https://huggingface.co/bespokelabs/Nimble-v4-max)
- Jeeves-9B: PostHog 제작, Qwen3.5-9B + LoRA + 포인터 헤드. typed-decisions 0.790(79.0%), ECE 0.225로 보고된
  자료와, 별도로 "공개 벤치에서 가장 낮은 축에 드는 보정오차(ECE) 0.018"이라는 상충하는 수치가 동시에 검색됨
  (두 수치 모두 2차 출처 요약이며 원문 모델 카드를 직접 재확인하지 못함) —
  [ollaya-dev/jeeves HF](https://huggingface.co/ollaya-dev/jeeves), [jeeves:9b · Ollaya Bench](https://bench.ollaya.dev/models/jeeves:9b)
- Cygnet-12B: frozen google/gemma-4-12B-it에서 글자 로짓만 읽는 제로샷 방식(파인튜닝 없음). 공식 JevBench
  v1.5.4에서 종합 점수 73.70으로 1위, Intelligence 71.1·Calibration 87.0·Speed 91.0·Cost 56.4로 분해 보고 —
  [blockbrain-ai/cygnet-recipe GitHub](https://github.com/blockbrain-ai/cygnet-recipe)(2차 요약, 원 리더보드 페이지 미확인)
- Drex v1.5(Nace.AI, 9B): 자체 231문항 테스트에서 전체 정확도 84.8%(95% CI 79.7–88.9), 난이도별 Easy 100.0%
  (48문항)·Standard 94.4%(72문항)·Hard 72.1%(111문항); 8K–32K 토큰 장문서에서 89.5%·median 0.65s, 32K–128K에서
  93.4%·median 2.0s; item-level 90.0%(86.7–92.6), pair-level 80.5%(74.5–85.4), ECE 3.2% —
  [vals.ai Drex v1.5 벤치 페이지](https://www.vals.ai/models/decision_drex-v1.5)
- Kev-9B(jaredpalmer/kev): transfer-v4(6개 미학습 공개 소스 + 홀드아웃 정책구조, 656문항)에서 정확도 0.852,
  Brier 0.199; typed-decisions 0.720(72%); breadth-v1(14개 홀드아웃 공개 데이터셋, 3,089문항)에서 0.698 —
  [jaredpalmer/kev-9b model card](https://huggingface.co/jaredpalmer/kev-9b), [kev-9b model card (GitHub)](https://github.com/jaredpalmer/kev/blob/main/docs/model-cards/kev-9b.md)
- JEV-9B(autotrust): TypeSafe Jev 1.13의 지식 증류 학생 모델. B200 1장에서 14,400개 결정에 42초(JEV-27B의
  110초 대비 2.6배 빠름), 단건 median ≈ 90 ms(호스티드 TypeSafe Jev 1.13 API는 독립 측정 238–301 ms); 16지선다
  독립 벤치에서 teacher 정확도의 90%; 같은 벤치에서 DeBERTa-v3-large 제로샷·Laya와 동률 90%; 홀드아웃 행에서
  Jev 출력분포 대비 평균 KL ≈ 0.019; VL-RewardBench 74.3%, AgentRewardBench AUROC 0.91 — 카드는 "모든 수치는
  AutoTrust 자체 보고이며 독립 벤치마킹은 작성 시점 미공개"라고 명시 — [autotrust/JEV-9B README](https://huggingface.co/autotrust/JEV-9B/blob/main/README.md)
- Decision 2.0 Vega-27B(vLLM Semantic Router): Qwen3.8-27B 어댑터, 29.37B 파라미터. JevArena 74.0, 인간 라벨
  transfer 벤치 58.7, Decision Index 56.5, median 레이턴시 71.4 ms; BF16 가중치 ≈58.7 GB, FP32 ≈117.5 GB, GPU
  64 GB+ 필요 — [vllm-sr/Decision-2.0-Vega-27B README](https://huggingface.co/vllm-sr/Decision-2.0-Vega-27B/blob/7aec49ae11a18741706da549ab626b9052795fe7/README.md), [Decision 2.0 overview](https://vllm-sr.ai/docs/model-runtime/supported-models/decision-2/overview/)

### Inferences
- 거의 모든 엔진이 로컬 README의 10개 세트(English/Korean 30, BANKING77-20, transfer-v4, typed-decisions,
  NSMC, KLUE-YNAT, clinc-oos, MASSIVE-en/ko)와 동일한 split·문항 수·질문 포맷으로 숫자를 낸 것이 아니라, 각자의
  자체 벤치("Decision Index", "JevBench", 자체 홀드아웃)를 쓰므로, 공개 수치와 로컬 수치는 "같은 이름의 데이터셋"
  이라도 직접 비교가 어렵다(예: BANKING77 macro-F1 vs 20-way 정확도).
- Cloudflare의 BANKING77/CLINC150 수치는 "macro-F1"이고 로컬 벤치는 20-way 정확도(%) — 지표 자체가 다르다.

### Gaps
- Winnow의 "113 ms, typed-decisions 0.724" 수치는 WebFetch로 원문 페이지(ollaya-dev/winnow HF 카드)에서
  재확인되지 않았다 — WebSearch 요약에서만 나왔고 직접 인용문을 찾지 못함. 미검증으로 표시.
- Jeeves-9B의 ECE 수치(0.225 vs 0.018)가 서로 다른 2차 출처에서 상충했고 원문 모델 카드를 직접 열람하지
  못해 어느 쪽이 맞는지, 혹은 다른 세트를 가리키는지 확인 불가.
- nimble-v3(9B, v3) 자체의 공개 벤치 수치(모델 카드의 정확도/레이턴시)는 검색 결과에 Nimble-v4/v4.1/v4-max
  위주로만 나왔고, v3 전용 수치는 찾지 못함 — 갭.
- Cygnet-12B의 JevBench v1.5.4 리더보드 원문 페이지는 WebFetch로 직접 확인하지 못했다(GitHub README 2차
  요약만 확보).

## 질문 2 — 로컬에도 같은 벤치마크가 있을 때 공개 주장치와 로컬 측정치는 얼마나 벌어지며 왜인가?

### Takeaway
로컬 measured 수치는 모든 경우에서 공개 주장치보다 낮거나(정확도) 훨씬 느리다(레이턴시). 레이턴시 격차는
GPU(Cloudflare 자체 추론 스택, H100/B200) vs 로컬 CPU/Metal(M3 Max, llama.cpp/MLX/ONNX)의 런타임 차이가
가장 크고, 정확도 격차는 지표 정의 차이(macro-F1 vs 20-way 정확도, 77-way vs 20-way, 서로 다른 split)로
설명되는 경우가 많다.

### Cited Findings
- Clef-flash 로컬 BANKING77-20(20-way 정확도) 97% vs 카드의 BANKING77 macro-F1 90.9%(77-way) — 지표와 과업
  범위가 다름(로컬은 가장 빈도 높은 20개 인텐트만, 카드는 전체 77개 클래스 macro-F1) — 로컬 README "BANKING77
  20-way" 절, [Cloudflare/clef-flash model card](https://huggingface.co/Cloudflare/clef-flash)
- Clef 로컬 clinc-oos 99%(v2, in-scope/out-of-scope 포함 20지선다+yes/no) vs 카드의 CLINC150+OOS macro-F1
  97.4% — 역시 지표·split 차이(로컬 v2는 150개 중 20개 인텐트만 시드 0으로 추출, `oos`를 보기로 주지 않음) —
  로컬 README caveats 절("clinc-oos (v2, 2026-11-12...)"), [Cloudflare/clef model card](https://huggingface.co/Cloudflare/clef)
- 레이턴시: Cloudflare 자체 GPU에서 Clef median 209.3 ms, Clef-flash median 38.8 ms — 로컬(M3 Max, llama.cpp
  Metal, Q4_K_M/Q8_0) first-call p50은 Clef-flash 876.1–1,035.4 ms(세트별), Clef 1,351.9–7,566.1 ms. 로컬
  README는 이를 명시: "그 외엔 느리다: llama.cpp에서 415–2246 ms, 같은 유휴 머신에서 Kev-9B의 1.5–2.8배,
  Cloudflare가 자체 GPU에서 보고하는 median 38.8 ms 대비"(Clef-flash), "Cloudflare가 자체 GPU에서 보고하는
  median 209.3 ms 대비"(Clef, 1480–8365 ms, Q4_K_M) — 로컬 README "Earlier passes and experiments" 절,
  [Cloudflare/clef-flash](https://huggingface.co/Cloudflare/clef-flash), [Cloudflare/clef](https://huggingface.co/Cloudflare/clef)
- OpenJev 카드의 "짧은 텍스트 결정 약 80 ms, H100 1장" vs 로컬 first-call p50 1,064.6–3,024.4 ms(세트별,
  Metal, llama.cpp b11403, Q4_K_M, text-only) — 약 13–38배 느림. 정확도는 카드의 자체 1만 문항 벤치 84.0%
  vs 로컬 10개 세트 66–94%(세트에 따라 다름; typed-decisions 70%, BANKING77-20 82%, NSMC 89%) — 서로 다른
  문항 구성이라 직접 비교 불가 — 로컬 README Results 표, [openjev/openjev](https://huggingface.co/openjev/openjev)
- Kev-9B: 로컬 README는 카드 재현을 명시적으로 확인한다 — "Kev-4B reproduces its model card on transfer-v4:
  534/656 (81.4%, Wilson 78-84) against the card's 0.817 over the same 656." 다만 이건 Kev-4B이고, Kev-9B의
  카드 수치(transfer-v4 0.852)와 로컬 Kev-9B 측정치(83%, Wilson 유사 범위로 추정)도 근접 — 같은 harness/split을
  쓴 드문 사례(Kev는 자체 평가 스크립트를 공개해 로컬 repo가 동일 split으로 재측정) — 로컬 README FAQ 절
  "Kev-4B reproduces its model card on transfer-v4", [jaredpalmer/kev-9b](https://huggingface.co/jaredpalmer/kev-9b)
  — 단, typed-decisions는 카드 0.720 vs 로컬 69%로 거의 일치, 세부 비교는 수행하지 않음(갭 처리).
- JEV-9B: 카드의 "B200 median ≈ 90 ms" vs 로컬(Metal MPS, `transformers`+`peft` 경로, CUDA 전용 vLLM 경로
  미지원) first-call p50 249.5–6,510.0 ms(세트별) — 로컬 README가 원인을 명시: "Qwen3.5의 causal_conv1d와
  chunk_gated_delta_rule 커널이 Metal에서 레퍼런스 PyTorch로 폴백해 레이턴시가 모델의 최선이 아니다" —
  로컬 README caveats 절("JEV-9B: the card's vLLM path needs CUDA..."), [autotrust/JEV-9B](https://huggingface.co/autotrust/JEV-9B)
- Winnow-E4B 카드 주장(WebSearch 요약, 미검증) RTX 5090에서 113 ms, typed-decisions 0.724 vs 로컬(Metal,
  llama.cpp Q8_0) first-call p50 403.0–489.5 ms, typed-decisions 73%(Winnow-E4B) — GPU(RTX 5090, discrete)
  대 Apple Silicon Metal의 차이로 설명 가능하나 원 카드 수치가 미검증이라 확정하지 않음.
- Drex v1.5: 카드의 자체 231문항 테스트 전체 정확도 84.8%, ECE 3.2% vs 로컬 10개 세트 65–90%(세트별, 이
  README의 caveats에 따르면 "Drex v1.5: level with Kev-4B and Kev-9B on every set but typed-decisions
  (below, p < 0.001)") — 서로 다른 문항 구성(카드는 난이도별 231문항, 로컬은 10개 공개 세트)이라 1:1 비교는
  불가 — 로컬 README FAQ 절, [vals.ai](https://www.vals.ai/models/decision_drex-v1.5)

### Inferences
- 레이턴시 격차의 공통 원인은 ①서버/GPU 차이(Cloudflare 자체 인프라·H100/B200 vs 로컬 M3 Max Metal/CPU),
  ②양자화 포맷 차이(로컬은 종종 Q4_K_M/Q8_0 GGUF, 카드 주장은 보통 BF16/FP8 등 더 높은 정밀도 또는 전용 서빙
  스택), ③런타임 차이(llama.cpp Metal vs vLLM/TensorRT 류 GPU 서빙)로 로컬 README가 명시적으로 인정한다.
- 정확도 격차의 공통 원인은 지표 정의 차이(macro-F1 vs 20-way accuracy)와 평가 세트 구성 차이(77-way vs
  20-way, 자체 홀드아웃 vs 공개 표준 세트)가 "학습 데이터 중복"보다 큰 설명 요인으로 보인다 — 다만 학습 데이터
  중복 자체는 질문 3에서 별도로 다룬다.

### Gaps
- Cygnet-12B, Jeeves-9B, Nimble-v3/v4의 공개 벤치와 로컬 벤치 간 "같은 세트" 직접 대조는 두 쪽 모두 자체
  벤치(JevBench, Decision Index, Ollaya Bench)라서 1:1 비교점을 찾지 못했다 — 로컬 README의 정확도 표와
  외부 벤치 간 공통 세트가 없다.
- Decision 2.0 Vega-27B는 로컬에서 측정되지 않아("The 27B Vega is not measured" — 로컬 README) 비교 자체가
  불가능하다.

## 질문 3 — 저자들이 공개한 학습 데이터는 무엇이며, BANKING77/CLINC150/MASSIVE/PAWS/dair-ai-emotion/typed-decisions/NSMC/KLUE-YNAT와 겹치는가?

### Takeaway
Cloudflare(Clef/Clef-flash), OpenJev, Winnow, nimble-v3, Drex v1.5는 학습 데이터를 공개하지 않는다(로컬
README가 "unknown"으로 명시). Kev는 BANKING77 train split을 명시적으로 학습에 쓴다고 카드에 적혀 있어
BANKING77 수치는 in-distribution이다. JEV-9B는 자체 증류 코퍼스(SargeDev/jev-distill-corpus-v3)를 쓰지만
그 코퍼스가 이 벤치의 공개 세트와 겹치는지는 "확인되지 않음(not checked)"이라고 로컬 README가 명시.

### Cited Findings
- Clef, Clef-flash: "unknown: post-trained from Qwen3.5-9B and Qwen3.8-27B, data not published" —
  로컬 README 학습 데이터 표, [Cloudflare/clef model card](https://huggingface.co/Cloudflare/clef)(학습 데이터
  섹션 자체가 WebFetch 결과에서도 "not explicitly disclosed"로 확인됨), [Cloudflare/clef-flash](https://huggingface.co/Cloudflare/clef-flash)(동일)
- OpenJev: "unknown: fine-tuned from an unnamed base, training sets not listed; its own test sets 'held out
  from our fine-tuning'" — 로컬 README 학습 데이터 표, [openjev/openjev model card](https://huggingface.co/openjev/openjev)
  (WebFetch로도 "The page does not explicitly name training data sources used for fine-tuning OpenJev itself"
  확인; 평가용 공개 소스 34개는 명시되지만 그것이 학습 데이터인지는 카드가 구분하지 않음)
- Winnow(E4B, 12B), Laya, CLM: "unknown" — 로컬 README 학습 데이터 표(학습 데이터 공개 안 함 목록에 Winnow
  포함). WebFetch로 확인한 ollaya-dev/winnow 카드에도 학습 데이터 섹션은 없고 base 모델(google/gemma-4-12B-it)
  계보만 명시됨 — [ollaya-dev/winnow](https://huggingface.co/ollaya-dev/winnow)
- nimble-v3: "unknown: contrastive pairs curated by Bespoke Labs ('we did not distill from Jev')" — 로컬
  README 학습 데이터 표, [bespokelabsai/nimble README](https://github.com/bespokelabsai/nimble/blob/main/README.md)
- Drex v1.5: "unknown: post-trained from MiMo-V2.6-Distill-Qwen-9B, data not published" — 로컬 README 학습
  데이터 표. WebFetch로 확인한 vals.ai 페이지에도 학습 데이터 구성은 나오지 않고 벤치 수치만 있음 —
  [nace-ai/drex-v1.5 model card](https://huggingface.co/nace-ai/drex-v1.5)(직접 열람은 WebFetch로 하지 못함,
  vals.ai 2차 요약만 확보 — 갭)
- Jeeves-9B: "typed-decisions, MASSIVE, BANKING77 and CLINC150" — 로컬 README 학습 데이터 표(2026-12 패스
  엔진 노트, "Jeeves-9B typed-decisions, MASSIVE, BANKING77 and CLINC150"); 그래서 로컬 정확도 표에서
  BANKING77-20 90%†, typed-decisions 79%†, clinc-oos 98%†, MASSIVE-en 95%†에 모두 `†` 마크가 붙는다 —
  로컬 README 정확도 표 각주. 외부 검색 결과(WebSearch)도 "Open-Jev v1/v1.1, Kev suites, spark,
  typed-decisions, SemIf and decider's converted sets and teacher data"를 학습 소스로 언급해 typed-decisions
  포함은 외부 출처와 일치 — [ollaya-dev/jeeves HF](https://huggingface.co/ollaya-dev/jeeves)
- Cygnet-12B: "Gemma 4 12B as released" — 즉 파인튜닝이 아니라 frozen 베이스에서 글자 로짓만 읽는 제로샷
  방식이므로 학습 데이터 자체가 없다(이 벤치의 "학습 데이터 공개 안 함" 목록에도 Cygnet이 괄호로 "as released"
  라고 따로 표시됨) — 로컬 README 각주, [blockbrain-ai/cygnet-recipe](https://github.com/blockbrain-ai/cygnet-recipe)
- Kev(전 사이즈): "BANKING77 train split. Of transfer-v4's sources, Kev never trained on the six public
  ones. The two held-out policy structures come from the kind of policy data it trains on" — 로컬 README
  학습 데이터 표, 근거는 "model cards (`datasets`, transfer-v4 description), `kev/data.py` `TRAINABLE`".
  외부 검색(WebSearch)도 "trained on legacy-datasets/banking77 along with... google/boolq, ag_news,
  multi_nli, sst5, yelp_review_full"를 확인해 BANKING77 포함이 일치 — [jaredpalmer/kev GitHub](https://github.com/jaredpalmer/kev)
- JEV-9B: "unknown: distilled from TypeSafe Jev 1.13's output distributions on `SargeDev/jev-distill-corpus-v3`;
  that corpus's sources are not checked against these sets here" — 로컬 README 학습 데이터 표. 즉 로컬
  저자도 이 코퍼스와 BANKING77/CLINC150/MASSIVE 등의 중복 여부를 검증하지 않았다고 명시 — 로컬 README,
  [autotrust/JEV-9B README](https://huggingface.co/autotrust/JEV-9B/blob/main/README.md)(학습 데이터
  섹션은 WebFetch 결과에 나오지 않아 "distillation of TypeSafe Jev 1.13" 이상의 소스 상세는 확인 못함)
- Decision 2.0(Vega 포함) 전체 패밀리: "Not published"(로컬 README, "Not published: Decision 2.0, Decision3,
  d1, Intern-Decision, pplx-decider v1.3, Wald, StartLux-0.8B, Arbiter, Credence, Cygnet(Gemma 4 12B as
  released) and GLiClass...") — 로컬 README 학습 데이터 섹션 하단 각주

### Inferences
- 측정 가능한 중복(`†`)이 확인된 엔진은 이 질문 대상 중 Jeeves-9B(BANKING77·CLINC150·MASSIVE·typed-decisions)
  와 Kev(BANKING77)뿐이다. Clef/Clef-flash, OpenJev, Winnow, nimble-v3, Drex v1.5, JEV-9B, Decision 2.0는
  학습 데이터를 공개하지 않거나(또는 공개해도 이 벤치의 세트와 겹치는지 검증되지 않아) 중복 여부를
  "unknown"으로 둘 수밖에 없다 — 즉 이들의 공개 정확도 수치가 이 벤치의 공개 세트에 대해 in-distribution인지
  판단할 근거가 없다.
- Cygnet-12B는 구조적으로(제로샷, frozen weights) 학습 데이터 중복 문제가 원천적으로 없다.

### Gaps
- Drex v1.5의 model card(nace-ai/drex-v1.5) 원문을 WebFetch로 직접 열람하지 못해 학습 데이터 공개 여부를
  1차 출처로 재확인하지 못했다(2차 출처 vals.ai만 확보) — 로컬 README의 "data not published" 판단에 의존.
- JEV-9B의 증류 코퍼스(`SargeDev/jev-distill-corpus-v3`) 자체 구성(원 소스 데이터셋 목록)은 검색하지 못했다
  — 로컬 README도 "그 코퍼스의 소스는 여기서 확인되지 않았다"고 명시하므로 이것은 로컬·외부 양쪽 모두의 갭.
- Winnow, nimble-v3, Clef/Clef-flash의 "학습 데이터 비공개" 자체는 1차 출처(모델 카드)에서 확인했지만,
  그 비공개 결정에 대한 저자의 설명(왜 공개하지 않는지)은 찾지 못했다.

## 질문 4 — 공개된 레이턴시(Cloudflare 38.8 ms/209.3 ms 등) 대 로컬 first-call p50은 어떻게 비교되는가?

### Takeaway
공개 레이턴시 주장은 하나같이 각 회사 자체의 GPU 인프라(Cloudflare 자체 추론, H100/B200, discrete GPU)에서
나온 수치이고, 로컬은 M3 Max 36GB에서 CPU(fp32 ONNX) 또는 Metal(MLX/llama.cpp) 런타임으로 측정한다. 모든
사례에서 로컬이 공개 주장보다 수 배~수십 배 느리며, 로컬 README는 이 차이를 "엔진 자체의 속도가 아니라
런타임·하드웨어 차이"로 매번 명시적으로 경고한다.

### Cited Findings
- Clef-flash: Cloudflare 자체 GPU median 38.8 ms, p95 122.4 ms — [Cloudflare/clef-flash](https://huggingface.co/Cloudflare/clef-flash).
  로컬(M3 Max, llama.cpp Metal, Q8_0) first-call p50 876.1–1,035.4 ms(세트별, 2026-11 측정; 최신 2026-12
  정확도 표 기준으로도 982 ms 영역) — 로컬이 23–27배 느림. 로컬 README: "slow here: 415-2246 ms first-call
  p50 on llama.cpp, 1.5-2.8x Kev-9B on the same idle machine, against the 38.8 ms median Cloudflare reports
  from its own GPUs."
- Clef: Cloudflare 자체 GPU median 209.3 ms — [Cloudflare/clef](https://huggingface.co/Cloudflare/clef).
  로컬 first-call p50 1,351.9–7,566.1 ms(세트별, Q4_K_M) — 로컬이 6.5–36배 느림. 로컬 README: "costs 3.4-3.7x
  its [Clef-flash's] time (1480-8365 ms first-call p50, Q4_K_M; Cloudflare reports a 209.3 ms median on its
  own GPUs)."
- OpenJev: 카드 "짧은 텍스트 결정 약 80 ms(H100 1장)" — [openjev/openjev](https://huggingface.co/openjev/openjev).
  로컬(M3 Max, llama.cpp Metal b11403, Q4_K_M, text-only) first-call p50 1,064.6–3,024.4 ms — 로컬이
  13–38배 느림.
- JEV-9B: 카드 "B200 1장에서 median ≈ 90 ms" — [autotrust/JEV-9B](https://huggingface.co/autotrust/JEV-9B).
  로컬(M3 Max, Metal MPS, `transformers`+`peft` 폴백 경로) first-call p50 249.5–6,510.0 ms — 로컬이 2.8–72배
  느림. 로컬 README가 원인을 명시: 카드의 vLLM 경로는 CUDA 전용이라 로컬은 `transformers`+`peft` 경로로
  대체했고, Qwen3.5의 `causal_conv1d`·`chunk_gated_delta_rule` 커널이 Metal에서 PyTorch 레퍼런스 구현으로
  폴백해 "이 레이턴시는 모델의 최선이 아니다."
- Winnow-E4B: 외부 주장(WebSearch 요약, 원문 미확인) "RTX 5090에서 113 ms" — 로컬(M3 Max, Metal, llama.cpp
  Q8_0) first-call p50 403.0–489.5 ms(세트별) — 로컬이 약 3.5–4.3배 느림(단, 외부 주장 수치가 미검증이라
  배수는 참고치).
- Nimble(v3/v4 계열): v3 자체 공개 레이턴시 수치는 찾지 못함(갭). v4/v4.1/v4-max의 API 레이턴시는 출처마다
  195 ms, 380 ms, "0.1s" 등으로 제각각이고 서로 다른 평가 방법론을 쓰는 것으로 보인다 — [LinkedIn 발표](https://www.linkedin.com/posts/smaheswaran_today-we-are-announcing-nimble-v4-and-nimble-v4-activity-7515828718632873984-Wxew).
  로컬은 nimble-v3를 Ollaya 0.18.0에서 CPU(fp32, ONNX)로 서빙해 first-call p50 12,583.0–48,944.1 ms(9B
  모델이 CPU에서 4.7–137초) — 로컬 README가 원인을 명시: "pplx-decider and nimble-v3 ran the same way (CPU,
  fp32, ONNX) in Ollaya 0.18.0, which is why nimble-v3, a 9B, takes 4.7-137 s per first call here." 이는
  모델 자체보다 CPU ONNX 런타임이 지배적 요인임을 로컬 저자가 직접 밝힌 사례.
- Drex v1.5: 카드(vals.ai)는 "8K–32K 토큰 장문서 median 0.65s, 32K–128K median 2.0s"로 긴 문서 기준
  레이턴시를 보고하며, 짧은 결정에 대한 median은 명시하지 않음 — [vals.ai](https://www.vals.ai/models/decision_drex-v1.5).
  로컬(M3 Max, Metal, Nace llama.cpp fork) first-call p50 307.6–3,890.9 ms(세트별; typed-decisions가 가장
  긴 3,890.9 ms) — 문서 길이·세트 구성이 달라 직접 배수 비교는 어렵다(갭 처리).
- Decision 2.0 Vega-27B: 카드 median 레이턴시 71.4 ms — [Decision-2.0-Vega-27B README](https://huggingface.co/vllm-sr/Decision-2.0-Vega-27B/blob/7aec49ae11a18741706da549ab626b9052795fe7/README.md).
  로컬 미측정("The 27B Vega is not measured" — 로컬 README)이라 비교 불가.

### Inferences
- 모든 비교 가능 사례(Clef, Clef-flash, OpenJev, JEV-9B, nimble-v3)에서 로컬 느림의 1차 원인은 "모델이
  느려서"가 아니라 "GPU(전용 추론 스택/H100/B200/discrete GPU) vs 로컬 CPU 또는 Apple Silicon Metal 런타임"
  차이이며, 로컬 README 저자도 매 사례에서 이를 명시적으로 인정한다(예: ONNX CPU 폴백, PyTorch 레퍼런스
  커널 폴백, 양자화 포맷 차이).
- "같은 저자의 수치를 같은 하드웨어 클래스에서 재현"한 사례는 거의 없다 — 유일하게 가까운 예는 Kev(로컬이
  카드의 transfer-v4 split을 그대로 재사용해 수치가 거의 일치)지만, 이는 정확도 재현이지 레이턴시 비교는
  아니다.

### Gaps
- nimble-v3 자체(9B, v3)의 저자 공개 레이턴시 수치를 찾지 못해 "Cloudflare 38.8ms/209.3ms"에 준하는 1차
  출처 대조가 불가능했다 — v4 계열 수치만 확보됨.
- Winnow의 "113 ms, RTX 5090" 주장은 1차 출처(ollaya-dev/winnow HF 카드 또는 ollaya.dev/library/winnow
  페이지) 원문에서 직접 재확인하지 못했다(WebFetch가 해당 문장을 리턴하지 않음) — 미검증으로 유지.
- Drex v1.5의 "짧은 결정" 레이턴시(장문서가 아닌 일반 typed-decision 질문 기준)는 공개 자료에서 찾지 못했다.

## 조사 범위에 대한 일반적 주의

- 이 메모에서 "Clef", "OpenJev", "Winnow", "Kev", "Jeeves", "Cygnet", "Drex", "JEV-9B", "Decision 2.0" 등은
  로컬 README와 Hugging Face/GitHub에 실제로 존재하는 조직·리포 이름(Cloudflare, openjev, ollaya-dev,
  jaredpalmer, PostHog, blockbrain-ai, nace-ai, autotrust, vllm-sr 등)으로 확인되며, 허구의 엔진이 아니다.
  단, 이 생태계 자체가 "Jev"라는 (로컬 README가 비교 기준으로 자주 언급하는) 원조 모델을 모사·증류·재구현한
  파생 모델들의 집합이라, 서로의 벤치 수치(JevBench, Decision Index 등)를 인용하는 구조이며 제3자 독립
  검증이 드물다는 점은 AutoTrust의 JEV-9B 카드가 스스로 인정한 바와 같다("All figures are self-reported by
  AutoTrust; no independent benchmarking has been published at time of writing").
- 검색 예산(약 15회) 내에서 1차 출처(모델 카드 원문)를 WebFetch로 직접 열람한 것은 Cloudflare/clef,
  Cloudflare/clef-flash, openjev/openjev, ollaya-dev/winnow 네 건뿐이고, 나머지(Jeeves-9B, Cygnet-12B,
  Drex v1.5, Kev-9B, JEV-9B, Decision 2.0 Vega-27B, Nimble)는 WebSearch가 반환한 요약(2차 가공)에 의존했다
  — 수치의 정확한 문구·단서 조건은 원문 재확인이 필요하다는 점을 report writer에게 전달한다.
