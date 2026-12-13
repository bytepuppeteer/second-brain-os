#!/usr/bin/env python3
"""Numbers for one ISO week, printed as Markdown for /weekly-review (ADR-0004).

    python weekly_stats.py [--week 2026-W50] [--vault PATH]

Sections: daily notes, habits (every true/false property in daily notes), wiki activity (30_Wiki/log.md),
commits (git log), AI usage (90_System/logs/events.jsonl and usage.jsonl, written by the logging hooks).
Python 3.9+, standard library only. Reads only; writes nothing.
"""
from __future__ import annotations

import argparse
import collections
import datetime as dt
import json
import os
import re
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # no __pycache__ inside the vault
sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_vault import frontmatter  # noqa: E402  (same folder)

WIKI_LOG = re.compile(r"^## \[(\d{4}-\d{2}-\d{2})\] (\w+)(?: \| (.*))?")
COMMIT = re.compile(r"^(\w+)(?:\(([^)]+)\))?!?:")


def week_range(label: str | None) -> tuple[str, dt.date, dt.date]:
    if label:
        m = re.fullmatch(r"(\d{4})-W(\d{2})", label)
        if not m:
            raise SystemExit(f"--week must look like 2026-W50, got {label!r}")
        monday = dt.date.fromisocalendar(int(m.group(1)), int(m.group(2)), 1)
    else:
        today = dt.date.today()
        monday = today - dt.timedelta(days=today.weekday())
    y, w, _ = monday.isocalendar()
    return f"{y}-W{w:02d}", monday, monday + dt.timedelta(days=6)


def in_week(day: str, start: dt.date, end: dt.date) -> bool:
    try:
        return start <= dt.date.fromisoformat(day[:10]) <= end
    except ValueError:
        return False


def iter_jsonl(path: Path):
    if not path.exists():
        return
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            try:
                yield json.loads(line)
            except json.JSONDecodeError:
                continue


def daily_and_habits(vault: Path, start, end) -> list[str]:
    folder = vault / "50_Journal" / "daily"
    notes = sorted(p for p in folder.glob("*.md") if in_week(p.stem, start, end)) if folder.exists() else []
    days = sorted({p.stem[:10] for p in notes})
    out = ["## 일일 노트", f"- {len(days)}/7일 작성: " + (", ".join(days) if days else "없음"), "", "## 습관"]
    done, seen = collections.Counter(), collections.Counter()
    for p in notes:
        for key, val in (frontmatter(p.read_text(encoding="utf-8", errors="replace")) or {}).items():
            if val.lower() in ("true", "false"):
                seen[key] += 1
                done[key] += val.lower() == "true"
    if seen:
        out += ["| 습관 | 달성 | 기록한 노트 |", "|---|---|---|"]
        out += [f"| {k} | {done[k]} | {seen[k]} |" for k in sorted(seen, key=lambda k: (-done[k], k))]
    else:
        out.append("- 습관 체크 기록 없음")
    return out


def wiki(vault: Path, start, end) -> list[str]:
    log = vault / "30_Wiki" / "log.md"
    rows = []
    if log.exists():
        for line in log.read_text(encoding="utf-8").splitlines():
            m = WIKI_LOG.match(line)
            if m and in_week(m.group(1), start, end):
                rows.append((m.group(2), (m.group(3) or "").strip()))
    pages = {k: len(list((vault / "30_Wiki" / k).glob("*.md"))) for k in ("concepts", "summaries", "answers")}
    kinds = collections.Counter(k for k, _ in rows)
    out = ["## 학습·위키", "- 이번 주 작업: " + (", ".join(f"{k} {n}" for k, n in sorted(kinds.items())) or "없음"),
           f"- 전체 페이지: 개념 {pages['concepts']} · 요약 {pages['summaries']} · 답변 {pages['answers']}"]
    out += [f"  - {k}: {t}" for k, t in rows if t]
    return out


def commits(vault: Path, start, end) -> list[str]:
    try:
        res = subprocess.run(["git", "-C", str(vault), "log", f"--since={start} 00:00", f"--until={end} 23:59:59",
                              "--format=%s"], capture_output=True, text=True, encoding="utf-8", check=True)
    except (OSError, subprocess.CalledProcessError) as exc:
        return ["## 커밋", f"- git log 실패: {exc}"]
    subjects = [s for s in res.stdout.splitlines() if s.strip()]
    by_type = collections.defaultdict(list)
    for s in subjects:
        m = COMMIT.match(s)
        by_type[m.group(1) if m else "other"].append(s)
    out = ["## 커밋", f"- {len(subjects)}개"]
    for t in sorted(by_type):
        out.append(f"- {t} ({len(by_type[t])})")
        out += [f"  - {s}" for s in by_type[t]]
    return out


def ai_usage(vault: Path, start, end) -> list[str]:
    logs = vault / os.environ.get("AGENT_LOG_DIR", "90_System/logs")
    events = [e for e in iter_jsonl(logs / "events.jsonl") if in_week(e.get("ts", ""), start, end)]
    usage = [u for u in iter_jsonl(logs / "usage.jsonl") if in_week(u.get("ts", ""), start, end)]
    out = ["## AI 사용량"]
    if not events and not usage:
        return out + [f"- 로그 없음 ({logs.relative_to(vault) if logs.is_relative_to(vault) else logs}). "
                      "훅 설정 뒤 brain에서 Claude Code로 작업하면 생깁니다."]
    ev = collections.Counter(e.get("event") for e in events)
    tools = collections.Counter(e.get("tool_name") for e in events if e.get("event") == "PostToolUse" and e.get("tool_name"))
    out += [f"- 세션 {len({e.get('session') for e in events if e.get('session')})} · 요청 {ev['UserPromptSubmit']} · "
            f"도구 실행 {ev['PostToolUse']} · 실패 {ev['PostToolUseFailure']}",
            "- 많이 쓴 도구: " + (", ".join(f"{t} {n}" for t, n in tools.most_common(5)) or "없음")]
    tok: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    for u in usage:
        for k in ("input", "output", "cache_read", "cache_write"):
            tok[u.get("model") or "unknown"][k] += int(u.get(k) or 0)
    if tok:
        out += ["", "| 모델 | 입력 | 출력 | 캐시 읽기 | 캐시 쓰기 |", "|---|---|---|---|---|"]
        out += [f"| {m} | {c['input']:,} | {c['output']:,} | {c['cache_read']:,} | {c['cache_write']:,} |"
                for m, c in sorted(tok.items())]
    return out


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--week")
    ap.add_argument("--vault", type=Path, default=Path(__file__).resolve().parents[2])
    a = ap.parse_args()
    label, start, end = week_range(a.week)
    lines = [f"# {label} ({start} ~ {end})", ""]
    for section in (daily_and_habits, wiki, commits, ai_usage):
        lines += section(a.vault, start, end) + [""]
    print("\n".join(lines).rstrip())
    return 0


if __name__ == "__main__":
    sys.exit(main())
