# second-brain-os — AI 에이전트 설정 키트 + 옵시디언 볼트 템플릿 (v0.5.0)

개인 지식 시스템을 위한 두 가지 구성 요소입니다. 필요한 것만 골라 씁니다.
1. **AI 에이전트 설정 키트** (아래 본문): Claude Code · Codex · Antigravity용 규칙·스킬·훅을 한 곳에서 생성
2. **옵시디언 볼트 템플릿** ([`vault-template/`](vault-template/README.md)): 사람의 노트 · AI 위키 · 결과물을 나누고 AI가 경계를 지키게 하는 볼트 뼈대

라이선스: [MIT](LICENSE)

---

**한 곳(`agentkit/`)에 쓰고 세 도구용 설정을 생성합니다.** 상시 지침은 최소로, 도메인 지식은 61개 원자 스킬로 쪼갰고, 프로젝트마다 필요한 팩만 켭니다.
근거: `docs/RESEARCH.md` · 변경 이력: `docs/CHANGELOG.md`

## 빠른 시작
```bash
cp -r second-brain-os/. /path/to/repo/ && cd /path/to/repo && rm -rf vault-template   # 볼트 템플릿은 코드 저장소에 필요 없음
# 1) AGENTS.md의 Commands / Gotchas 채우기 (코드만 봐선 알 수 없는 것만)
python3 tools/agentkit.py build --preset dev     # minimal|general|dev|ai|research|writing|learning|pro|security|media|business|all
python3 tools/selftest.py                        # 75개 자가 테스트 (Python 3.11+)
```
- Claude Code: 작업 폴더 신뢰를 수락해야 훅·상태줄이 동작. Codex: 프로젝트를 trusted로 지정해야 `.codex/` 설정·훅·규칙을 읽음.
- 훅과 도구는 Python 3.9+ 표준 라이브러리만 사용. 훅은 저장소 루트를 `git rev-parse`로 찾으므로 git 저장소 안에서 쓰세요.
- 전역 설정(선택): `templates/user-level/` → `~/.claude`, `~/.codex`, `~/.gemini`. 프로젝트 규칙을 전역에 중복해 넣지 마세요(매 턴 두 번 읽힘).

## 구조
```
AGENTS.md  CLAUDE.md          상시 로드 — 손으로 관리, 짧게
agentkit/                     정본
  skills/<pack>/<skill>/      61개 원자 스킬, 13개 팩
  agents/*.json               6개 에이전트: 티어 + 도구 프로필만 지정
  rules/*.md                  경로 한정 규칙
  tiers.json  packs.json      라우팅 · 프리셋
  policy.json                 가드 정책 (차단 · 확인 · 비밀값)
  pricing.json  active.json   단가표 · 현재 프리셋
tools/
  agentkit.py                 lint · build · check · list · stats
  hooks/  lib/  report/       가드 · 로거 · 상태줄 / 어댑터 · 파서 / 리포트
  selftest.py
.claude/settings.json  .codex/{config.toml,hooks.json,rules/}  .agents/hooks.json     손으로 관리
.claude/{skills,agents,rules}  .codex/agents  .agents/{skills,agents,rules}             생성물 (수정 금지)
.mcp.json.example  .agents/mcp_config.json.example                                      MCP 템플릿
.github/workflows/agent-config.yml                                                     CI: lint · check · selftest
templates/user-level/  templates/web-chat/{core.md,domains/}  docs/
```

## 자주 하는 일
| 하고 싶은 것 | 방법 |
|---|---|
| 팩 바꾸기 | `python3 tools/agentkit.py build --preset research` 또는 `--packs core,pro,audit` |
| 비용 확인 | `python3 tools/agentkit.py stats` |
| 라우팅 변경 | `agentkit/tiers.json` → build |
| 스킬 추가 | `docs/templates/SKILL.template.md` → `agentkit/skills/<pack>/<name>/` → lint · build |
| 차단 규칙 추가 | `agentkit/policy.json` → `python3 tools/selftest.py` |
| 주간 리포트 | `python3 tools/report/cost_report.py --days 7` |
| 로그 보존 기한 | `python3 tools/report/cost_report.py --prune-days 90` (cron 등으로 주기 실행) |
| A/B 실험 | `AGENT_EXPERIMENT=a claude …` / `=b` → `cost_report.py --by experiment` |
| MCP 서버 | `.mcp.json.example` → `.mcp.json` (비밀값은 `${VAR}`), Antigravity는 `.agents/mcp_config.json`(git 제외), Codex는 `config.toml`의 `[mcp_servers]` |
| 도구 전용 파일 | `.claude/skills/<이름>/` 등에 직접 두면 rebuild 때 보존 (manifest) |
| claude.ai에 스킬 업로드 | `agentkit/skills/<pack>/<name>/` 원본을 압축. `.claude/skills` 복사본은 Claude Code 전용 필드가 있어 업로드 오류 |

## 보안 기본값
- **자동**: 읽기·검색·저장소 내 편집·테스트. **확인**: 패키지 설치, push, 네트워크, docker, 가드레일 파일 편집. **차단**: 비밀 파일, 파괴적 명령, 파일에 자격 증명 쓰기.
- 에이전트는 자기 가드(설정·훅·정책·MCP·CI 파일)를 사람 승인 없이 바꿀 수 없습니다.
- 로그에는 프롬프트 원문과 파일 본문이 남지 않습니다(`AGENT_LOG_PROMPTS=1`로 프롬프트만 선택 저장). `logs/`는 git 제외.
- MCP 서버는 서드파티 코드입니다: 신뢰할 수 있는 것만, 버전 고정, 토큰은 환경 변수로.
- 사용자 템플릿은 Claude Code OS 샌드박스(`sandbox.enabled`)를 켭니다(Linux/WSL은 bubblewrap·socat 필요).

## 업데이트 절차
1. 새 버전 템플릿에서 `tools/`, `agentkit/policy.json`, 필요한 `agentkit/skills/<pack>`만 덮어쓰기 (내가 고친 스킬·티어·AGENTS.md는 유지).
2. `python3 tools/agentkit.py lint && python3 tools/agentkit.py build && python3 tools/selftest.py`
3. `docs/CHANGELOG.md`의 해당 버전 항목 확인, 커밋은 설정 변경만 따로.
4. 도구 업데이트 후에는 모델명(`/model`)과 설정 키 변경을 확인 (`tiers.json`만 고치면 전 에이전트 반영).

## Windows
`python3` 대신 `py`/`python`일 수 있고, Codex·Antigravity 훅의 `$(git rev-parse …)`는 bash 문법입니다. Git Bash/WSL에서 쓰거나 훅 명령을 환경에 맞게 바꾸세요.
