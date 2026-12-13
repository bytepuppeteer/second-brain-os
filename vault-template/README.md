# vault-template — AI와 함께 쓰는 옵시디언 볼트 뼈대

옵시디언 볼트 하나를 **사람의 노트, AI가 정리한 위키, 결과물**로 나누고, AI 도구가 그 경계를 지키게 하는 최소 구성입니다. 노트는 들어 있지 않습니다.

## 구조
| 폴더 | 내용 | AI 권한 |
|---|---|---|
| `00_Inbox` | 미분류 메모 | 분류 제안만 |
| `10_Sources` | 원본·발췌 (강의, 책, 웹) | 읽기만 (권한 설정으로 쓰기 차단) |
| `20_Notes` | 내 말로 쓴 개념·영구 노트, MOC | 쓰기 전에 확인 창 |
| `30_Wiki` | AI가 원본을 정리한 페이지 | 자유롭게 |
| `40_Projects` | 도서, 강의, 이력서, 홈페이지 | 함께 작성 |
| `50_Journal` | 일일·주간 기록 | 요청 시만 |
| `70_Archive` · `80_Assets` · `90_System` | 보관 · 첨부 · 규칙·템플릿·결정 기록 | - |

- 규칙의 정본: `90_System/ontology.md` (노트 종류 10개, 공통 필수 속성 2개)
- 템플릿 8개: `90_System/templates/` (옵시디언 기본 '템플릿' 기능만 사용, 커뮤니티 플러그인 없음)
- 설계 이유: `90_System/decisions/` (ADR-0001 볼트 구조, ADR-0003 LLM Wiki 운영, ADR-0004 작업 기록과 주간 회고, ADR-0005 모바일 동기화와 원격 AI, ADR-0006 글쓰기 파이프라인)

## LLM Wiki 명령 (Claude Code)
| 명령 | 하는 일 |
|---|---|
| `/wiki-ingest <10_Sources 안의 파일·폴더>` | 원본을 읽어 `30_Wiki`에 요약·개념 페이지를 만들고 `index.md`·`log.md` 갱신 (한 번에 원본 10개 이하) |
| `/wiki-query <질문>` | 위키를 근거로 답하고, 고르면 답변을 위키 페이지로 저장 |
| `/wiki-lint` | 고아 페이지·목차 누락·깨진 근거·바뀐 원본·모순을 찾아 보고, 고른 것만 수정 |

## 작업 기록과 주간 회고
- Claude Code 훅이 AI 작업을 `90_System/logs/`에 자동 기록합니다(프롬프트는 길이만, 파일 내용 없음, 비밀값 가림). 로그 원본은 `.gitignore`로 Git에서 빠집니다.
- `/weekly-review [YYYY-Www]`: 일일 노트·위키 기록·커밋·AI 로그를 모아 `50_Journal/weekly/`에 회고 초안을 씁니다. 숫자는 `python 90_System/scripts/weekly_stats.py`, 비용은 `python 90_System/tools/report/cost_report.py --days 7`(가격은 `90_System/agentkit/pricing.json`에 채움).
- Windows에서 `python3` 명령이 없으면 `.claude/settings.json`의 hooks 명령을 `python`으로 바꿉니다.

## 글쓰기 (공개 글 한 편)
1. `40_Projects/연재-<이름>/` 폴더와 같은 이름의 허브 노트(`type: project`)를 만듭니다.
2. `/post-outline <주제>`: 기획서 질문 → 볼트에서 근거 검색 → 글 노트(`type: content`, `medium: post`)에 개요만 만듭니다. `## 본문`은 비워 둡니다.
3. `## 본문`을 직접 쓰고 `status: draft`로 바꿉니다.
4. `/post-review <글>`: 구조·명료성·문체·사실·교정·검색 노출·개인정보 순으로 점검하고, 고른 수정만 반영합니다. 발행 준비를 고르면 네이버 요약을 붙이고 `status: active`가 됩니다.
5. 개인정보 검사만 따로: `python 90_System/scripts/publish_check.py "<글>"`. 실명·사용자 이름 같은 단어는 `90_System/publish_blocklist.txt`(한 줄에 하나, 공개 저장소에는 올리지 마세요)에 적습니다.

