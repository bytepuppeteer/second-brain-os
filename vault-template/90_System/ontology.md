---
type: decision
status: accepted
created: 2026-12-13
description: "볼트의 노트 종류(type), 속성, 관계, 허용값의 정본. 바꿀 때는 version을 올리고 변경 이력에 이유를 적는다."
version: 1.3.0
---

# 온톨로지 v1.2.1

이 파일이 속성 규칙의 **정본**입니다. 템플릿, AI 규칙, 검사 스크립트가 이 파일과 다르면 이 파일이 맞습니다.

## 1. 공통 속성

| 속성 | 필수 | 값 | 용도 |
|---|---|---|---|
| `type` | 필수 | 아래 2절의 값 하나 | 노트 종류. 검색·Bases·AI가 이것으로 찾는다 |
| `created` | 필수 | `YYYY-MM-DD` | 만든 날짜 |
| `description` | 권장 | 한두 문장, 큰따옴표 | AI가 파일을 열지 않고 관련성을 판단하는 요약 |
| `tags` | 권장 | 목록 | **주제**만 (예: `보안/네트워크`, `수학/미적분`). 종류·상태는 태그로 쓰지 않는다 |
| `up` | 선택 | `"[[상위 노트]]"` | 상위 MOC 또는 프로젝트 |
| `source` | 선택 | `- "[[근거 노트]]"` 목록 | 근거가 된 원본·노트 |
| `author` | 선택 | `me` / `ai` / `mixed` | 작성 주체. 없으면 `me`. 저작권 입증용 |

- `00_Inbox`의 노트는 속성 없이 써도 된다. 정리할 때 붙인다.
- 수정일은 적지 않는다. 파일 시스템과 Git 이력이 기록한다(손으로 적는 값은 금방 틀려진다).

## 2. 노트 종류 (type)

| type | 뜻 | 기본 폴더 | 추가 필수 | 템플릿 |
|---|---|---|---|---|
| `source` | 원본·발췌 (강의, 책, 글, 영상) | `10_Sources` | `medium`, `status` | source |
| `note` | 내 말로 쓴 개념·영구 노트 | `20_Notes` | `status` | note |
| `moc` | 주제별 지도 노트 (목차) | `20_Notes` | - | moc |
| `wiki` | AI가 원본을 정리한 페이지 | `30_Wiki` | `kind`, `source`, `author: ai` | wiki |
| `project` | 결과물 프로젝트 허브 (도서, 강의, 이력서, 홈페이지) | `40_Projects/<프로젝트>/` | `status` | project |
| `content` | 결과물 조각 (장, 강의안, 글, 이력서 항목) | `40_Projects/<프로젝트>/` | `up`, `status`, `author` | content |
| `daily` | 일일 기록 | `50_Journal/daily` | - | daily |
| `weekly` | 주간 회고 | `50_Journal/weekly` | - | weekly |
| `decision` | 결정 기록(ADR), 시스템 규칙 문서 | `90_System/decisions` | `status` | decision |
| `prompt` | 다시 쓰는 프롬프트 원본 | `90_System/prompts` | - | - |

종류별 선택 속성: `source`는 `creator`(저자·강사), `url`, 도서는 `title` `published` `coverUrl` `rating` / `project`는 `due` / `content`는 `medium` / `daily`는 습관 체크박스 9개(`english` `math` `writing` `reading` `workout` `breathing` `meditation` `vocalization` `subconscious`) / `decision`은 `door`(`one-way`·`two-way`), `review_by`.

## 3. 허용값 (통제 어휘)

| 속성 | 허용값 |
|---|---|
| `status` (decision 외) | `idea` → `draft` → `active` → `done` → `archived` |
| `status` (content, `medium: post`) | `idea` 개요만 / `draft` 본문 작성 중 / `active` 검토 끝, 발행 대기 / `done` 발행됨 (ADR-0006) |
| `status` (decision) | `proposed` / `accepted` / `superseded` |
| `medium` (source) | `lecture` / `book` / `article` / `video` / `paper` / `web` / `report`(조사 보고서) / `mixed`(출처가 여럿이거나 불명) |
| `medium` (content) | `chapter` / `script` / `post` / `resume` / `page` |
| `author` | `me` / `ai` / `mixed` |
| `kind` (wiki) | `summary`(원본 1개 요약) / `concept`(여러 원본을 합친 개념) / `answer`(저장한 질의 답변) |

## 4. 관계

| 관계 | 방향 | 예 |
|---|---|---|
| `up` | 아래 → 위 (한쪽만 적는다) | content → project, note → moc |
| `source` | 결과 → 근거 | wiki → source, content → note |

역방향(이 프로젝트의 모든 장, 이 원본을 인용한 노트)은 백링크나 Bases로 본다. 손으로 목록을 만들지 않는다.

## 5. 이름 규칙

- 파일 이름 = 노트 제목. 볼트 안에서 겹치지 않게 짓는다. 용어 노트는 `한글명(English)` 형식 (예: `스니핑 공격(Sniffing Attack)`).
- 날짜가 있는 노트: `YYYY-MM-DD` (예: `2026-12-13`), 주간: `YYYY-Www` (예: `2026-W50`).
- 결정 기록: `ADR-0001 제목`.
- 위키 페이지: 요약 `<원본 제목> (요약)`, 개념 `한글명(English)`(이미 다른 노트가 쓰는 이름이면 `<이름> (위키)`), 답변 `<질문 요지> (답변)`. `30_Wiki/index.md`(목차)와 `30_Wiki/log.md`(작업 기록)는 속성 없는 시스템 파일.
- 프로젝트 폴더: `40_Projects/<종류>-<이름>/` (예: `도서-정보보안기사`). 허브 노트 이름은 폴더 이름과 같게.

## 6. 변경 규칙

- 3개월 동안 한 번도 안 쓴 type·속성은 지운다.
- 같은 정보를 두 번 이상 손으로 적게 되면 속성 추가를 검토한다.
- 바꿀 때: `version`을 올리고 아래 이력에 한 줄 적는다.

## 변경 이력
- 1.0.0 (2026-12-13): 최초 작성. 기존 볼트의 `uid`, `updated`는 폐지(이름·Git 이력으로 대체).
- 1.1.0 (2026-12-13): 기존 볼트 이전에 맞춰 type `prompt`, medium `report`·`mixed`, 도서 선택 속성 추가 (ADR-0002).
- 1.2.0 (2026-12-13): LLM Wiki 운영을 위해 wiki 필수 속성 `kind`와 위키 이름 규칙 추가 (ADR-0003).
- 1.2.1 (2026-12-13): weekly 템플릿 추가 (ADR-0004).
- 1.3.0 (2026-12-13): 글(`medium: post`)의 status 단계 뜻 추가 (ADR-0006).
