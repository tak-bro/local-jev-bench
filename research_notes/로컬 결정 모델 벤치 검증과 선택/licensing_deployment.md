# 로컬 Jev-style "System One" 결정 모델 — 라이선스·배포 특성

## 라이선스: Apache-2.0/MIT처럼 상업적 사용·파인튜닝·재배포가 전부 자유로운 엔진은 무엇이고, CC BY-NC 4.0·커스텀(RAIL-M류)처럼 제약이 있는 엔진은 무엇인가

### Takeaway
README(로컬 1차 출처)와 각 모델 카드를 합치면, 벤치 엔진은 세 그룹으로 또렷이 갈린다 — (1) Apache-2.0(베이스 Qwen3.5/3.8 상속 포함): Clef, Clef-flash, pplx-decider v1.3, Decision3 전 사이즈(d3:nano/mini/flash 등), Decision2-Lux/Nox(vLLM Semantic Router), OneJev-4B, Winnow(전 사이즈, 베이스 Gemma 4도 Apache-2.0), Decider-4B(Mapika), Kev(전 사이즈), Jev-Style, Wald-4B, Intern-Decision, JEV-9B, gutsy, Deem-4B, OpenThai-SystemOne, Largha-150M — (2) CC BY-NC 4.0: StartLux-4B/0.8B, OpenJev, nimble-v3(Bespoke-Nimble-9B), bev-decider-0.4B — (3) 커스텀 레스트릭티브: Drex v1.5(Nace.AI Open RAIL-M 계열, 매출/펀딩 상한 조항), LiquidAI d1 계열(`lfm1.0` 커스텀 라이선스). Jeeves-9B와 Cygnet-12B는 Ollaya 라이브러리 패키지로, 업스트림 라이선스를 그대로 물려받는다(Jeeves는 Apache-2.0로 보이나 1차 모델 카드에서 라이선스 필드를 직접 확인하지 못했다; Cygnet은 Gemma 4 12B 그대로라 Gemma 라이선스를 상속한다 — Gemma 자체는 Apache-2.0라는 검색 결과와 구글의 전통적 Gemma 커스텀 약관 사이에 출처 충돌이 있어 아래 Gaps에 남긴다).

