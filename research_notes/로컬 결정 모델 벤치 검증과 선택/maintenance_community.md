# 로컬 Jev-style "System One" 결정 모델 — 유지보수 현황과 커뮤니티 평판

대상: Clef / Clef-flash, StartLux-4B / StartLux-0.8B, pplx-decider(v1.2/v1.3), Decision3-flash/mini/nano
(vLLM Semantic Router "Decision 3.0"), Jeeves-9B, Winnow-12B, Decider-4B, OpenJev, nimble-v3, OneJev-4B,
Cygnet-12B, Decision2-Lux, Wald-4B, Drex v1.5, Kev-9B/4B, Jev-Style 2B v4, d1-2B, Intern-Decision-4B,
Largha-150M, Ollaya/Laya, coba-400m 등. 조사 시점: 2026-12-15, 범위는 2026년(중순까지), 더 오래된 사실은 날짜를
표기했다.

## 출시 주기 — 최초 출시일, 최근 출시/개정일, 버전 수, 로드맵

### Takeaway
이 생태계는 2026년 한 해 동안 "TypeSafe Jev"라는 상용 모델을 겨냥한 오픈 대안이 분기마다 쏟아진 전형적인
패스트-팔로워 구도다. Cloudflare(Clef), Perplexity(pplx-decider), vLLM Semantic Router(Decision
1.0→2.0→3.0), Nace AI(Drex)처럼 회사가 공식 블로그·릴리스 노트로 버전을 올리는 축과, 개인 개발자가 1회성으로
공개하고 이후 멈추는 축이 뚜렷이 갈린다.

