# 모델 라우팅

원칙: **가장 싼 티어로 시작하되, 실패 비용이 큰 일은 처음부터 강한 티어로.** 재작업 한 번이 단가 차이보다 비쌉니다.

## 한 곳에서 바꾸기
에이전트(`agentkit/agents/*.json`)는 티어 이름만 가집니다. 실제 모델·강도는 `agentkit/tiers.json`에서 매핑하고
`python3 tools/agentkit.py build`로 세 도구에 반영합니다.

| 티어 | Claude Code | Codex | Antigravity | 에이전트 | 작업 |
|---|---|---|---|---|---|
| LOW | `haiku` · low | effort low | `flash` | scout, fast-worker | 검색, 포맷, 대량 기계적 수정, 로그 분류 |
| MID | `sonnet` · medium | effort medium | `flash` | researcher | 일반 구현, 초안, 자료 수집 |
| HIGH | `opus` · high | effort high | `pro` | planner, reviewer, verifier | 설계, 보안, 전문 영역, 난해한 버그, 최종 검증 |

메인 세션: Claude `opusplan`(계획 Opus → 실행 Sonnet), Codex `plan_mode_reasoning_effort = "high"` + 기본 medium.

## 승급·강등
- 같은 단계 2회 실패 → 한 티어 올림. 남은 일이 기계적 → 서브에이전트로 내림.
- 리포트의 "라우팅 제안"이 근거: 작은 일에 쓴 HIGH, 실패가 잦은 LOW/MID.

## 비용 습관
1. 상시 로드 파일을 짧게 (`python3 tools/agentkit.py stats`로 확인).
2. 프로젝트에 맞는 프리셋만 활성화 (스킬 목록도 매 세션 비용).
3. 세션 중 지침 파일 수정·모델 전환 금지 → 프롬프트 캐시 유지.
4. 큰 출력은 경로+요약만. 셸 출력이 많다면 RTK 같은 출력 압축 훅을 검토 (Bash 도구 출력에만 적용됨).
5. 작업이 바뀌면 `wf-handoff` → 새 세션.
