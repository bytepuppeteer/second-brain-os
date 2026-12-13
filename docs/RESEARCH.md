# 설계 근거 (2026-12-10 기준 조사)

v2 구조를 정할 때 쓴 근거입니다. 링크는 조사 시점에 열어 확인했습니다.

## 1. AGENTS.md는 짧을수록 좋다
- ETH Zurich "Evaluating AGENTS.md" (arXiv 2602.11988, 2026-02, 6월 개정): 지침 파일이 있으면 추론 비용이 평균 20% 이상 늘고, 성공률 변화는 통계적으로 유의하지 않음. 사람이 쓴 파일은 소폭 +, LLM이 생성한 파일은 소폭 −.
  - https://www.infoq.com/news/2026/03/agents-context-file-value-review/
  - https://gethrbr.com/blog/is-agents-md-useful
- 남길 가치가 있는 것은 "저장소만 봐서는 알 수 없는 것": 비표준 테스트 플래그, 생성 디렉터리, 순서가 중요한 배포/마이그레이션 단계, 언어 기본값을 뒤집는 사내 규칙, 실제 보안 제약. 프로젝트 개요·README 반복·페르소나·린터가 강제하는 스타일은 제거.
  - https://airisingtrends.com/agents-md-context-file-what-to-keep/
- 지침 카테고리는 목표·모델에 맞춰 골라 넣는 것이 낫다 (arXiv 2610.21421).

→ v2: AGENTS.md를 규칙 6줄 + 명령 + 함정 + 금지사항으로 축소. 개요·구조 설명·라우팅 표·체크리스트는 스킬로 이동.

## 2. 스킬은 작고 조합 가능하게
- Agent Skills 공개 표준 (agentskills.io/specification): name ≤ 64자(소문자·숫자·하이픈, 연속 하이픈 금지, 폴더명과 동일), description ≤ 1024자, 본문은 활성화 시 전체 로드되므로 < 5000 토큰·< 500줄 권장, 참조 파일은 한 단계 깊이까지.
- 인기 저장소의 공통점 (2026-11 기준):
  - obra/superpowers — 브레인스토밍 → 계획(2~5분 단위 작업) → 실행 → TDD → 리뷰 → 마무리. 스킬이 맥락에 따라 자동 발동.
  - mattpocock/skills — "작고 조합 가능한" 스킬, 사용자 호출형과 모델 호출형 구분.
  - andrej-karpathy-skills — 생각 먼저 / 단순함 우선 / 외과적 변경 / 목표 기반 실행, 단일 파일.
  - anthropics/skills — 공식 예제, SKILL.md + scripts/ + references/ + assets/.
  - huggingface/skills — 같은 SKILL.md를 Claude(플러그인)·Codex(.agents/skills)·Gemini 확장으로 동시 배포.

→ v2: 12개 큰 스킬을 58개 원자 스킬(평균 13줄)로 분해. 팩·프리셋으로 필요한 것만 활성화. 사용자 호출형은 Claude에서 자동 로드 금지.

## 3. 컨텍스트는 유한한 예산
- Anthropic "Effective context engineering for AI agents": 토큰이 늘수록 회상 정확도가 떨어지는 context rot, 필요할 때 가져오는 just-in-time 로딩, 압축·도구 결과 정리·메모리.
  - https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents

→ v2: `wf-handoff`(새 세션 인계), `scout` 서브에이전트(경로만 반환), 셸 출력 압축 도구(RTK) 선택 사항 안내.

## 4. 라우팅
- RouteLLM (lm-sys): 선호 데이터 기반 라우터로 품질을 크게 잃지 않고 비용 절감.
- LiteLLM Auto Router 벤치마크: 21개 과제에서 단일 최상위 모델과 같은 해결 수, 비용 27% 절감.
  - https://docs.litellm.ai/docs/auto_router/benchmarks

→ v2: 에이전트는 티어(LOW/MID/HIGH)만 지정하고 실제 모델은 `agentkit/tiers.json` 한 곳에서 매핑. API를 직접 쓰는 앱이라면 LiteLLM 같은 게이트웨이 라우터를 검토.

## 5. 측정
- 위 연구들의 공통 권고: 실제 과제 10~20개를 지침 있음/없음으로 돌려 성공률과 토큰을 비교.

→ v2: `AGENT_EXPERIMENT=a|b` 태그 + `cost_report.py --by experiment`.

## 6. 보안 (v0.3 점검에서 추가)
- Claude Code MCP: 프로젝트 `.mcp.json`은 실행 전 승인을 요구하고 `${VAR}` 치환을 지원; 외부 콘텐츠를 가져오는 서버는 프롬프트 인젝션 위험이 있으니 신뢰하는 서버만 연결.
  - https://code.claude.com/docs/en/mcp
- Antigravity MCP: `.agents/mcp_config.json`은 변수 치환이 문서화되어 있지 않아 토큰이 평문으로 들어감 → git 제외.
  - https://antigravity.google/docs/mcp
- Codex MCP: `[mcp_servers.<name>]`, 프로젝트 `.codex/config.toml`은 trusted 프로젝트에서만 로드.
  - https://developers.openai.com/codex/mcp
- Claude Code 샌드박스: OS 수준 파일·네트워크 격리, 효과적이려면 둘 다 필요; `sandbox.enabled`.
  - https://code.claude.com/docs/en/sandboxing
- Claude 스킬 `disable-model-invocation: true`는 설명이 컨텍스트에 올라가지 않음 → 사용자 호출형 스킬은 목록 비용 0.
  - https://code.claude.com/docs/en/skills
→ v0.3: 가드레일 파일 보호, 자격 증명 쓰기 차단, 프롬프트·본문 비로그, 보존 기한, MCP 템플릿, CI 드리프트 검사.