### Cited Findings
- Cloudflare는 2026-10-01에 Clef·Clef-flash를 오픈소스로 공개했고, 2026-12-12~14 사이 2세대 "Clef 2"(Qwen4
  MoE 백본, 57B)를 Workers AI와 Hugging Face에 추가로 공개했다 — 약 2.5개월 만의 메이저 개정 —
  [MarkTechPost(2026-10-01)](https://www.marktechpost.com/2026/10/01/cloudflare-releases-clef-and-clef-flash/),
  [MarkTechPost(2026-12-12)](https://www.marktechpost.com/2026/12/12/cloudflare-clef-2-decision-model-workers-ai/),
  [Cloudflare 블로그](https://blog.cloudflare.com/clef-decision-models),
  [technology.org(2026-12-14)](https://www.technology.org/2026/12/14/cloudflare-clef-2-open-weight-decision-model-workers-ai-57b/).
- StartLux-Decision은 v1(4B)에서 v1.1(0.8B/2B/4B/9B/27B, "Instant"·"AutoThink" 변종)까지 여러 세대의
  Hugging Face 리포가 존재하고, arXiv 2610.17309("AutoThink Decision Models with Reinforcement Learning")가
  방법론 논문으로 함께 간다 — [HF: StartLux-Decision-v1-4B](https://huggingface.co/startlux-models/StartLux-Decision-v1-4B),
  [HF: v1.1-27B-Instant](https://huggingface.co/startlux-models/StartLux-Decision-v1.1-27B-Instant),
  [arXiv 2610.17309](https://arxiv.org/pdf/2610.17309).
- Ollama는 v0.40.6~0.40.7(2026-10-16~18)에서 Perplexity의 pplx-decider(27B)를 라이브러리에 추가했고, 이후
  v1.2 경량판(4.5B 증류, flash)이 Hugging Face GGUF로 별도 배포됐다. README 본문에서 언급된 v1.3은 이번 조사의
  검색 결과에서 별도 발표 기사를 찾지 못했다(아래 Gaps) —
  [ollama.com/library/pplx-decider](https://ollama.com/library/pplx-decider),
  [mrsaynothing.dev(2026-10-22)](http://mrsaynothing.dev/en/space/2026-10-22-how-to-run-pplx-decider-locally-with-ollama),
  [CSuite](https://csuite.so/models/perplexity-pplx-decider).
- vLLM Semantic Router는 Decision 1.0(Eos/Sol/Nox/Lux, Qwen3.5 기반) → Decision 2.0(Kai-0.6B·Eos-0.8B·
  Sol-2B·Nox-4B·Lux-9B·Vega-27B, Qwen3.8-27B 어댑터 포함) → Decision 3.0(0.8B~27B 5종, Apache-2.0, "d3-flash"
  포함)까지 세 세대를 공개 릴리스로 거쳤고, MarkTechPost가 2026-10-11에 Decision 3.0 발표를 다뤘다 —
  [vllm-sr.ai 블로그](https://vllm-sr.ai/blog/decision-models/),
  [MarkTechPost(2026-10-11)](https://www.marktechpost.com/2026/10/11/what-is-decision-3-0-vllm-semantic-routers-new-open-decision-models/),
  [ModelSystem.One](https://modelsystem.one/news/vllm-sr-decision-2-family/),
  [GitHub vllm-project/semantic-router](https://github.com/vllm-project/semantic-router).
- Drex v1.5(Nace AI)는 2026-10-09 전후 공개됐고, Nace AI의 공식 X 계정이 "오늘 오픈소스화한다"고 공지했다 —
  단발성 출시 이후 후속 버전 발표는 검색에서 확인되지 않았다 —
  [X/@NaceAI](https://x.com/NaceAI/status/2108668596276867118),
  [MarkTechPost(2026-10-09)](https://www.marktechpost.com/2026/10/09/nace-ai-open-sources-drex-1-5-a-9b-decision-model-that-scores-options-not-text/).
- PostHog의 Jeeves(9B)는 README/기사상 단일 버전만 확인되며 "추론 후 결정"이라는 설계로 TypeSafe Jev 포맷
  호환을 표방한다 — [HF: PostHog/jeeves](https://huggingface.co/PostHog/jeeves),
  [eesel.ai 블로그](https://www.eesel.ai/blog/posthog-jeeves).
- Kev(Jared Palmer)는 0.8B/4B/9B 세 크기로 한 저장소 안에서 공개됐고, 이후 별도의 메이저 버전업 공지는
  검색에서 발견되지 않았다 — [GitHub jaredpalmer/kev](https://github.com/jaredpalmer/kev),
  [ModelSystem.One](https://modelsystem.one/models/kev/).
- 타입드 디시전 리더보드 자체는 TypeSafe의 Jev 1.13.0이 "2026-09-15 출시"로 기준점 역할을 하며, 이를 뒤쫓는
  오픈 모델들이 거의 매주 새 리포로 등장하는 구도다 —
  [arXiv 2610.29052v1](https://arxiv.org/pdf/2610.29052v1),
  [MarkTechPost "20 Jev Alternatives"(2026-10-17)](https://www.marktechpost.com/2026/10/17/20-jev-alternatives-the-decision-models-taking-on-typesafe-in-2026/).

### Inferences
- 회사가 등 뒤에 있는 엔진(Clef/Clef-flash, pplx-decider, Decision3 계열, Drex, StartLux)은 메이저 버전(2세대,
  v1.1, Decision 2.0→3.0 등)까지 확인되어 단발성 공개가 아니라 로드맵을 따라가는 것으로 보인다. 반대로 개인
  저장소형 엔진(Kev, Jeeves, OpenJev 다수 포팅본)은 초기 공개 이후 추적 가능한 후속 릴리스가 README/기사
  검색에서 보이지 않아, 로드맵 유무가 "회사 배후" 여부와 상관관계가 있어 보인다.

### Gaps
- pplx-decider v1.2와 v1.3의 정확한 출시일·변경 로그는 찾지 못했다(README는 "2026-12 (new)"라고만 적어
  pplx-decider v1.3가 2026-12 측정 추가분임을 알려줄 뿐, Perplexity 측 공식 발표 링크는 검색에서 확인 못함).
- Winnow-12B, OneJev-4B, Cygnet-12B, Wald-4B, Intern-Decision-4B, Largha-150M, coba-400m, d1-2B, Jev-Style
  2B v4, Decision2-Lux 각각의 "최초 공개일" 단일 날짜는 모델 카드 수준에서만 간접 확인되고(Hugging Face 리포
  생성일 등은 이 조사에서 직접 열람하지 않음), 명시적 발표 기사나 버전 이력은 찾지 못했다.

## 저장소 건강도 — GitHub 스타, 이슈, 최근 커밋, 기여자 수, Hugging Face 다운로드/좋아요

### Takeaway
스타·포크 수가 확인되는 저장소는 소수(Nimble, Kev 일부 소스)뿐이고, 대부분의 엔진은 공식 "1차" 저장소가
무엇인지조차 식별하기 어려울 만큼 미러/포크가 난립해 있다. 이는 그 자체로 생태계 성숙도가 낮다는 신호다.

### Cited Findings
- Bespoke Labs의 Nimble(bespokelabsai/nimble)은 2026-09-18에 1차 저장소가 만들어졌고, 2026-09-21 기준
  GitHub 스타 1,111 / 포크 80으로 집계됐다 — [GitHub bespokelabsai/nimble](https://github.com/bespokelabsai/nimble)
  (검색 결과 요약 기준, 날짜는 2026-09-21).
- Kev 관련 숫자는 출처마다 크게 엇갈린다: 한 소스는 "메인 Kev 저장소 10.8k 스타", 다른 소스는 "가장 많이
  스타받은 오픈 Jev 재구현, 약 8.2k 스타·520+ 포크"라고 적고, 실제 검색된 GitHub 포크들(jaredpalmer/kev,
  zhulinchng/kev, arjun988/Kev 등)은 0~23 스타 수준으로 그 둘과 맞지 않는다 — 수치 간 모순이 있어 신뢰도
  낮음으로 표시한다 — [GitHub jaredpalmer/kev](https://github.com/jaredpalmer/kev),
  [GitHub zhulinchng/kev](https://github.com/zhulinchng/kev),
  [GitHub arjun988/Kev](https://github.com/arjun988/Kev),
  [ModelSystem.One](https://modelsystem.one/models/kev/) — **검증 필요(unverified): "10.8k"/"8.2k" 모두 1차
  출처(GitHub 저장소 페이지 자체)가 아닌 2차 요약글에서 나왔다.**
- OpenJev는 하나의 "공식" 구현이 아니라 최소 7개 이상의 독립 GitHub 저장소가 "OpenJev"라는 이름을 공유한다
  (eightman999/open-jev-typed-decision-engine, Heman10x-NGU/openJev-verdict-2.0, alanhuangyoo/OpenJev,
  Alistair77/openjev, lookski/openjev, S1LV3RJ1NX/openjev, GPT-AGI/OpenJev, razorback16/openjev) — 어느
  것이 이 벤치의 README가 가리키는 `openjev/openjev` 모델 카드와 같은 계열인지 저장소 목록만으로는 식별할 수
  없다 — [GitHub 검색 결과 목록](https://github.com/alanhuangyoo/OpenJev).
- Ollaya(ollaya-dev/ollaya)는 공식 저장소 하나에 다수의 개인 포크(chaithanyakasi27, r33drichards, Airradda,
  MauricioPerera 등)가 있고, 공식 저장소는 v0.3.2 등 태그된 릴리스를 깃허브 Releases 페이지에 올리고 있다 —
  [GitHub ollaya-dev/ollaya](https://github.com/ollaya-dev/ollaya),
  [Releases](https://github.com/ollaya-dev/ollaya/releases),
  [v0.3.2 릴리스](https://github.com/ollaya-dev/ollaya/releases/tag/v0.3.2).
- Winnow-12B의 1차 배포자는 개인(EldanRing)으로 보이며, 별도의 추론 서버 저장소
  (EldanRing/winnow-inference)가 있고 GGUF(Q8_0/BF16/NVFP4) 빌드를 올려둔다 — 스타 수는 검색 결과에서
  확인 못함 — [GitHub EldanRing/winnow-inference](https://github.com/EldanRing/winnow-inference).
- vLLM Semantic Router(Decision 1.0/2.0/3.0의 모체 조직)는 CNCF/vLLM 프로젝트 산하 성격의 공개
  저장소(vllm-project/semantic-router)에서 PR 단위로 모델 런타임을 추가하고 있다(예: PR #4481, "Decision
  2.0을 vllm-sr에서 서빙") — 이는 단일 개발자 레포보다 거버넌스가 뚜렷한 사례다 —
  [GitHub PR #4481](https://github.com/vllm-project/semantic-router/pull/4481),
  [GitHub vllm-project/semantic-router](https://github.com/vllm-project/semantic-router).

### Inferences
- "1차 저장소가 무엇인지조차 불명확"한 패턴(OpenJev, 그리고 Kev의 스타 수 불일치)은 그 엔진이 단일 신뢰
  가능한 유지보수 채널을 갖지 못했다는 뜻으로 읽을 수 있다 — 장기 리스크 판단에서 "누가 패치를 낼지 모른다"는
  신호로 다뤄야 한다.
- vLLM Semantic Router와 Cloudflare Clef처럼 조직 산하 공개 저장소에서 PR/릴리스가 도는 엔진은 상대적으로
  유지보수 리스크가 낮다고 볼 근거가 있다.

### Gaps
- GitHub 이슈 open/closed 건수, 기여자(contributor) 수, Hugging Face 다운로드/좋아요 수치는 이번 조사의
  WebSearch 결과에서 직접 확인되지 않았다(실제 GitHub/HF 페이지를 열어 숫자를 읽는 WebFetch 단계를 거치지
  못했다 — 조사 예산 내에서 우선순위를 커버리지 확보에 두었기 때문). 이 숫자들이 필요하면 각 저장소의
  GitHub Insights/HF 모델 카드를 직접 열어 날짜를 박아 재확인해야 한다.
- Clef, Clef-flash, StartLux, pplx-decider, Drex, Jeeves, Winnow, Decision3 계열, Cygnet-12B, Wald-4B,
  Intern-Decision-4B, Largha-150M, coba-400m, d1-2B, Jev-Style 2B v4, OneJev-4B의 GitHub 이슈/커밋 활동
  빈도는 확인하지 못했다.

## 배후 주체와 방치(abandonment) 신호

### Takeaway
배후가 뚜렷한 회사/연구팀(Cloudflare, Perplexity, vLLM Semantic Router, PostHog, Nace AI, Bespoke Labs,
startlux-models)과, 배후가 개인이거나 불명확한 엔진(Kev=Jared Palmer 개인, Winnow=EldanRing 개인, OpenJev=
다수의 개인 포크, Ollaya 자체는 조직형이지만 Laya/coba 등 하위 모델의 저작권자는 Ollaya 팀 자체 추정)으로
뚜렷이 갈린다.

### Cited Findings
- Clef/Clef-flef/Clef-2: Cloudflare 공식 — [blog.cloudflare.com](https://blog.cloudflare.com/clef-decision-models).
- StartLux-Decision 전 라인업: startlux-models(회사/팀 네임스페이스), arXiv 논문 저자진과 연결 —
  [arXiv 2610.17309](https://arxiv.org/pdf/2610.17309).
- pplx-decider: Perplexity AI 공식(Ollama 라이브러리 등록, Qwen3.8-27B 파인튜닝) —
  [ollama.com/library/pplx-decider](https://ollama.com/library/pplx-decider).
- Decision 1.0/2.0/3.0: vLLM Semantic Router 프로젝트(오픈소스 조직, vllm-project 산하) —
  [vllm-sr.ai](https://vllm-sr.ai/blog/decision-models/).
- Jeeves-9B: PostHog(SaaS 회사) 공식, MIT 라이선스로 학습 코드까지 공개 —
  [HF PostHog/jeeves](https://huggingface.co/PostHog/jeeves).
- Drex v1.5: Nace AI(스타트업) 공식 X 계정이 발표 —
  [X/@NaceAI](https://x.com/NaceAI/status/2108668596276867118).
- Nimble: Bespoke Labs(회사) 공식, Apache-2.0, 학습 데이터까지 공개 —
  [GitHub bespokelabsai/nimble](https://github.com/bespokelabsai/nimble).
- Kev: 개인 개발자 Jared Palmer — [GitHub jaredpalmer/kev](https://github.com/jaredpalmer/kev).
- Winnow-12B: 개인 "EldanRing"(Gemma 4 12B의 독립 파인튜닝) —
  [GitHub EldanRing/winnow-inference](https://github.com/EldanRing/winnow-inference).
- OpenJev: 배후가 사실상 복수의 서로 무관한 개인/팀으로 분산(alanhuangyoo, lookski, S1LV3RJ1NX,
  Heman10x-NGU 등) — 단일 주체가 없다는 것 자체가 리스크 신호다 —
  [GitHub 검색 결과](https://github.com/alanhuangyoo/OpenJev).
- Ollaya: ollaya-dev 조직(러너/레지스트리 역할, Laya·coba 등 자체 소형 모델도 ollaya-dev 네임스페이스에서
  배포) — [GitHub ollaya-dev](https://github.com/ollaya-dev/), [HF ollaya-dev/coba-400m](https://huggingface.co/ollaya-dev/coba-400m).
- OneJev-4B: OmniJev(팀/프로젝트 네임스페이스)가 1차 저작권자, prithivMLmods·mradermacher·reneeice 등은
  GGUF 재양자화 미러일 뿐 원저자가 아니다 — [HF OmniJev/OneJev-4B](https://huggingface.co/OmniJev/OneJev-4B).

### Inferences
- 배후가 회사/조직인 엔진은 README의 모델 카드가 학습 데이터·라이선스를 상대적으로 투명하게 공개하는 경향이
  있다(Nimble, Jeeves, Clef-flash/Clef는 예외적으로 데이터 비공개). 개인 배후 엔진은 카드 정보가 소략한 경우가
  많아(README 본문의 "unknown" 표기 다수와 일치) 장기 유지보수 신뢰도를 낮게 볼 근거가 된다.
- 명시적인 "방치(archived/deprecated)" 공지는 이번 검색에서 어느 엔진에 대해서도 발견되지 않았다 — 다만
  이는 "방치되지 않았다"를 입증하는 게 아니라 "방치 공지를 낸 사례를 못 찾았다"는 뜻으로만 해석해야 한다.

### Gaps
- Cygnet-12B, Decider-4B, Wald-4B, Intern-Decision-4B, Largha-150M, d1-2B, Jev-Style 2B v4,
  Decision2-Lux(Decision 2.0의 Lux 사이즈로 추정되나 배후 동일성은 교차 확인 못함)의 배후 주체를 개별적으로
  특정하는 1차 출처를 찾지 못했다 — README의 학습 데이터 각주 외에는 이번 조사에서 보강하지 못했다.
- 어떤 엔진이 "유지보수 중단"을 공식 선언했는지 GitHub Archived 배지·커밋 그래프를 직접 확인하지 않았다(검색
  엔진 스니펫만으로는 판단 불가).

## 커뮤니티 반응 — HN, r/LocalLLaMA, X, 독립 벤치마크, 버그 리포트

### Takeaway
Hacker News에는 2026년 내내 Jev류 로컬 대안을 소개하는 "Show HN" 글이 꾸준히 올라왔고(Kev, Ollaya, Clef,
TinyJev, Jevstiller, Flide 등), 학계 쪽에서는 옵션 순서 편향(option-order bias)과 보정(calibration) 문제를
다루는 arXiv 논문이 여러 편 나와 이 벤치의 README가 지적하는 "order-flip", "진위 편향" 이슈와 궤를 같이한다.

### Cited Findings
- Hacker News에 올라온 관련 Show HN/게시물: "Clef: Open-weight decision models, and new RL fine-tuning
  platform"(https://news.ycombinator.com/item?id=49923692), "Kev: Tiny Jev-like family of decision
  models"(https://news.ycombinator.com/item?id=49783999), "Ollaya"(https://news.ycombinator.com/item?id=49848269),
  "Show HN: Flide: Make Jev-like decision models up to 9.5x faster"(https://news.ycombinator.com/item?id=50421155),
  "TinyJev"(https://news.ycombinator.com/item?id=49804866), "Jev in 25 Lines of
  Python"(https://news.ycombinator.com/item?id=49812769), "Show HN: Jevstiller"(https://news.ycombinator.com/item?id=49891769).
  이 목록은 2026년 한 해 동안 로컬 Jev 대안에 대한 HN 관심이 끊이지 않았다는 근거이지만, 포인트 수·댓글 수는
  검색 스니펫에 나오지 않아 본문에서 확인하지 못했다(Gaps 참조).
- 옵션 순서를 [PASS, BAN]에서 [BAN, PASS]로 바꾸자 로컬 Qwen3-4B 기반 모델의 판정이 180도 뒤집혔다는 재현
  사례가 Towards AI 블로그에 보고됐다 — [pub.towardsai.net](https://pub.towardsai.net/i-tried-emulating-jev-locally-with-ollama-here-are-the-3-structural-traps-i-hit-bde20823caf7).
- arXiv에 옵션 순서 편향·보정 문제를 다루는 논문이 다수 존재: "Are AI Decision Models Biased? A Case Study
  of Jev"(arXiv 2610.19619), "Understanding Jev-Style System One Models: Does Structure Reduce Selection
  Bias?"(arXiv 2610.35826), "Consider, Then Choose: Order-Invariant Decisions in System One
  Models"(arXiv 2610.18233), "MM-SystemOneBias"(arXiv 2611.26557), "Option Order and Labels in Jev-Style
  Visual Decisions"(arXiv 2611.37999), "When Multiple Choices Are Correct: Asymmetric Probability
  Allocation in Jev and Other Decision Models"(arXiv 2610.29217) — 이는 이 벤치 README가 쓰는 "order-flip"
  측정치, 그리고 Decision2-Sol이 MASSIVE-en에서 20개 중 마지막 옵션을 145/300회 고르는 것 같은 구조적 결함과
  같은 계열의 문제로 보인다.
- Substack 글 "Decision model Jev rejected only 63.4% of incorrect answers as judge"는 Jev를 LLM 판정자로
  썼을 때 오답 기각률이 낮다고 보고한다 — [aimatterin.substack.com](https://aimatterin.substack.com/p/decision-model-jev-rejected-only).
- 독립 리더보드/정리 글들이 Jev와 오픈 경쟁자를 나란히 순위 매긴다: Papers with Code "Typed Decisions"
  리더보드(Jeva-4B가 78.3으로 1위, Jev는 하단 그룹 — 원 저자 수치와 다른 줄 세우기), JevBench 리더보드에서는
  TypeSafe Jev 1.13.0이 74.4로 1위, Theodore Lee의 SemIf(73.1), Maisa의 djev(73.0)가 뒤를 잇는다 —
  [paperswithcode.co](https://paperswithcode.co/benchmark/typed-decisions),
  [arXiv 2610.29052v1](https://arxiv.org/pdf/2610.29052v1). 이 둘의 순위가 다르다는 것 자체가, "어느
  독립 벤치를 보느냐에 따라 저자 발표 수치와 순위가 뒤집힌다"는 신호다.
- MarkTechPost의 "20 Jev Alternatives" 정리 기사(2026-10-17)는 이 README가 다루는 다수 엔진(Kev, Winnow,
  OpenJev, Nimble, Drex 등)을 포함해 생태계 전반을 조망한다 —
  [MarkTechPost](https://www.marktechpost.com/2026/10/17/20-jev-alternatives-the-decision-models-taking-on-typesafe-in-2026/).

### Inferences
- 옵션 순서 편향은 특정 엔진만의 결함이 아니라 이 README의 "Outliers"(Decision 2.0 Sol의 145/300회 마지막
  옵션 선택) 사례처럼 Jev-style 아키텍처 전반에서 반복 관찰되는 범주형 문제로 보인다 — 학술 문헌과 이 벤치의
  실측이 서로를 뒷받침한다.
- 독립 벤치마크 간 순위 불일치(Papers with Code vs JevBench)는 "저자 발표 수치를 다른 벤치가 그대로
  재현하지 않는다"는 이 README의 톤(McNemar 보정, `†` 학습 데이터 오염 표시)과 같은 방향이며, 가이드 독자에게
  "한 벤치의 1등이라는 말만으로 engine을 고르지 말라"는 근거로 쓸 수 있다.

### Gaps
- r/LocalLLaMA의 구체적 게시물(제목, 업보트, 댓글)은 이번 WebSearch에서 직접 확인하지 못했다 — "typed-decisions"
  서브레딧 언급은 검색됐으나(“LocalLLaMA/typed-decisions” 문구) 이것이 실제 서브레딧 스레드인지 벤치 이름인지
  소스 레벨에서 구분하지 못했다.
  - **명시 모순 신호**: 검색 스니펫 중 "The connection to r/LocalLLaMA appears through the typed-decisions
    benchmark... LocalLLaMA/typed-decisions serves as the public benchmark"라는 문구는 2차 요약(AI가 생성한
    스니펫 해설)일 가능성이 높고, 1차 소스에서 직접 확인하지 못했다. 독자에게 r/LocalLLaMA 반응으로 인용하지
    말 것을 권한다.
- X(트위터)에서 각 엔진에 대한 실사용자 반응(칭찬/불만 스레드)은 Nace AI의 공식 공지 1건 외에는 확인하지
  못했다.
- Decision3-flash/mini/nano, Jeeves-9B, Cygnet-12B, OneJev-4B, Largha-150M, coba-400m, Jev-Style 2B v4,
  Wald-4B, Intern-Decision-4B 각각을 겨냥한 독립 리뷰·벤치마크(저자 수치에 동의/반박)는 찾지 못했다 — 이
  README 자체가 사실상 이들에 대한 몇 안 되는 독립 재측정 중 하나로 보인다.

## 2026년 Jev / System One 생태계 전반의 진화 — TypeSafe Jev, typed-decisions 리더보드, 신규 진입자

### Takeaway
2026년은 상용 TypeSafe Jev(2026-09-15 출시, v1.13.0)를 기준점으로 삼아 오픈소스 대안이 폭발적으로 늘어난
해다: 대기업(Cloudflare, Perplexity, PostHog)부터 개인 리포지토리까지 최소 20종 이상이 공개됐고, "Ollaya"
같은 러너/레지스트리, "Flide" 같은 추론 가속기, 독립 리더보드(JevBench, Papers with Code typed-decisions,
Ollaya Bench)가 같은 시기에 등장해 생태계가 하나의 레이어드 스택(모델 → 러너 → 벤치)으로 자리 잡았다.

### Cited Findings
- TypeSafe Jev는 2026-09-15 출시(1.13.0), 타입드 디시전 리더보드에서 정확도 0.726으로 선두, 교사 자기일치
  상한은 0.735 — [arXiv 2610.29052v1](https://arxiv.org/pdf/2610.29052v1).
- "20 Jev Alternatives"(MarkTechPost, 2026-10-17)가 한 해 동안 등장한 경쟁 모델을 20종으로 정리 —
  [MarkTechPost](https://www.marktechpost.com/2026/10/17/20-jev-alternatives-the-decision-models-taking-on-typesafe-in-2026/).
- Ollaya는 "결정 모델계의 Ollama"를 표방하며 29개 모델 패밀리(Laya, pplx-decider, Clef, Winnow, coba 등)를
  러너 하나로 통합했고, 자체 공개 벤치 사이트("Ollaya Bench", bench.ollaya.dev)를 운영한다 —
  [GitHub ollaya-dev/ollaya](https://github.com/ollaya-dev/ollaya),
  [bench.ollaya.dev](https://bench.ollaya.dev/).
- 추론 가속 레이어도 별도로 등장: "Flide"는 Jev류 결정 모델을 최대 9.5배 가속하고 30종 이상의 로컬 모델을
  지원한다고 HN에 소개됐다 — [HN](https://news.ycombinator.com/item?id=50421155).
- 독립 리더보드 간 불일치(Papers with Code "Jeva-4B 78.3 1위" vs JevBench "TypeSafe Jev 1.13.0 74.4 1위")는
  "타입드 디시전" 영역에 단일 합의된 순위가 아직 없다는 신호다 —
  [paperswithcode.co](https://paperswithcode.co/benchmark/typed-decisions),
  [arXiv 2610.29052v1](https://arxiv.org/pdf/2610.29052v1).
- 학술 쪽에서도 "System 1 agents"(arXiv 2611.21053), "Decision Models vs. LLMs as Rubric
  Judges"(arXiv 2609.29769), "Typed Decision Models: An Early Evidence Audit and Evaluation
  Checklist"(arXiv 2609.32160), "GLiDE"(arXiv 2611.26509), "Decision Models as
  Rerankers"(arXiv 2611.35121) 등 2026년 하반기에 집중적으로 논문이 나와, 이 영역이 활발한 연구 주제임을
  보여준다.

### Inferences
- "모델 → 러너(Ollaya) → 벤치(JevBench/Ollaya Bench/이 repo)"라는 3층 구조가 자리 잡은 것은 생태계가
  일회성 데모를 넘어 반복 가능한 평가 인프라를 갖췄다는 뜻이고, 이는 신규 엔진이 계속 생기는 것(=개별 엔진의
  수명은 짧을 수 있음)과 생태계 자체의 지속성(=특정 엔진이 사라져도 대체재가 금방 나옴)을 구분해서 읽어야
  한다는 뜻이다. 즉 "이 엔진이 사라지면 어떡하나"보다 "이 러너·벤치 계층이 계속되는가"가 장기 리스크 판단에
  더 중요할 수 있다.
- 독립 리더보드 간 1위가 다른 것은, 가이드에서 "장기 리스크를 낮추려면 저자 발표 수치 하나만 보지 말고 최소
  두 개의 독립 벤치(이 repo 포함)를 교차 확인하라"는 권고로 이어질 수 있다.

### Gaps
- 2026년 말(11~12월) 시점에 새로 등장한 엔진 중 이 README의 2026-12 신규 46종(Decision3 계열, Jeeves-9B,
  Cygnet-12B, Strands 계열 등 다수) 각각이 생태계 담론(블로그·HN·X)에서 얼마나 논의됐는지는 이번 조사에서
  개별 확인하지 못했다 — 이들 다수는 Ollaya 레지스트리 등록 외에 독자적 발표 기사를 찾지 못했다.
- "TypeSafe Jev"의 로드맵(다음 버전 발표 계획)에 대한 공식 자료는 찾지 못했다 — 리더보드 수치와 1.13.0이라는
  버전명만 확인됐다.