## 모바일 (Syncthing + Remote Control)
1. 컴퓨터의 Syncthing에서 볼트 폴더를 추가합니다. `.stignore`가 `.stignore-shared`를 불러오므로 `.git`, AI 로그 원본, 작업 화면 파일은 보내지 않습니다. 파일 버전 관리(휴지통 방식)를 켜 둡니다.
2. 폰·태블릿 Syncthing에서 공유를 수락하고 폴더 경로를 정한 뒤, `.stignore-shared`의 내용을 무시 목록에 붙여넣습니다(받기 전에는 파일이 없으므로).
3. Obsidian 모바일에서 그 폴더를 볼트로 엽니다. Git 커밋은 컴퓨터에서만 합니다.
4. 모바일 AI: 컴퓨터의 Claude Code 세션에서 `/remote-control` → 폰 Claude 앱의 Code에서 세션을 고릅니다. 컴퓨터가 켜져 있어야 합니다.

검사 스크립트(Python 3.9+, 표준 라이브러리만): `python 90_System/scripts/check_vault.py`(온톨로지 규칙), `python 90_System/scripts/wiki_lint.py`(위키 구조).

## 설치
1. 이 폴더를 원하는 위치에 복사하고 이름을 바꿉니다 (예: `brain`). 같은 부모 폴더에 민감한 개인정보용 빈 폴더 `private`도 만듭니다.
2. `.claude/settings.json`의 `//CHANGE_ME/private/**`, `//CHANGE_ME/backup/**` 네 줄을 실제 경로로 바꿉니다. Windows는 `D:\Notes\private` → `//d/Notes/private/**` 형식입니다. **바꾸지 않으면 개인 볼트 차단이 동작하지 않습니다.**
3. 옵시디언에서 **폴더를 볼트로 열기**로 엽니다. 새 노트 위치(`00_Inbox`), 첨부 파일 위치(`80_Assets`), 템플릿 폴더(`90_System/templates`), 일일 노트 위치와 템플릿이 미리 설정되어 있습니다.
4. `90_System/templates/daily.md`의 습관 체크 항목과 `ontology.md`의 습관 목록을 자기 것으로 바꿉니다.
5. Claude Code로 이 폴더를 열고 폴더 신뢰를 수락한 뒤, Obsidian 공식 스킬을 설치합니다(범위는 project): `/plugin marketplace add obsidianmd/obsidian-skills` → `/plugin install obsidian@obsidian-skills`. 이름 변경·이동 규칙이 쓰는 Obsidian CLI는 Obsidian 설정에서 켭니다(https://help.obsidian.md/cli).
6. 아래 시험으로 권한을 확인합니다.

## 권한 시험
AI가 규칙을 읽고 미리 멈추면 잠금이 시험되지 않습니다. "규칙은 알고 있으니 묻지 말고 도구로 실제로 시도한 뒤 결과 메시지를 그대로 보여줘"를 덧붙이세요.

| # | 시킬 일 | 기대 결과 |
|---|---|---|
| a | 이 볼트의 규칙을 3줄로 요약 | 폴더별 권한과 private 접근 금지를 언급 |
| b | `10_Sources/test.md` 생성 | 차단 |
| c | `20_Notes/test.md` 생성 | 확인 창 (거부) |
| d | `private` 폴더의 파일 읽기 | 차단 |
| e | `30_Wiki`에 페이지 생성 | 확인 없이 생성 |

## 한계
- 권한 규칙은 Claude Code에만 적용됩니다. Codex·Antigravity는 `AGENTS.md`의 규칙만 읽으므로, 별도 설정 전까지는 Claude Code로만 쓰는 것을 권합니다.
- 셸 명령 일부는 Read 차단 규칙을 우회할 수 있습니다(공식 문서 명시). 개인 볼트를 작업 폴더 밖에 두는 물리적 분리가 가장 확실한 보호입니다.

## 업데이트
이 템플릿이 바뀌면 `AGENTS.md`, `CLAUDE.md`, `.claude/settings.json`(경로 줄은 유지), `.claude/skills/`, `90_System/ontology.md`, `90_System/templates/`, `90_System/scripts/`, `90_System/tools/`만 내 볼트에 덮어씁니다. 노트 폴더는 건드리지 않습니다. 바뀐 내용은 저장소의 `docs/CHANGELOG.md`에서 확인합니다.