### Cited Findings
- Clef-flash: "Apache-2.0 license, following the base model Qwen/Qwen3.5-9B" — [Cloudflare/clef-flash](https://huggingface.co/Cloudflare/clef-flash)
- Clef: "Released under the Apache-2.0 license, following the base model Qwen/Qwen3.8-27B" — [Cloudflare/clef](https://huggingface.co/Cloudflare/clef)
- OneJev-4B(OneJev1.6-4B): 라이선스 필드 `apache-2.0`, Qwen3.5-4B 풀 파인튜닝 — [OmniJev/OneJev1.6-4B](https://huggingface.co/OmniJev/OneJev1.6-4B)
- pplx-decider-flash-v1.3: "released under an Apache 2.0 license", 오픈 웨이트 — [MarkTechPost, 2026-11-13](https://www.marktechpost.com/2026/11/13/perplexity-decider-v1-3-open-weight-decision-models-locate/); README도 동일 리포 `perplexity-ai/pplx-decider-flash-v1.3`을 Apache-2.0로 기록 — [README.md:656](README.md)
- Decision3(d3) 전 사이즈(nano/mini/flash): vLLM Semantic Router 기여자가 "released under Apache-2.0" — [ollaya.dev/library/d3](https://ollaya.dev/library/d3) 계열 검색 결과
- Decision2-Lux-9B / Decision2-Nox-4B: 모델 카드 License 필드 "Apache-2.0", Qwen3.5-9B/4B 파인튜닝 — [vllm-sr/Decision-2.0-Lux-9B](https://huggingface.co/vllm-sr/Decision-2.0-Lux-9B), [vllm-sr/Decision-2.0-Nox-4B](https://huggingface.co/vllm-sr/Decision-2.0-Nox-4B)
- Winnow(E4B/12B): EldanRing이 Gemma 4를 파인튜닝해 "Apache-2.0로 공개", Gemma 4 자체도 "Apache 2.0, 상업적 사용 허용"이라는 검색 결과 — 검색 결과 요약(1차 모델 카드 미확인, Gaps 참조)
- Decider-4B(Mapika): "released under Apache-2.0", 베이스 Qwen3.5-Base(Apache-2.0) — [Mapika/decider-4b](https://huggingface.co/Mapika/decider-4b), [Mapika/decider GitHub](https://github.com/Mapika/decider)
- Kev(0.8B/4B/9B, jaredpalmer): "licensed under Apache-2.0", 베이스 Qwen3.5/Qwen3.8(Apache-2.0) — [jaredpalmer/kev GitHub](https://github.com/jaredpalmer/kev)
- Largha-150M: 업스트림(Phocinae/Phocinae-Largha-150M-v1)과 동일하게 Apache-2.0 — 검색 결과(1차 모델 카드 License 필드 직접 확인은 못함, Gaps 참조); README는 mmBERT-small 144M이라고 기록 — [README.md:659](README.md)
- StartLux-4B/0.8B: README가 직접 "CC BY-NC 4.0"으로 명시 — [README.md:636](README.md), [README.md:651](README.md)
- OpenJev(27B): README가 직접 "CC BY-NC 4.0"으로 명시 — [README.md:633](README.md)
- nimble-v3(Bespoke-Nimble-9B v3): README가 "CC BY-NC 4.0"으로 명시 — [README.md:622](README.md); v4도 동일 계열로 "released under CC BY-NC 4.0, may not be used for commercial purposes" — 검색 결과(bespokelabs/Bespoke-Nimble-9B-v4 모델 카드 기반)
- bev-decider-0.4B: README가 "CC BY-NC 4.0"으로 명시 — [README.md:642](README.md)
- Drex v1.5: "Nace.AI Open RAIL-M 라이선스, code/ 안의 Kev 코드만 Apache-2.0", "비연구/비개인 용도이며 직전연도 매출 또는 총 펀딩이 $1M을 넘으면 별도 라이선스 필요" — 검색 결과 요약(1차 HF 모델 카드 License 섹션 직접 fetch는 못함, Gaps 참조)
- LiquidAI d1-2B(-GGUF): License 필드가 "lfm1.0"이라는 커스텀 라이선스, 상업적 사용 가능 여부/매출 제한 조항은 모델 카드 페이지에서 명시되지 않음 — [LiquidAI/d1-2B-GGUF](https://huggingface.co/LiquidAI/d1-2B-GGUF)
- Jeeves(9B, PostHog 베이스 Qwen3.5-9B+LoRA): Ollaya 패키지 라이선스는 "업스트림과 동일(Apache-2.0로 보임)"이라는 검색 엔진 요약뿐, 1차 모델 카드 License 필드는 확인 못함 — 검색 결과(Gaps 참조)
- Cygnet-12B: "blockbrain-ai의 Cygnet 프롬프트를 얹은 frozen Gemma 4 12B IT", Ollaya가 GGUF를 그대로 패키징 — [ollaya-dev/cygnet HF](https://huggingface.co/ollaya-dev/cygnet); README도 "Gemma 4 12B as released"라고 명시 — [README.md:218](README.md)
- Jev-Style 0.8B v3/2B v4, Rizzo Flow 4B, JEV-9B, gutsy-0.8b, Deem-4B, Intern-Decision(0.8B/2B/4B), OpenThai-SystemOne, Wald-4B v2.1: 모두 README가 직접 Apache-2.0로 명시 — [README.md:639,640,643,652,653,654,657,658](README.md)
- 벤치 저장소 자체는 MIT이며, "벤치마크된 엔진·데이터셋은 각자 라이선스를 유지한다" — [README.md:1275](README.md)

### Inferences
- 상업적 재배포까지 안전한 쪽은 Apache-2.0 계열(베이스가 Qwen3.5/3.8 또는 Gemma 4 Apache-2.0 공개분)이고, 이 그룹이 상위 20개 중 다수를 차지한다(Clef, Clef-flash, pplx-decider v1.3/v1.2, Decision3 전 사이즈, Decision2-Lux, Winnow-12B, Decider-4B, OneJev-4B, Jev-Style 2B v4, Kev-9B/4B, Intern-Decision-4B, Largha-150M).
- StartLux-4B/0.8B와 OpenJev는 정확도 1·2위권인데도 CC BY-NC 4.0이라, 상업 서비스에 그대로 올리려면 벤더와 별도 라이선스 협상이 필요하다 — "가장 정확한데 상업적으로 가장 까다로운" 조합.
- Drex v1.5와 LiquidAI d1 계열은 "오픈 웨이트"라는 인상과 달리 RAIL-M류/커스텀 조항(매출·펀딩 상한, 경쟁 제품 금지 등)이 걸려 있어, 다운로드 가능하다고 상업적으로 자유로운 것은 아니다.
- Jeeves-9B와 Cygnet-12B처럼 "Ollaya 패키지"로만 유통되는 엔진은 Ollaya 자체 라이선스(Apache-2.0)와 별개로 원저작자(PostHog, Google Gemma 4) 라이선스를 그대로 물려받으므로, 실제 사용 전에 원본 모델 카드의 License 필드를 직접 확인해야 한다.

### Gaps
- Jeeves-9B의 1차 Hugging Face 모델 카드(License 필드)를 직접 fetch하지 못했다 — 검색 엔진 요약만 확보(Apache-2.0로 추정).
- Winnow와 Largha-150M의 1차 모델 카드 License 필드를 직접 열람하지 못했다 — 검색 요약 의존.
- Gemma 4 라이선스 자체가 "Apache-2.0"이라는 검색 결과와, 구글이 과거 Gemma 계열에 적용해온 커스텀 Gemma Terms of Use 사이의 출처 충돌을 해소하지 못했다. Cygnet-12B·Winnow처럼 Gemma 4를 베이스로 쓰는 엔진의 실제 라이선스 조항(사용 제한·재배포 조건)은 Google DeepMind의 공식 Gemma 4 라이선스 페이지를 직접 봐야 확정된다.
- Drex v1.5의 Nace.AI Open RAIL-M 전문(全文), 정확한 매출/펀딩 임계값 조항은 검색 요약에만 의존했고 HF 모델 카드 License 섹션 원문을 직접 인용하지 못했다.
- Decision3(d3) 각 사이즈·Decision2 패밀리의 코드/가중치 분리 라이선스(코드 저장소와 가중치 저장소가 별도 라이선스를 가질 가능성) 여부는 확인하지 못했다.

## 런타임: 각 엔진이 요구하는 런타임(MLX, llama.cpp 빌드, Ollaya 버전/메인 브랜치, Ollama, transformers/peft, vLLM/CUDA, ONNX CPU)과 Mac 외 Linux/NVIDIA 서버에서 돌아가는지

### Takeaway
README의 Install/Ports/Architecture 섹션(1차 출처)에 전 엔진의 정확한 런타임이 핀 버전까지 기록돼 있다. 대부분은 llama.cpp/MLX/ONNX/transformers처럼 플랫폼 중립적인 런타임이라 리눅스+NVIDIA 서버로도 포팅 가능하지만, 일부는 Apple MLX 전용 빌드(`mlx`, `mlx-vlm`)로 서빙되고 있어 그 경우 CUDA 경로로 바꿔 돌리는 작업이 추가로 필요하다.

### Cited Findings
- Clef / Clef-flash: `ggml-org/Clef-GGUF`(Q4_K_M) / `ggml-org/Clef-Flash-GGUF`(Q8_0)를 llama.cpp b11403의 `llama-server`로 서빙, 한 프롬프트에서 모든 질문을 한 번에 답함 — [README.md:631-632,723](README.md)
- pplx-decider(v1.2): Ollaya 0.18.0 데몬 위에서 CPU, fp32, ONNX로 실행 — [README.md:620,317](README.md)
- pplx-decider v1.3: Ollaya 라이브러리에 없어 `serve/predict_server.py`가 모델 카드의 reference path를 직접 실행, Metal(MPS)에서 bf16 — [README.md:656,332](README.md)
- Decision3(nano/lite/mini/flash/edge): Ollaya 0.18.0 데몬에서 CPU, fp32, ONNX로 실행(`OLLAYA_018_TAGS`) — [README.md:327,659](README.md)
- Jeeves-9B: Ollaya 0.18.0 데몬, CPU fp32 ONNX; 웹 검색 결과는 업스트림 추천 경로가 "24 GB GPU가 필요한 Jeeves v2"라고도 적어, 로컬 벤치의 CPU ONNX 실행과 업스트림 권장 배포 방식이 다르다 — [README.md:327](README.md); [bench.ollaya.dev/models/jeeves:9b](https://bench.ollaya.dev/models/jeeves:9b) 검색 요약
- Winnow-12B: Ollaya에서 llama.cpp(Q8_0)로 Metal 실행 — [README.md:319,615-616](README.md)
- Decider-4B: Ollaya 런너에서 CPU, F32, ONNX로 실행(`device=cpu` 로그 확인) — [README.md:315,617](README.md)
- OpenJev: `ggml-org/OpenJev-GGUF` Q4_K_M, llama.cpp b11403 `llama-server`, 텍스트 경로만(비전 프로젝터 미로딩) — [README.md:633](README.md)
- nimble-v3: Ollaya 0.18.0 데몬, CPU fp32 ONNX — [README.md:317,622](README.md)
- OneJev-4B: llama.cpp b12282(b11403은 MTP 레이어 헤더를 거부) 기반 `qev` 서버, Metal — [README.md:321,637,733](README.md)
- Cygnet-12B: Ollaya 0.18.0, llama.cpp(Q8_0), Metal — [README.md:328](README.md); Ollaya가 원저작자의 GGUF를 그대로 패키징해 llama.cpp로 서빙한다고도 확인 — [ollaya-dev/cygnet HF](https://huggingface.co/ollaya-dev/cygnet)
- Decision2-Lux: Ollaya 메인 브랜치 빌드(`0.0.0-dev.cd1022e`)에서 CPU ONNX로 실행 — `decision2-endpoint-v1` 레이아웃은 0.18.0 이하가 못 읽고, 이 빌드의 MLX 엔진도 이 레이아웃을 못 돌려 Metal 대신 CPU로 간다 — [README.md:326-327,647,747](README.md)
- Wald-4B v2.1: 자체 `wald-serve-native`가 llama.cpp b13043 `llama-server`를 띄워 Metal에서 실행, 옵션 문자 확률을 읽음 — [README.md:329,658,759](README.md)
- Drex v1.5: Nace의 llama.cpp 포크(`drex-v1.5` 브랜치, `-DGGML_METAL=ON`)로 Metal에서 실행 — [README.md:319,727](README.md)
- Kev(0.8B/4B/9B): 자체 uv 환경(torch, mlx-lm)으로 MLX 위에서 실행 — [README.md:628,717](README.md)
- Jev-Style 2B v4: `jev-style serve --backend mlx`로 MLX(bf16)에서 실행, 텍스트 전용 빌드 — [README.md:321,639,737](README.md)
- d1-2B: llama.cpp b13043(b11403은 `lfm3` 아키텍처를 모름) `llama-server`, Q8_0, Metal — [README.md:329,649,751](README.md)
- StartLux-0.8B/4B: `startlux-decide serve --backend mlx`, MLX 8-bit, Metal — [README.md:321,331,636,651,731](README.md)
- Intern-Decision-4B: `serve/predict_server.py`가 자체 `inference.py`를 bf16, Metal(MPS)로 감쌈 — [README.md:332,654,757](README.md)
- Largha-150M: Ollaya에서 MLX(fp32)로 실행 — [README.md:328](README.md)
- Ollaya/Laya: Ollaya 0.7.3 데몬, MLX에서 `laya` 실행(한국어는 `laya:multilingual`) — [README.md:319,613,676,99-100](README.md)
- coba-400m: Ollaya에서 MLX로 실행, 컨텍스트 512 토큰(초과 시 `STATE_TRUNCATED`) — [README.md:319,621](README.md)

### Inferences
- llama.cpp(Q8_0/Q4_K_M) 또는 ONNX(CPU, fp32)로 서빙되는 엔진(Clef, Clef-flash, OpenJev, Winnow-12B, Decider-4B, Decision3 전 사이즈, pplx-decider v1.2, nimble-v3, Cygnet-12B, Decision2-Lux, d1-2B, Wald-4B)은 플랫폼 중립적이라 리눅스+NVIDIA 서버(CUDA 빌드의 llama.cpp, 또는 llama.cpp의 CPU/ONNX 경로)로 그대로 옮기기 쉽다 — Mac 전용 요소가 없다.
- 반대로 MLX로만 서빙 중인 엔진(StartLux-4B/0.8B, Kev 전 사이즈, Jev-Style, Largha-150M, Ollaya/Laya, coba-400m, Intern-Decision은 MPS)은 이 벤치의 서버 코드가 Apple Silicon 전용 백엔드를 가정하고 있어, 리눅스/NVIDIA로 옮기려면 vLLM/transformers(CUDA) 경로로 다시 서빙해야 한다 — 가중치 자체는 범용이지만 "이 저장소가 쓰는 서버"가 Mac 전용이라는 뜻.
- Jeeves-9B처럼 "벤치에서는 CPU ONNX, 업스트림 권장은 24GB GPU"처럼 로컬 측정 런타임과 벤더 권장 배포가 다른 경우가 있어, 가이드에는 "여기서 측정한 런타임"과 "벤더가 권장하는 프로덕션 런타임"을 구분해 적어야 한다.

### Gaps
- Decision3, Decision2-Lux, pplx-decider(v1.2/v1.3), Jeeves-9B, Cygnet-12B에 대해 vLLM/CUDA에서 공식적으로 서빙 가능한지(즉 벤더가 그 경로를 지원/문서화하는지)는 README와 검색 결과 모두 명시하지 않는다 — "Ollaya ONNX/CPU로 로컬에서 돈다"는 사실만 확인했고, NVIDIA GPU 가속 서빙 경로의 1차 문서는 찾지 못했다.
- Kev, Jev-Style, StartLux가 vLLM(BF16)에서 공식적으로 서빙된다는 언급이 README에 있지만("StartLux의 공개 수치는 vLLM BF16에서 나온 것"), 그 vLLM 경로가 CUDA 전용인지 Metal(vllm-metal)도 지원하는지는 StartLux 외에는 확인하지 못했다.

## 디스크/메모리 크기, 양자화 옵션

### Takeaway
README가 측정 당시의 다운로드 크기를 대부분 기록해 두었고, GGUF 계열은 Q8_0/Q4_K_M이 흔하며 MLX 계열은 8-bit/bf16이 흔하다.

### Cited Findings
- Clef-flash: `ggml-org/Clef-Flash-GGUF` Q8_0, 9.7 GB; Clef: `ggml-org/Clef-GGUF` Q4_K_M, 19.2 GB(Q8_0는 28.7GB로 36GB Mac에 과도) — [README.md:632,723](README.md)
- OpenJev: Q4_K_M 19.4GB(Q8_0는 28.6GB로 과도) — [README.md:633,723](README.md)
- StartLux-4B: MLX 8-bit, 5.1 GB 다운로드 — [README.md:731](README.md)
- OneJev-4B: `mradermacher/OneJev1.6-4B-GGUF` Q8_0, 4.5 GB — [README.md:637,733](README.md)
- Drex v1.5: Q8_0 GGUF 9.5 GB(원 bf16 가중치는 약 18GB) — [README.md:727](README.md); bf16 총합 약 18GB — 검색 결과(nace-ai/drex-v1.5 HF 페이지 요약)
- Winnow-E4B: 8.0 GB(Q8_0), Winnow-12B: 12.7 GB(Q8_0) — [README.md:615-616,719](README.md)
- JEV-9B: 18 GB(가중치+어댑터+헤드, 비전/vLLM 어댑터 제외) — [README.md:743](README.md)
- d1-2B: Q4_0 1.05GB, Q4_K_M 1.1GB, Q8_0 1.85GB, BF16/F16 3.47GB — [LiquidAI/d1-2B-GGUF](https://huggingface.co/LiquidAI/d1-2B-GGUF)
- 메모리: Kev-4B 서버 기동 후 RSS 2.7GB; Winnow 8.0GB 다운로드, Winnow-12B 13GB, Decider-4B 8.4GB, Decider-2B 3.8GB, Von 3.2GB; AnyJev·CLM(Qwen3-8B, vllm-metal)은 Metal wired 28.1GB의 0.7(약 20GB)을 예약 — [README.md:1268-1271](README.md)
- 메모리 압박: StartLux-4B가 두 30문항 세트와 BANKING77-20에서 `warn` 도달, 그 외 엔진(Clef, Drex, JEV-9B 포함)은 모두 `normal` 유지 — [README.md:373-376](README.md)

### Inferences
- StartLux-4B는 정확도 상위권인데도 36GB 머신에서 메모리 압박 `warn`에 도달한 유일한 상위 엔진이라, 더 작은 메모리의 서버에서는 OOM 여유가 없을 수 있다.
- Clef/OpenJev는 Q8_0 양자화가 36GB Mac에는 과도해 Q4_K_M을 쓴다는 사실 자체가, 이 두 모델을 품질 손실 없는 Q8_0으로 서빙하려면 더 큰 메모리(40GB 이상 추정)가 필요함을 시사한다(구체 임계값은 미검증).

### Gaps
- Jeeves-9B, Cygnet-12B, Decision3 각 사이즈, Decision2-Lux의 정확한 디스크 용량(GB)은 README에 기록돼 있지 않다.
- GGUF 외에 각 엔진의 MLX 양자화(4bit/6bit/8bit) 옵션이 몇 가지씩 더 있는지는 전부 확인하지 못했다(StartLux 8bit, Jev-Style bf16만 1차로 확인).

## 호스티드/API 제공 여부와 공개 가격

### Takeaway
Clef/Clef-flash는 모델 카드에서 Cloudflare Workers AI 연동 여부를 확인할 수 없었고, pplx-decider(Perplexity)와 Nimble(Bespoke Labs)은 명확한 유료 API와 가격이 있다.

### Cited Findings
- Cloudflare/clef, Cloudflare/clef-flash 모델 카드는 SGLang/vLLM/HF Inference Endpoints 배포만 언급하고, Cloudflare Workers AI 연동이나 그 가격은 카드 본문에 없다 — [Cloudflare/clef-flash](https://huggingface.co/Cloudflare/clef-flash), [Cloudflare/clef](https://huggingface.co/Cloudflare/clef)
- pplx-decider-flash-v1.3: Perplexity Decisions API에서 $0.01/백만 입력 토큰, 출력 토�큰 무료, 요청당 과금 없음(단, 다른 출처는 "$0.02/백만 토큰"이라고도 적어 출처 간 숫자가 다르다) — [datastudios.org](https://www.datastudios.org/post/perplexity-decider-v1-3-locate-extraction-0-02-per-1m-tokens) 대 검색 엔진 요약("$0.01/백만 입력, 출력 무료")
- OpenRouter에 `perplexity/pplx-decider-flash-v1.3:free`, `~perplexity/pplx-decider-flash-latest` 경로가 등록돼 있어 오픈라우터를 통한 API 접근도 가능 — [OpenRouter](https://openrouter.ai/perplexity/pplx-decider-flash-v1.3:free)
- Bespoke-Nimble-9B-v4(오픈 웨이트)는 무료(자가 호스팅, $0/백만 토큰), CC BY-NC 4.0이라 상업적 사용 불가; 반면 벤더가 2026-10-13 공개한 `nimble-v4`/`nimble-v4-max`는 API 전용 유료 서비스(`api.bespokelabs.ai/v1/systemone`)로 입력 토큰당 각각 $0.04/M, $0.09/M — [modelsystem.one](https://modelsystem.one/news/bespoke-nimble-v4/) 검색 요약
- README도 "Nimble-v4는 API 전용이라 측정하지 않는다"고 명시 — [README.md:622](README.md)

### Inferences
- Perplexity와 Bespoke Labs 둘 다 "오픈 웨이트(로컬 가능) + 더 최신/강한 버전은 유료 API 전용"이라는 동일한 전략을 쓰고 있어, 로컬에서 측정한 pplx-decider v1.2/v1.3과 nimble-v3는 각 회사의 최신 상용 버전(v1.3 API 변형, nimble-v4)보다 못할 수 있다.
- Clef/Clef-flash가 Cloudflare 이름을 달고 있어도 Workers AI에 올라가 있다는 증거를 찾지 못했으므로, "Cloudflare Workers AI에서 Clef를 호출할 수 있다"는 가정은 확인 전 성급한 결론이다.

### Gaps
- Cloudflare Workers AI 모델 카탈로그 페이지(workers.cloudflare.com 등)를 직접 열람하지 못해 Clef/Clef-flash의 Workers AI 등재 여부와 가격을 확정하지 못했다.
- pplx-decider API 가격이 출처마다 $0.01과 $0.02로 갈려, 1차 Perplexity 공식 문서(`docs.perplexity.ai/docs/decisions/quickstart`)를 직접 열람해 확정하지 못했다.
- Nimble-v4/v4-max 가격의 1차 출처(Bespoke Labs 공식 페이지)를 직접 fetch하지 못했다 — 서드파티 집계 사이트 요약에만 의존했다.

## TypeSafe Jev의 POST /v1/systemone 와의 와이어 포맷 호환성

### Takeaway
README는 "모든 엔진이 TypeSafe의 `POST /v1/systemone` 와이어 포맷을 말한다"고 명시적으로 선언하며, 다만 그 중 다수는 엔진 자체가 아니라 이 저장소의 어댑터(`serve/*.py`, 각 `serve-*.sh`)가 포맷을 맞춰주는 래퍼라는 점이 중요하다.

### Cited Findings
- "All speak TypeSafe's `POST /v1/systemone` wire format" — [README.md:661](README.md)
- Clef-flash/Clef는 네이티브로 `/v1/systemone`을 말하는 llama.cpp 빌드(b11403, `clef` 아키텍처가 Homebrew 0.5.0 이후에 들어옴)가 필요 — [README.md:723](README.md)
- JEV-9B는 "모델 카드가 자체 System One 서버를 제공하지 않아, `serve/jev_server.py`가 카드의 `transformers`+`peft` 경로를 `/v1/systemone` 포맷으로 감싼다" — [README.md:643,743](README.md)
- Intern-Decision, sysone, pplx-decider v1.3, OpenThai도 동일하게 `serve/predict_server.py`가 자체 추론 스크립트를 `/v1/systemone`으로 감싸 서빙 — [README.md:654,656-657,757](README.md)
- OneJev-4B는 `qev serve`가 llama-server의 next-token logprobs를 읽어 `/v1/systemone` 응답을 만든다 — [README.md:401-404,637](README.md)
- AnyJev는 `serve/anyjev_server.py`가 vLLM의 logprobs를 읽어 `/v1/systemone` 포맷으로 감싼다 — [README.md:627,715](README.md)

### Inferences
- "이 엔진이 `/v1/systemone`을 말한다"는 README의 주장은, 상당수 엔진(JEV-9B, Intern-Decision, sysone, pplx-decider v1.3, OpenThai, OneJev, AnyJev, Von, bev-decider, Kev, Jeff 등)에서는 모델 자체 API가 아니라 이 저장소가 직접 작성한 어댑터(`serve/*.py`, `qev`, `von-sdk` 등)가 변환해주는 결과다. 따라서 "TypeSafe Jev와 와이어 호환"이라는 말은 엔진 고유 속성이 아니라 "Jev 호환 레이어가 이미 존재/작성됨"이라는 배포 편의성으로 읽어야 한다 — 다른 서버(자체 vLLM 배포 등)에 이 엔진들을 올리면 이 호환 레이어를 별도로 재구현해야 한다.
- 반대로 Clef/Clef-flash, Decision3, Decision2, pplx-decider(v1.2), Winnow, Decider, Jeeves, Cygnet, Tev1(Ollama 자체가 `/v1/systemone` 응답), d1, StandardOne, Wald 등은 Ollaya/llama.cpp/Ollama 쪽에서 이미 `/v1/systemone`을 구현해 제공하므로, Ollaya나 해당 llama.cpp 빌드만 세팅하면 추가 어댑터 코드 없이 바로 와이어 호환이다.

### Gaps
- TypeSafe Jev의 `POST /v1/systemone` 공식 스펙 문서(필드 정의, 버전닝 정책)를 1차로 열람하지 못해, 이 저장소의 어댑터들이 스펙의 어느 버전과 호환되는지, 혹은 사소한 필드 누락이 있는지는 검증하지 못했다.
- Cloudflare Workers AI나 Perplexity Decisions API가 `/v1/systemone`과 동일한 요청/응답 스키마를 쓰는지(즉 로컬 엔진에서 호스티드 API로 코드 변경 없이 전환 가능한지)는 확인하지 못했다 — Perplexity 쪽은 "Decisions API"라는 별도 이름의 엔드포인트를 쓰는 것으로 보이며 스키마 동일성은 미검증.
