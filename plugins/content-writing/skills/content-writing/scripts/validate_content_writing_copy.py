#!/usr/bin/env python3
"""Validate a content-writing Markdown draft against the editorial quality gates.

Standard library only, matching the other scripts in this repository.

Usage::

    python3 scripts/validate_content_flow_copy.py DRAFT.md
    python3 scripts/validate_content_flow_copy.py DRAFT.md --strict
    python3 scripts/validate_content_flow_copy.py DRAFT.md --format json

Exit status is ``1`` when at least one ``error`` finding exists, ``0``
otherwise (warnings only, or clean). Parsing is line-based: fenced code blocks
are recognised with CommonMark fence rules and their contents are excluded from
every prose rule, headings are recognised as ATX headings (``# `` ..
``###### ``), and a fence left open at end of file is reported rather than
silently swallowing the rest of the document.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

EM_DASH = "—"

MIN_HEADING_PROSE_WORDS = 80

HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
FENCE_RE = re.compile(r"^\s*(`{3,}|~{3,})")
LIST_ITEM_RE = re.compile(r"^(?:[-*+]|\d+[.)])\s+")

# A table of contents is utility chrome, not prose. It only counts as such when
# the draft marks it explicitly, either as a block or as a heading.
TOC_NAME = r"(?:daftar isi|table of contents|toc)"
TOC_MARKER_RE = re.compile(
    rf"^(?:<!--\s*(?:toc|utility)[^>]*-->|\*\*{TOC_NAME}\*\*|{TOC_NAME})\s*:?\s*$",
    re.IGNORECASE,
)
TOC_HEADING_RE = re.compile(rf"^{TOC_NAME}\s*:?\s*$", re.IGNORECASE)

# A Markdown table row is structured data, not prose. It does not satisfy the
# per-section prose floor, though numbers inside it are still checked.
TABLE_ROW_RE = re.compile(r"^\|.*\|?\s*$")

GENERIC_CTA_PHRASES = (
    "klik di sini",
    "klik disini",
    "pelajari lebih lanjut",
    "hubungi kami",
    "baca selengkapnya",
    "baca lebih lanjut",
)

# A concrete CTA names a real destination. A bare calendar year is not a
# destination, so plain digit runs are checked against this before counting.
CONCRETE_CTA_RE = re.compile(r"https?://|www\.|wa\.me|Rp\s?\d", re.IGNORECASE)
BARE_YEAR_RE = re.compile(r"^(?:19|20)\d{2}$")
DIGIT_RUN_RE = re.compile(r"(?<!\w)\d{3,}(?!\w)")

PERCENT_RE = re.compile(
    r"(?<!\w)\d+(?:[.,]\d+)?\s*(?:%|persen|percent)(?!\w)", re.IGNORECASE
)
LARGE_NUMBER_RE = re.compile(
    r"(?<!\w)(?:\d{1,3}(?:[.,]\d{3})+|\d{4,})(?!\w)"
    r"|(?<!\w)\d+(?:[.,]\d+)?\s*(?:ribu|juta|miliar|milyar|triliun)(?!\w)",
    re.IGNORECASE,
)
# Only hard citation markers suppress the numeric-claim advisory. Vaguer words
# such as "menurut", "berdasarkan", "sumber", and "data" deliberately do not:
# they are exactly the unattributed phrasing the rule exists to surface.
SOURCE_MARKER_RE = re.compile(r"https?://|www\.|\[\d+\]|\[\^\d+\]")

MESSAGE_BRIEF_HEADING_RE = re.compile(r"^\s*#{2,6}\s*message brief\b", re.IGNORECASE)

# Every spelling in use across the skill and the reference must be accepted, so
# an author following the documented template is never failed by the gate.
MESSAGE_BRIEF_REQUIRED = (
    ("Reader:", (r"reader",)),
    ("Desired result:", (r"desired result",)),
    (
        "Main obstacle or objection:",
        (r"main obstacle(?:\s+or\s+objection)?", r"primary objection", r"objection"),
    ),
    ("Available proof:", (r"available proof",)),
    ("Honest next action:", (r"honest next action",)),
)
MESSAGE_BRIEF_OPTIONAL = (("Immediate problem:", (r"immediate problem",)),)


def _compile_brief_label(aliases: tuple[str, ...]) -> re.Pattern[str]:
    joined = "|".join(aliases)
    return re.compile(
        rf"^\s*(?:[-*+]\s*)?\*{{0,2}}(?:{joined})\*{{0,2}}\s*:", re.IGNORECASE
    )


MESSAGE_BRIEF_FIELDS = tuple(
    (name, _compile_brief_label(aliases))
    for name, aliases in MESSAGE_BRIEF_REQUIRED + MESSAGE_BRIEF_OPTIONAL
)
MESSAGE_BRIEF_REQUIRED_PATTERNS = tuple(
    (name, _compile_brief_label(aliases)) for name, aliases in MESSAGE_BRIEF_REQUIRED
)
MESSAGE_BRIEF_REQUIRED_NAMES = tuple(name for name, _ in MESSAGE_BRIEF_REQUIRED)

# A quoted monthly series that ends well before the document's own declared
# collection date is stale data restated as current. A period only counts as
# series evidence when a value is attached to it, either as a parenthesised
# figure or a labelled metric, so page ranges and bare years are left alone.
ISO_DATE_RE = re.compile(r"\b(20\d{2})-(\d{2})-(\d{2})\b")

INDONESIAN_MONTHS = {
    "januari": 1,
    "februari": 2,
    "maret": 3,
    "april": 4,
    "mei": 5,
    "juni": 6,
    "juli": 7,
    "agustus": 8,
    "september": 9,
    "oktober": 10,
    "november": 11,
    "desember": 12,
}
# Only a *declared* collection date anchors the comparison. Any other date in
# the prose (a roadmap release, a contract expiry) is a different thing and must
# not become the reference point, which is why the label is required rather than
# any ISO-shaped string. Both write-ups in use are accepted: the ISO form and the
# Indonesian long form the repository's own briefs use.
COLLECTION_DATE_LABEL = r"(?:tanggal pengambilan data|collection date|data collected|data diambil|tanggal data)"
COLLECTION_DATE_RE = re.compile(
    rf"{COLLECTION_DATE_LABEL}[^:\n]*:\s*\**\s*(20\d{{2}})-(\d{{2}})-(\d{{2}})",
    re.IGNORECASE,
)
COLLECTION_DATE_LONG_RE = re.compile(
    rf"{COLLECTION_DATE_LABEL}[^:\n]*:\s*\**\s*(\d{{1,2}})\s+"
    rf"({'|'.join(INDONESIAN_MONTHS)})\s+(20\d{{2}})",
    re.IGNORECASE,
)
STALE_SERIES_MONTHS = 6

# A period only proves a series when a measured value is bound to it by an
# explicit delimiter. Guessing from proximity misfires on ranges and bare lists
# ("202501-202503", "lihat 202501 dan 202503"), so each accepted shape is spelled
# out: a value with the period in parentheses, a period labelled with a value, or
# a table row pairing the two. Each shape accepts `YYYYMM` or `YYYY-MM`, optional
# emphasis markers, and either order of period and value, because those are all
# ordinary ways a real audit writes the same row.
# The day-of-month assertion is what keeps a full ISO date (2026-08-01) from
# parsing as "period 2026-08, value 01": a bare `YYYY-MM` period is fine, but a
# `YYYY-MM-DD` date is a date. Without it, any recent ISO date in the document
# wins the newest-period comparison and masks a genuinely stale series.
_PERIOD = r"(20\d{2})(?:-?(0[1-9]|1[0-2])(?!-\d{2}))"
_BOLD = r"\*{0,2}"
_VALUE = r"\d[\d.,]*"
# A value must not itself be a period, or a range like 202501-202503 would read
# as "period 202501, value 202503".
_VALUE_NOT_PERIOD = rf"(?!{_PERIOD}\b){_VALUE}"

SERIES_SHAPES = (
    # 6600 (202408)  |  2900 (2025-09)  |  (202509) 2900
    re.compile(rf"{_VALUE}\s*\(\s*{_BOLD}{_PERIOD}{_BOLD}\s*\)"),
    re.compile(rf"\(\s*{_BOLD}{_PERIOD}{_BOLD}\s*\)\s*{_VALUE}"),
    # 202408: 6600  |  2025-09: 2900  |  202509 - 2900
    re.compile(rf"{_BOLD}{_PERIOD}{_BOLD}\s*[:=–-]\s*{_VALUE_NOT_PERIOD}"),
    # | 202408 | 6600 |   and the reversed column order
    re.compile(
        rf"\|\s*{_BOLD}{_PERIOD}{_BOLD}\s*\|\s*{_BOLD}{_VALUE_NOT_PERIOD}{_BOLD}\s*\|"
    ),
    re.compile(
        rf"\|\s*{_BOLD}{_VALUE_NOT_PERIOD}{_BOLD}\s*\|\s*{_BOLD}{_PERIOD}{_BOLD}\s*\|"
    ),
)


@dataclass
class Finding:
    """A single validator finding.

    ``line`` is the 1-based source line the finding points at, or ``None`` when
    the finding is about the document as a whole.
    """

    rule_id: str
    severity: str
    message: str
    line: int | None
    path: str


@dataclass
class _Heading:
    index: int  # 0-based index into the line list
    level: int
    text: str

    @property
    def line(self) -> int:
        return self.index + 1


def _scan_fences(lines: list[str]) -> tuple[list[bool], int | None]:
    """Mark code lines using CommonMark fence rules.

    Returns ``(mask, open_line)`` where ``mask[i]`` is true for a fence delimiter
    or any line inside a fence, and ``open_line`` is the 1-based line of a fence
    still open at end of file (``None`` when every fence closed). A closing fence
    must repeat the opening character, be at least as long, and carry nothing
    else on the line, so a fence inside a snippet cannot close its container.
    """
    mask = [False] * len(lines)
    fence_char: str | None = None
    fence_len = 0
    open_line: int | None = None
    for index, raw in enumerate(lines):
        match = FENCE_RE.match(raw)
        if fence_char is None:
            if match:
                run = match.group(1)
                fence_char = run[0]
                fence_len = len(run)
                open_line = index + 1
                mask[index] = True
            continue
        mask[index] = True
        if match:
            run = match.group(1)
            if run[0] == fence_char and len(run) >= fence_len and raw.strip() == run:
                fence_char = None
                fence_len = 0
                open_line = None
    return mask, open_line


def _parse_headings(lines: list[str], mask: list[bool]) -> list[_Heading]:
    """Collect ATX headings, ignoring fenced code."""
    headings: list[_Heading] = []
    for index, raw in enumerate(lines):
        if mask[index]:
            continue
        match = HEADING_RE.match(raw)
        if match:
            headings.append(
                _Heading(
                    index=index, level=len(match.group(1)), text=match.group(2).strip()
                )
            )
    return headings


def _count_prose_words(body: list[str], mask: list[bool]) -> int:
    """Count prose words in a heading's body.

    Excludes code, heading text, tables, and TOC chrome, none of which is prose.
    """
    total = 0
    in_toc = False
    for raw, is_code in zip(body, mask):
        if is_code:
            in_toc = False
            continue
        stripped = raw.strip()
        if not stripped:
            continue
        heading_match = HEADING_RE.match(raw)
        if heading_match:
            in_toc = bool(TOC_HEADING_RE.match(heading_match.group(2).strip()))
            continue
        if TOC_MARKER_RE.match(stripped):
            in_toc = True
            continue
        if in_toc:
            if LIST_ITEM_RE.match(stripped) or TABLE_ROW_RE.match(stripped):
                continue
            in_toc = False
        if TABLE_ROW_RE.match(stripped):
            continue
        total += len(stripped.split())
    return total


def _find_numeric_claims(text: str) -> list[str]:
    """Return numeric claim tokens found in a line of prose."""
    claims: list[str] = [match.group(0) for match in PERCENT_RE.finditer(text)]
    for match in LARGE_NUMBER_RE.finditer(text):
        token = match.group(0).strip()
        digits = re.sub(r"\D", "", token)
        if (
            len(digits) == 4
            and digits.startswith(("19", "20"))
            and not re.search(r"[.,]", token)
        ):
            # A bare calendar year is context, not a measured claim.
            continue
        claims.append(token)
    return claims


def _has_concrete_cta(text: str) -> bool:
    """True when the text names a real destination rather than a bare year."""
    if CONCRETE_CTA_RE.search(text):
        return True
    return any(
        not BARE_YEAR_RE.match(match.group(0)) for match in DIGIT_RUN_RE.finditer(text)
    )


def _paragraphs(lines: list[str], mask: list[bool]) -> list[tuple[int, list[str]]]:
    """Group consecutive prose lines into (1-based start line, lines) pairs."""
    paragraphs: list[tuple[int, list[str]]] = []
    current: list[str] = []
    start = 0
    for index, raw in enumerate(lines):
        if mask[index]:
            if current:
                paragraphs.append((start, current))
                current = []
            continue
        stripped = raw.strip()
        if not stripped or HEADING_RE.match(raw):
            if current:
                paragraphs.append((start, current))
                current = []
            continue
        if not current:
            start = index + 1
        current.append(raw)
    if current:
        paragraphs.append((start, current))
    return paragraphs


def _check_unclosed_fence(
    open_line: int | None, path: str, findings: list[Finding]
) -> None:
    if open_line is None:
        return
    # A fence left open swallows the rest of the document, so every structural
    # rule below is inspecting a truncated view. That is blocking, not advisory.
    # The line is taken from the fence scan itself rather than recomputed, so a
    # fence-shaped line inside a snippet cannot misplace the report.
    findings.append(
        Finding(
            rule_id="fence-unclosed",
            severity="error",
            message=(
                "A code fence is never closed. Everything after it is read as code, so "
                "heading, hierarchy, and prose rules cannot see the rest of the document."
            ),
            line=open_line,
            path=path,
        )
    )


def _check_em_dash(
    lines: list[str], mask: list[bool], path: str, findings: list[Finding]
) -> None:
    for index, raw in enumerate(lines):
        if mask[index]:
            # Fenced content is code, and scripts/strip_em_dash.py deliberately
            # leaves it untouched. Flagging it here would demand a fix the
            # prescribed remedy cannot make.
            continue
        if EM_DASH in raw:
            findings.append(
                Finding(
                    rule_id="no-em-dash",
                    severity="error",
                    message="Em dash (U+2014) is banned in article prose; rewrite the sentence or use a colon.",
                    line=index + 1,
                    path=path,
                )
            )


def _check_single_h1(
    headings: list[_Heading], path: str, findings: list[Finding]
) -> None:
    h1s = [heading for heading in headings if heading.level == 1]
    if not h1s:
        findings.append(
            Finding(
                rule_id="single-h1",
                severity="error",
                message="No level-1 heading found; the draft needs exactly one `# ` title.",
                line=1,
                path=path,
            )
        )
        return
    for heading in h1s[1:]:
        findings.append(
            Finding(
                rule_id="single-h1",
                severity="error",
                message=f"Second level-1 heading {heading.text!r}; a draft may have exactly one `# ` title.",
                line=heading.line,
                path=path,
            )
        )


def _check_heading_prose_minimum(
    lines: list[str],
    mask: list[bool],
    headings: list[_Heading],
    path: str,
    findings: list[Finding],
) -> None:
    for position, heading in enumerate(headings):
        if heading.level not in (2, 3):
            continue
        if MESSAGE_BRIEF_HEADING_RE.match(f"{'#' * heading.level} {heading.text}"):
            # The message brief is utility content, not reader-facing prose: it is
            # label/value pairs by design and cannot reach the 80-word floor. The
            # message-plan rule owns this block instead.
            continue
        if TOC_HEADING_RE.match(heading.text):
            # A table of contents is site chrome the frontend may regenerate. Its
            # entries are links, not prose, so the floor does not apply to it.
            continue
        # Measure the heading's whole section: every line up to the next heading of
        # the same or a higher level. Measuring only as far as the first child
        # heading would fail every container section, including the FAQ shape this
        # repository recommends (one H3 per question), because a section intro is
        # legitimately shorter than the floor. Each child heading is then measured
        # on its own section in turn, so the floor still binds on every leaf.
        end = len(lines)
        for following in headings[position + 1 :]:
            if following.level <= heading.level:
                end = following.index
                break
        words = _count_prose_words(
            lines[heading.index + 1 : end], mask[heading.index + 1 : end]
        )
        if words < MIN_HEADING_PROSE_WORDS:
            findings.append(
                Finding(
                    rule_id="heading-prose-minimum",
                    severity="error",
                    message=(
                        f"Heading {heading.text!r} is followed by {words} prose words before the next "
                        f"heading at the same level; substantive sections need at least {MIN_HEADING_PROSE_WORDS}, "
                        "counting any sub-section prose. Tables, headings, and TOC entries do not count."
                    ),
                    line=heading.line,
                    path=path,
                )
            )


def _check_heading_hierarchy(
    headings: list[_Heading], path: str, findings: list[Finding]
) -> None:
    seen_levels: set[int] = set()
    previous_level: int | None = None
    for heading in headings:
        if MESSAGE_BRIEF_HEADING_RE.match(f"{'#' * heading.level} {heading.text}"):
            # The message brief is utility chrome, not reader-facing prose: it sits at
            # H3 directly under the draft's H1 by design. Skip it so an embedded brief
            # does not trip the parent/jump checks (prose-minimum already exempts it).
            continue
        level = heading.level
        if previous_level is not None and level > 1:
            if level > previous_level + 1:
                findings.append(
                    Finding(
                        rule_id="heading-hierarchy",
                        severity="error",
                        message=(
                            f"Heading {heading.text!r} jumps from H{previous_level} to H{level}; "
                            "close the level gap."
                        ),
                        line=heading.line,
                        path=path,
                    )
                )
            elif level > 1 and (level - 1) not in seen_levels:
                findings.append(
                    Finding(
                        rule_id="heading-hierarchy",
                        severity="error",
                        message=(
                            f"Heading {heading.text!r} is H{level} but no H{level - 1} parent "
                            "appears before it."
                        ),
                        line=heading.line,
                        path=path,
                    )
                )
        elif level > 1 and (level - 1) not in seen_levels:
            findings.append(
                Finding(
                    rule_id="heading-hierarchy",
                    severity="error",
                    message=(
                        f"Heading {heading.text!r} is H{level} but the draft has no H{level - 1} parent."
                    ),
                    line=heading.line,
                    path=path,
                )
            )
        seen_levels.add(level)
        previous_level = level


def _check_numeric_claims(
    lines: list[str], mask: list[bool], path: str, findings: list[Finding]
) -> None:
    for start, block in _paragraphs(lines, mask):
        text = " ".join(block)
        if SOURCE_MARKER_RE.search(text):
            continue
        for offset, raw in enumerate(block):
            claims = _find_numeric_claims(raw)
            if not claims:
                continue
            findings.append(
                Finding(
                    rule_id="numeric-claim",
                    severity="warning",
                    message=(
                        f"Unattributed numeric claim ({', '.join(claims)}); add a source, date, or "
                        "method, or soften it. Advisory heuristic, not a fact check."
                    ),
                    line=start + offset,
                    path=path,
                )
            )


def _series_periods(line: str) -> list[tuple[int, int]]:
    """Return (year, month) pairs that are bound to a measured value."""
    periods: list[tuple[int, int]] = []
    for shape in SERIES_SHAPES:
        for match in shape.finditer(line):
            periods.append((int(match.group(1)), int(match.group(2))))
    return periods


def _check_stale_series(lines: list[str], path: str, findings: list[Finding]) -> None:
    """Flag a quoted monthly series that ends well before the declared date.

    This is the failure mode that recurs in audit documents: a figure pulled
    months ago is restated next to today's date. Three things must all be
    present before this fires, which keeps it quiet on ordinary prose: the
    document declares a collection date, it quotes at least one period with a
    value attached, and the newest such period is older than the threshold.
    Page ranges and bare years carry no value, so they are never series evidence.
    """
    declared: tuple[int, int, int] | None = None
    anchor_lines: set[int] = set()
    for index, raw in enumerate(lines):
        candidate: tuple[int, int, int] | None = None
        match = COLLECTION_DATE_RE.search(raw)
        if match:
            candidate = (int(match.group(1)), int(match.group(2)), int(match.group(3)))
        else:
            long_match = COLLECTION_DATE_LONG_RE.search(raw)
            if long_match:
                candidate = (
                    int(long_match.group(3)),
                    INDONESIAN_MONTHS[long_match.group(2).lower()],
                    int(long_match.group(1)),
                )
        if candidate is None:
            continue
        anchor_lines.add(index)
        # Keep the earliest declaration: a stale header and a refreshed one in the
        # same document should not let the newer one mask the older figures.
        if declared is None or candidate < declared:
            declared = candidate
    if declared is None:
        return
    periods: list[tuple[int, int, int]] = []
    for index, raw in enumerate(lines):
        if index in anchor_lines:
            # The declared date itself reads as a period with a value attached
            # ("2026-09" plus "13"); it is the yardstick, not a data point.
            continue
        for year, month in _series_periods(raw):
            periods.append((year, month, index + 1))
    if not periods:
        return
    year, month, line = max(periods)
    gap = (declared[0] - year) * 12 + (declared[1] - month)
    if gap < STALE_SERIES_MONTHS:
        return
    findings.append(
        Finding(
            rule_id="stale-series",
            severity="warning",
            message=(
                f"Quoted monthly series ends {year}-{month:02d}, {gap} months before the declared "
                f"date {declared[0]}-{declared[1]:02d}-{declared[2]:02d}. Re-pull the data and copy "
                "the current figures in the same format."
            ),
            line=line,
            path=path,
        )
    )


def _check_message_plan(
    lines: list[str],
    mask: list[bool],
    path: str,
    strict: bool,
    findings: list[Finding],
) -> None:
    severity = "error" if strict else "warning"
    heading_index: int | None = None
    heading_level = 0
    for index, raw in enumerate(lines):
        if mask[index]:
            continue
        if MESSAGE_BRIEF_HEADING_RE.match(raw):
            heading_index = index
            match = HEADING_RE.match(raw)
            heading_level = len(match.group(1)) if match else 3
            break
    label = ", ".join(MESSAGE_BRIEF_REQUIRED_NAMES)
    if heading_index is None:
        findings.append(
            Finding(
                rule_id="message-plan",
                severity=severity,
                message=(
                    "No `### Message brief` block found. Expected labels: "
                    f"{label}. A separate approved brief may carry the plan instead, "
                    "which is why this is advisory unless --strict is used."
                ),
                line=1,
                path=path,
            )
        )
        return
    end = len(lines)
    for index in range(heading_index + 1, len(lines)):
        if mask[index]:
            continue
        match = HEADING_RE.match(lines[index])
        if match and len(match.group(1)) <= heading_level:
            end = index
            break
    block = lines[heading_index + 1 : end]
    missing = [
        name
        for name, pattern in MESSAGE_BRIEF_REQUIRED_PATTERNS
        if not any(pattern.match(line) for line in block)
    ]
    if missing:
        findings.append(
            Finding(
                rule_id="message-plan",
                severity=severity,
                message=f"Message brief is missing required labels: {', '.join(missing)}.",
                line=heading_index + 1,
                path=path,
            )
        )


def _check_cta_specificity(
    lines: list[str],
    mask: list[bool],
    headings: list[_Heading],
    path: str,
    findings: list[Finding],
) -> None:
    for position, heading in enumerate(headings):
        if heading.level < 2:
            continue
        title = heading.text.lower()
        if "cta" not in title and "kesimpulan" not in title:
            continue
        end = (
            headings[position + 1].index if position + 1 < len(headings) else len(lines)
        )
        body = [
            raw
            for offset, raw in enumerate(lines[heading.index + 1 : end])
            if not mask[heading.index + 1 + offset]
        ]
        body_text = " ".join(body)
        lowered = body_text.lower()
        generic = [phrase for phrase in GENERIC_CTA_PHRASES if phrase in lowered]
        if not generic:
            continue
        if _has_concrete_cta(body_text):
            continue
        findings.append(
            Finding(
                rule_id="cta-specificity",
                severity="warning",
                message=(
                    f"Section {heading.text!r} only offers a generic action ({', '.join(generic)}); "
                    "name the concrete object or result the reader gets."
                ),
                line=heading.line,
                path=path,
            )
        )


def validate_document(
    path: Path, strict: bool = False, brief: bool = False
) -> list[Finding]:
    """Validate one Markdown document and return its findings in source order.

    ``brief=True`` marks a planning document (an audit, a research brief, or an
    outline). Those are working notes rather than a published article body, so
    their sections are legitimately headings over tables and lists. The two
    reader-facing rules, the per-section prose floor and CTA specificity, do not
    apply and are skipped. Every structural and accuracy rule still runs.
    """
    draft = Path(path)
    display = str(draft)
    text = draft.read_text(encoding="utf-8")
    lines = text.splitlines()

    mask, open_fence_line = _scan_fences(lines)
    headings = _parse_headings(lines, mask)
    findings: list[Finding] = []

    _check_unclosed_fence(open_fence_line, display, findings)
    _check_em_dash(lines, mask, display, findings)
    _check_single_h1(headings, display, findings)
    if not brief:
        _check_heading_prose_minimum(lines, mask, headings, display, findings)
    _check_heading_hierarchy(headings, display, findings)
    _check_numeric_claims(lines, mask, display, findings)
    _check_stale_series(lines, display, findings)
    _check_message_plan(lines, mask, display, strict, findings)
    if not brief:
        _check_cta_specificity(lines, mask, headings, display, findings)

    findings.sort(key=lambda finding: (finding.line if finding.line is not None else 0))
    return findings


def _format_human(finding: Finding) -> str:
    location = (
        f"{finding.path}:{finding.line}" if finding.line is not None else finding.path
    )
    return f"{location} [{finding.severity}] {finding.rule_id} {finding.message}"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Validate a content-writing Markdown draft against the editorial quality gates."
    )
    parser.add_argument("draft", help="Path to the Markdown draft to validate.")
    parser.add_argument(
        "--strict",
        action="store_true",
        help=(
            "Promote the message-plan advisory to a blocking error. Use when the message brief "
            "is embedded in the draft, so its required labels are enforced; leave it off when "
            "the plan lives only in the approved brief."
        ),
    )
    parser.add_argument(
        "--brief",
        action="store_true",
        help=(
            "Validate a planning document (audit, research brief, or outline) instead of an "
            "article body. Skips the per-section prose floor and CTA specificity, which apply "
            "only to reader-facing prose, and keeps every structural and accuracy rule. "
            "Do not use --strict with --brief: the message brief is the subject here, not an "
            "embedded block inside an article."
        ),
    )
    parser.add_argument(
        "--format",
        choices=("text", "json"),
        default="text",
        help="Output format: human-readable text (default) or json.",
    )
    args = parser.parse_args(argv)

    if args.brief and args.strict:
        # The two are contradictory: --brief says the message plan is the subject
        # of this document, --strict says it must be embedded as a block. Allowing
        # both would silently make --strict meaningless.
        print(
            "error: --brief and --strict cannot be combined; a planning document "
            "is the message plan, it does not embed one.",
            file=sys.stderr,
        )
        return 2

    draft = Path(args.draft)
    if not draft.is_file():
        print(f"error: draft not found: {draft}", file=sys.stderr)
        return 2

    findings = validate_document(draft, strict=args.strict, brief=args.brief)

    if args.format == "json":
        print(
            json.dumps(
                [asdict(finding) for finding in findings], indent=2, ensure_ascii=False
            )
        )
    else:
        for finding in findings:
            print(_format_human(finding))

    return 1 if any(finding.severity == "error" for finding in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
