#!/usr/bin/env python3
"""Custom Antigravity CLI (agy) status line.

Displays:
  1. Model name and effort
  2. Current working directory
  3. Git branch (with dirty indicator)
  4. Used context (progress bar, percentage, tokens)
  5. 5-hour quota limit (remaining percentage and reset countdown)
  6. Weekly quota limit (remaining percentage and reset countdown)
"""

from __future__ import annotations

import datetime
import json
import math
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import unicodedata
from typing import Any, TypeGuard

_USE_COLOR = not (bool(os.environ.get("NO_COLOR")) or os.environ.get("TERM") == "dumb")


def _ansi(code: str) -> str:
    return code if _USE_COLOR else ""


# Standard 16-color ANSI codes (adapts cleanly to any terminal theme)
RESET = _ansi("\033[0m")
BOLD = _ansi("\033[1m")

GRAY = _ansi("\033[90m")
BRIGHT_RED = _ansi("\033[91m")
BRIGHT_GREEN = _ansi("\033[92m")
BRIGHT_YELLOW = _ansi("\033[93m")
BRIGHT_BLUE = _ansi("\033[94m")
BRIGHT_MAGENTA = _ansi("\033[95m")
BRIGHT_CYAN = _ansi("\033[96m")
BRIGHT_WHITE = _ansi("\033[97m")

SEP = f"{GRAY} │ {RESET}"

ANSI_RE = re.compile(r"\x1b\[[0-9;]*m")
CTRL_RE = re.compile(r"[\x00-\x1f\x7f-\x9f\u061c\u200e\u200f\u202a-\u202e\u2066-\u2069]+")
CAMEL_BOUNDARY_RE = re.compile(r"([a-z0-9])([A-Z])")
ALPHA_NUM_BOUNDARY_RE = re.compile(r"([a-zA-Z]{2,})([0-9]+[a-zA-Z]*)")
DIGIT_ALPHA_DIGIT_RE = re.compile(r"([0-9][a-zA-Z])([0-9])")
TOKEN_SPLIT_RE = re.compile(r"[^a-z0-9]+")
DURATION_SPAN_RE = re.compile(
    r"(?<![a-z0-9])(\d+)[-_ ]*(h|hr|hrs|hour|hours|d|day|days|w|wk|wks|week|weeks|mo|month|months)(?![a-z0-9])"
)
THIRD_PARTY_BUCKET_TOKENS: frozenset[str] = frozenset({"3p", "thirdparty"})

MODEL_FAMILIES: dict[str, frozenset[str]] = {
    "gemini": frozenset({
        "gemini",
        "orchestrator",
        "hydrogen",
        "helium",
        "lithium",
        "beryllium",
        "boron",
        "carbon",
        "nitrogen",
        "oxygen",
        "fluorine",
        "neon",
        "sodium",
        "magnesium",
        "aluminum",
        "silicon",
        "phosphorus",
        "sulfur",
        "chlorine",
        "argon",
    }),
    "claude": frozenset({"claude", "anthropic", "opus", "sonnet", "haiku"}),
    "gpt": frozenset({"gpt", "openai", "codex", "o1", "o3", "o4"}),
}

MODEL_TIERS: tuple[str, ...] = (
    "hydrogen",
    "helium",
    "lithium",
    "beryllium",
    "boron",
    "carbon",
    "nitrogen",
    "oxygen",
    "fluorine",
    "neon",
    "sodium",
    "magnesium",
    "aluminum",
    "silicon",
    "phosphorus",
    "sulfur",
    "chlorine",
    "argon",
    "opus",
    "sonnet",
    "haiku",
    "codex",
    "o1",
    "o3",
    "o4",
    "flash",
    "pro",
    "lite",
    "mini",
    "nano",
    "ultra",
)

NARROW_SUBTIERS: frozenset[str] = frozenset({"lite", "mini", "nano"})

EFFORT_SPECS: dict[str, tuple[str, str]] = {
    "low": ("Low", r"low"),
    "medium": ("Medium", r"med(?:ium)?"),
    "high": ("High", r"high"),
    "xhigh": ("Extra", r"x[-_ ]?high|extra(?:[-_ ]+high)?"),
    "extra": ("Extra", r"x[-_ ]?high|extra(?:[-_ ]+high)?"),
    "extra_high": ("Extra", r"x[-_ ]?high|extra(?:[-_ ]+high)?"),
    "extra-high": ("Extra", r"x[-_ ]?high|extra(?:[-_ ]+high)?"),
    "max": ("Max", r"max(?:imum)?"),
}

GIT_ENV_SCRUB: frozenset[str] = frozenset({
    "GIT_ALTERNATE_OBJECT_DIRECTORIES",
    "GIT_COMMON_DIR",
    "GIT_CONFIG",
    "GIT_CONFIG_COUNT",
    "GIT_CONFIG_PARAMETERS",
    "GIT_DIR",
    "GIT_GRAFT_FILE",
    "GIT_IMPLICIT_WORK_TREE",
    "GIT_INDEX_FILE",
    "GIT_NAMESPACE",
    "GIT_NO_REPLACE_OBJECTS",
    "GIT_OBJECT_DIRECTORY",
    "GIT_PREFIX",
    "GIT_QUARANTINE_PATH",
    "GIT_REPLACE_REF_BASE",
    "GIT_SHALLOW_FILE",
    "GIT_WORK_TREE",
})


def is_num(val: Any) -> TypeGuard[int | float]:
    if isinstance(val, bool) or not isinstance(val, (int, float)):
        return False
    try:
        return math.isfinite(val)
    except OverflowError:
        return False


def sanitize_text(s: str) -> str:
    return unicodedata.normalize("NFC", CTRL_RE.sub("", s))


def _normalize_identifier(s: str) -> str:
    split_camel = CAMEL_BOUNDARY_RE.sub(r"\1_\2", s)
    split_alnum = ALPHA_NUM_BOUNDARY_RE.sub(r"\1_\2", split_camel)
    split_adj = DIGIT_ALPHA_DIGIT_RE.sub(r"\1_\2", split_alnum)
    return split_adj.lower()


def _tokenize_identifier(s: str) -> set[str]:
    return set(filter(None, TOKEN_SPLIT_RE.split(_normalize_identifier(s))))


def _is_regional_indicator(cp: int) -> bool:
    return 0x1F1E6 <= cp <= 0x1F1FF


def _is_skin_tone(cp: int) -> bool:
    return 0x1F3FB <= cp <= 0x1F3FF


def char_width(ch: str) -> int:
    cat = unicodedata.category(ch)
    if cat in ("Mn", "Me", "Cf") or cat.startswith("C"):
        return 0
    return 2 if unicodedata.east_asian_width(ch) in ("W", "F") else 1


def iter_graphemes(s: str) -> list[tuple[str, int]]:
    """Segment plain text into (grapheme_cluster, terminal_column_width) pairs."""
    clusters: list[str] = []
    widths: list[int] = []

    for ch in s:
        cp = ord(ch)
        cat = unicodedata.category(ch)

        if clusters:
            prev = clusters[-1]
            # Join codepoint following a ZWJ (e.g. 👨‍💻)
            if prev.endswith("\u200d"):
                clusters[-1] = prev + ch
                widths[-1] = max(widths[-1], char_width(ch), 2)
                continue
            # Attach ZWJ to preceding base cluster
            if cp == 0x200D:
                clusters[-1] = prev + ch
                continue
            # Emoji variation selector-16 promotes cluster to width 2 (e.g. ⚠️)
            if cp == 0xFE0F:
                clusters[-1] = prev + ch
                if widths[-1] > 0:
                    widths[-1] = max(widths[-1], 2)
                continue
            # Emoji Fitzpatrick skin-tone modifiers attach to base emoji
            if _is_skin_tone(cp):
                clusters[-1] = prev + ch
                if widths[-1] > 0:
                    widths[-1] = max(widths[-1], 2)
                continue
            # Pair Regional Indicator symbols into a single 2-column flag cluster
            if _is_regional_indicator(cp) and len(prev) == 1 and _is_regional_indicator(ord(prev)):
                clusters[-1] = prev + ch
                widths[-1] = 2
                continue
            # Attach non-spacing, enclosing, format, and spacing combining marks
            if cat in ("Mn", "Me", "Cf"):
                clusters[-1] = prev + ch
                continue
            if cat == "Mc":
                clusters[-1] = prev + ch
                widths[-1] += char_width(ch)
                continue

        if _is_regional_indicator(cp):
            w = 2
        else:
            w = char_width(ch)
        clusters.append(ch)
        widths.append(w)

    return list(zip(clusters, widths))


def visible_len(s: str) -> int:
    plain = ANSI_RE.sub("", s)
    return sum(w for _, w in iter_graphemes(plain))


def truncate_left(s: str, max_cols: int) -> str:
    plain = ANSI_RE.sub("", s)
    if max_cols <= 0:
        return ""
    graphemes = iter_graphemes(plain)
    if sum(w for _, w in graphemes) <= max_cols:
        return plain
    if max_cols == 1:
        return "…"
    budget = max_cols - 1
    kept: list[str] = []
    used = 0
    for cluster, w in reversed(graphemes):
        if used + w > budget:
            break
        kept.append(cluster)
        used += w
    return "…" + "".join(reversed(kept))


def truncate_right(s: str, max_cols: int) -> str:
    plain = ANSI_RE.sub("", s)
    if max_cols <= 0:
        return ""
    graphemes = iter_graphemes(plain)
    if sum(w for _, w in graphemes) <= max_cols:
        return plain
    if max_cols == 1:
        return "…"
    budget = max_cols - 1
    kept: list[str] = []
    used = 0
    for cluster, w in graphemes:
        if w == 0 and not kept:
            continue
        if used + w > budget:
            break
        kept.append(cluster)
        used += w
    return "".join(kept) + "…"


def _is_binary_mib_size(n: int) -> bool:
    if n < 1_048_576:
        return False
    mib_mult = max(1, round(n / 1_048_576))
    return abs(n - mib_mult * 1_048_576) <= 8192


def fmt_tokens(n: float | int, *, binary_mib: bool = False) -> str:
    if not is_num(n):
        return "0"
    val = max(0, int(round(n)))
    if binary_mib:
        if val >= 1_048_576:
            mib_mult = max(1, round(val / 1_048_576))
            if abs(val - mib_mult * 1_048_576) <= 8192:
                m = float(mib_mult)
            else:
                m = val / 1_048_576
            s = f"{m:.1f}".rstrip("0").rstrip(".")
            return f"{s}M"
        if val >= 100_000:
            return f"{round(val / 1_000)}k"
    elif val >= 999_500:
        if _is_binary_mib_size(val):
            m = float(max(1, round(val / 1_048_576)))
        else:
            m = val / 1_000_000
        s = f"{m:.1f}".rstrip("0").rstrip(".")
        return f"{s}M"
    elif val >= 100_000:
        return f"{round(val / 1_000)}k"

    if val >= 1_000:
        s = f"{val / 1_000:.1f}".rstrip("0").rstrip(".")
        return f"{s}k"
    return str(val)


def fmt_duration(seconds: float | int | None) -> str:
    if not is_num(seconds):
        return ""
    sec = int(seconds)
    if sec <= 0:
        return ""
    if sec < 60:
        return "<1m"
    days, rem = divmod(sec, 86400)
    hours, rem = divmod(rem, 3600)
    mins = rem // 60
    if days > 0:
        return f"{days}d{hours}h" if hours > 0 else f"{days}d"
    if hours > 0:
        return f"{hours}h{mins}m" if mins > 0 else f"{hours}h"
    return f"{mins}m"


def parse_reset_seconds(entry: dict[str, Any]) -> int | None:
    val = entry.get("reset_in_seconds")
    if is_num(val) and float(val) >= 0:
        fval = float(val)
        return 0 if fval == 0.0 else max(1, int(math.ceil(fval)))
    reset_time = entry.get("reset_time")
    if isinstance(reset_time, str) and reset_time:
        try:
            ts = reset_time.replace("Z", "+00:00")
            dt = datetime.datetime.fromisoformat(ts)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=datetime.timezone.utc)
            delta = (dt - datetime.datetime.now(datetime.timezone.utc)).total_seconds()
            if is_num(delta) and delta >= 0:
                return 0 if delta == 0.0 else max(1, int(math.ceil(delta)))
        except ValueError:
            pass
    return None


def format_model(data: dict[str, Any], max_len: int | None = None) -> str:
    model = data.get("model")
    if not isinstance(model, dict):
        label = truncate_right("✦ no model", max_len) if max_len is not None else "✦ no model"
        return f"{GRAY}{label}{RESET}"

    raw_disp = model.get("display_name")
    raw_id = model.get("id")
    raw_effort = model.get("effort")

    disp = sanitize_text(raw_disp).strip() if isinstance(raw_disp, str) else ""
    if visible_len(disp) == 0:
        disp = ""
    mid = sanitize_text(raw_id).strip() if isinstance(raw_id, str) else ""
    if visible_len(mid) == 0:
        mid = ""
    name = disp or mid
    effort = sanitize_text(raw_effort).strip() if isinstance(raw_effort, str) else ""

    if not name:
        label = truncate_right("✦ no model", max_len) if max_len is not None else "✦ no model"
        return f"{GRAY}{label}{RESET}"

    if effort and visible_len(effort) > 0:
        spec = EFFORT_SPECS.get(effort.lower())
        if spec is not None:
            effort_label, effort_pat = spec
        else:
            effort_label, effort_pat = effort.capitalize(), re.escape(effort)
        if not re.search(rf"\(\s*(?:{effort_pat})\s*\)", name, re.IGNORECASE):
            name = f"{name} ({effort_label})"

    full = f"✦ {name}"
    if max_len is not None:
        full = truncate_right(full, max_len)
    return f"{BRIGHT_MAGENTA}{BOLD}{full}{RESET}"


def _safe_getcwd() -> str:
    try:
        return os.getcwd()
    except OSError:
        return "."


def format_dir(data: dict[str, Any], max_len: int = 36) -> tuple[str, str]:
    ws = data.get("workspace")
    raw_dir = ""
    if isinstance(ws, dict):
        cur = ws.get("current_dir")
        proj = ws.get("project_dir")
        if isinstance(cur, str) and cur.strip():
            raw_dir = cur
        elif isinstance(proj, str) and proj.strip():
            raw_dir = proj
    if not raw_dir:
        cwd = data.get("cwd")
        raw_dir = cwd if isinstance(cwd, str) and cwd.strip() else _safe_getcwd()

    expanded_dir = os.path.expanduser(raw_dir)
    norm_dir = os.path.normpath(expanded_dir)
    if norm_dir.startswith(os.sep * 2) and not norm_dir.startswith(os.sep * 3):
        norm_dir = norm_dir[1:]

    home = sanitize_text(os.path.expanduser("~")).rstrip(os.sep)
    orig_display = sanitize_text(norm_dir)
    if home and home != os.sep and (orig_display == home or orig_display.startswith(home + os.sep)):
        orig_display = "~" + orig_display[len(home) :]

    display = orig_display
    if visible_len(display) > max_len:
        parts = display.split(os.sep)
        anchored = parts[0] in ("~", "")
        min_parts_two = 4 if anchored else 3
        min_parts_one = 3 if anchored else 2

        if parts[0] == "~":
            root_prefix = f"~{os.sep}…{os.sep}"
        elif parts[0] == "":
            root_prefix = f"{os.sep}…{os.sep}"
        else:
            root_prefix = f"…{os.sep}"

        resolved = False
        if len(parts) >= min_parts_two:
            cand_two = root_prefix + os.sep.join(parts[-2:])
            if visible_len(cand_two) <= max_len:
                display = cand_two
                resolved = True

        if not resolved and len(parts) >= min_parts_one:
            cand_one = root_prefix + parts[-1]
            if visible_len(cand_one) <= max_len:
                display = cand_one
                resolved = True
            else:
                prefix_w = visible_len(root_prefix)
                if max_len > prefix_w + 4:
                    display = root_prefix + truncate_right(parts[-1], max_len - prefix_w)
                    resolved = True

        if not resolved:
            display = truncate_left(orig_display, max_len)

    return expanded_dir, f"{BRIGHT_BLUE}{display}{RESET}"


def _parse_porcelain_v2_z(output: str) -> tuple[str, str, bool]:
    head = ""
    oid = ""
    has_changes = False
    for record in output.split("\0"):
        if not record:
            continue
        if record.startswith("# "):
            if record.startswith("# branch.head "):
                head = record[len("# branch.head ") :].strip()
            elif record.startswith("# branch.oid "):
                oid = record[len("# branch.oid ") :].strip()
        else:
            has_changes = True
            break
    return head, oid, has_changes


def _fallback_git_branch(workdir: str, git_env: dict[str, str]) -> str:
    for args in (
        ["symbolic-ref", "--short", "HEAD"],
        ["rev-parse", "--short=7", "HEAD"],
    ):
        try:
            res = subprocess.run(
                [
                    "git",
                    "-C",
                    workdir,
                    "--no-optional-locks",
                    "-c",
                    "core.fsmonitor=false",
                    *args,
                ],
                capture_output=True,
                encoding="utf-8",
                errors="replace",
                env=git_env,
                timeout=0.15,
            )
            if res.returncode == 0 and res.stdout.strip():
                return res.stdout.strip()
        except (OSError, subprocess.SubprocessError):
            pass
    return ""


def _resolve_git_state(data: dict[str, Any], workdir: str) -> tuple[str, bool]:
    vcs = data.get("vcs")
    branch = ""
    dirty: bool | None = None
    vcs_type: str | None = None

    if isinstance(vcs, dict):
        raw_type = vcs.get("type")
        if isinstance(raw_type, str):
            vcs_type = raw_type.strip().lower()
        raw_branch = vcs.get("branch")
        if isinstance(raw_branch, str):
            cand = sanitize_text(raw_branch).strip()
            if visible_len(cand) > 0 and cand not in ("HEAD", "(detached)"):
                branch = cand
        raw_dirty = vcs.get("dirty")
        if isinstance(raw_dirty, bool):
            dirty = raw_dirty

    # Query git in a single subprocess with fsmonitor disabled and NUL-delimited output
    if (not branch or dirty is None) and vcs_type not in ("hg", "jj") and workdir and os.path.isdir(workdir):
        git_env = {k: v for k, v in os.environ.items() if k not in GIT_ENV_SCRUB}
        try:
            res = subprocess.run(
                [
                    "git",
                    "-C",
                    workdir,
                    "--no-optional-locks",
                    "-c",
                    "core.fsmonitor=false",
                    "status",
                    "--porcelain=v2",
                    "-z",
                    "--branch",
                    "--untracked-files=normal",
                    "--ignore-submodules=dirty",
                ],
                capture_output=True,
                encoding="utf-8",
                errors="replace",
                env=git_env,
                timeout=0.4,
            )
            if res.returncode == 0:
                head, oid, has_changes = _parse_porcelain_v2_z(res.stdout)
                if not branch:
                    if head and head not in ("(detached)", "HEAD"):
                        branch = head
                    elif oid and oid != "(initial)":
                        branch = oid[:7]
                if dirty is None:
                    dirty = has_changes
            elif not branch and "work tree" in (res.stderr or "").lower():
                # Bare repository: worktree status is unavailable, resolve HEAD ref directly
                branch = _fallback_git_branch(workdir, git_env)
        except subprocess.TimeoutExpired as exc:
            partial = ""
            if isinstance(exc.stdout, bytes):
                partial = exc.stdout.decode("utf-8", errors="replace")
            elif isinstance(exc.stdout, str):
                partial = exc.stdout
            if partial:
                head, oid, has_changes = _parse_porcelain_v2_z(partial)
                if not branch:
                    if head and head not in ("(detached)", "HEAD"):
                        branch = head
                    elif oid and oid != "(initial)":
                        branch = oid[:7]
                if dirty is None:
                    dirty = has_changes
            if not branch:
                branch = _fallback_git_branch(workdir, git_env)
            if dirty is None:
                dirty = False
        except (OSError, subprocess.SubprocessError):
            if dirty is None:
                dirty = False

    cleaned = sanitize_text(branch).strip()
    if visible_len(cleaned) == 0:
        return "", False
    return cleaned, bool(dirty)


def _render_git(branch: str, dirty: bool, max_len: int = 28) -> str:
    """Render git segment bounded so total visible width is <= max_len."""
    if not branch or max_len <= 0:
        return ""
    suffix = "*" if dirty else ""
    color = BRIGHT_YELLOW if dirty else BRIGHT_GREEN
    overhead = 2 + len(suffix)  # "⎇ " + optional "*"
    if max_len <= overhead:
        compact = truncate_right(f"⎇ {branch}{suffix}", max_len)
        return f"{color}{compact}{RESET}"
    truncated = truncate_right(branch, max_len - overhead)
    return f"{color}⎇ {truncated}{suffix}{RESET}"


def format_git(data: dict[str, Any], workdir: str, max_len: int = 28) -> str:
    branch, dirty = _resolve_git_state(data, workdir)
    return _render_git(branch, dirty, max_len=max_len)


def render_bar(pct: float, width: int = 8) -> str:
    clamped = max(0.0, min(100.0, pct if is_num(pct) else 0.0))
    scaled = clamped * width / 100.0
    filled = int(scaled)
    rem = scaled - filled
    chars: list[str] = []
    for i in range(width):
        if i < filled:
            chars.append("█")
        elif i == filled and clamped > 0:
            if rem >= 0.75:
                chars.append("▓")
            elif rem >= 0.50:
                chars.append("▒")
            elif rem >= 0.25:
                chars.append("░")
            else:
                chars.append("·")
        else:
            chars.append("·")
    return "".join(chars)


def _extract_current_tokens(cw: dict[str, Any]) -> int:
    cur = cw.get("current_usage")
    if not isinstance(cur, dict):
        return 0
    total = 0
    for key in (
        "input_tokens",
        "output_tokens",
        "cache_creation_input_tokens",
        "cache_read_input_tokens",
    ):
        val = cur.get(key)
        if is_num(val) and val > 0:
            total += int(round(val))
    return total


def format_context(data: dict[str, Any], bar_width: int = 8, *, include_tokens: bool = True) -> str:
    cw = data.get("context_window")
    if not isinstance(cw, dict):
        return f"{GRAY}ctx --{RESET}"

    raw_pct = cw.get("used_percentage")
    raw_rem_pct = cw.get("remaining_percentage")
    raw_size = cw.get("context_window_size")
    raw_in = cw.get("total_input_tokens")
    raw_out = cw.get("total_output_tokens")

    size = int(round(raw_size)) if is_num(raw_size) and raw_size > 0 else 0
    total_in = int(round(raw_in)) if is_num(raw_in) and raw_in > 0 else 0
    total_out = int(round(raw_out)) if is_num(raw_out) and raw_out > 0 else 0
    cum_tokens = total_in + total_out
    cur_tokens = _extract_current_tokens(cw)

    pct: float | None = None
    if is_num(raw_pct):
        pct = max(0.0, float(raw_pct))
    elif is_num(raw_rem_pct):
        pct = max(0.0, 100.0 - float(raw_rem_pct))

    if pct is not None:
        if size > 0:
            pct_tokens = int(round(size * pct / 100.0))
            tol = max(512, int(size * 0.005))
            if cur_tokens > 0 and abs(cur_tokens - pct_tokens) <= tol:
                used_tokens = cur_tokens
            elif cum_tokens > 0 and abs(cum_tokens - pct_tokens) <= tol:
                used_tokens = cum_tokens
            else:
                used_tokens = pct_tokens
        else:
            used_tokens = cur_tokens or cum_tokens
    else:
        if size == 0:
            used_tokens = cur_tokens or cum_tokens
            if used_tokens > 0:
                return f"{GRAY}ctx {BRIGHT_CYAN}{BOLD}{fmt_tokens(used_tokens)}{RESET}"
            return f"{GRAY}ctx --{RESET}"

        if cur_tokens > 0:
            used_tokens = cur_tokens
        elif cum_tokens > 0:
            if cum_tokens > size:
                # Cumulative multi-turn spend exceeds window without active current_usage
                return f"{GRAY}ctx --{RESET}"
            used_tokens = cum_tokens
        else:
            used_tokens = 0
        pct = (used_tokens / size) * 100.0 if used_tokens > 0 else 0.0

    if pct >= 85:
        color = BRIGHT_RED
    elif pct >= 60:
        color = BRIGHT_YELLOW
    else:
        color = BRIGHT_CYAN

    bar = render_bar(pct, width=bar_width)
    if pct <= 0 or (size > 0 and used_tokens == 0 and round(pct, 1) == 0):
        pct_str = "0%"
    elif pct < 0.1:
        pct_str = "<0.1%"
    elif round(pct, 1) < 10.0:
        pct_str = f"{pct:.1f}%"
    else:
        pct_str = f"{int(pct + 0.5)}%"

    tok_part = ""
    if include_tokens:
        if size > 0:
            use_mib = _is_binary_mib_size(size)
            tok_part = (
                f" {GRAY}({fmt_tokens(used_tokens, binary_mib=use_mib)}/"
                f"{fmt_tokens(size, binary_mib=use_mib)}){RESET}"
            )
        elif used_tokens > 0:
            tok_part = f" {GRAY}({fmt_tokens(used_tokens)}){RESET}"

    return f"{GRAY}ctx {color}{bar} {BOLD}{pct_str}{RESET}{tok_part}"


def _detect_families(tokens: set[str]) -> frozenset[str]:
    return frozenset(
        family for family, keywords in MODEL_FAMILIES.items() if tokens & keywords
    )


def _classify_duration_pair(num: int, unit: str) -> str:
    if unit.startswith("h"):
        if num == 5:
            return "5h"
        if num == 24:
            return "1d"
        if num == 168:
            return "wk"
        return f"{num}h" if num < 100 else "qt"
    if unit.startswith("d"):
        if num == 1:
            return "1d"
        if num == 7:
            return "wk"
        if num in (28, 30, 31):
            return "mo"
        return f"{num}d" if num < 100 else "mo"
    if unit.startswith("w"):
        return "wk" if num == 1 else f"{num}w"
    if unit.startswith("m"):
        return "mo" if num == 1 else f"{num}mo"
    return "qt"


def classify_quota_window(
    bucket_id: str,
    reset_sec: int | None,
    window_hint: str = "",
) -> tuple[str, int]:
    """Return (display_label, confidence_rank) for a quota bucket."""
    source = f"{window_hint} {bucket_id}".strip() if window_hint else bucket_id
    norm = _normalize_identifier(source)
    tokens = set(filter(None, TOKEN_SPLIT_RE.split(norm)))

    # 1. Word-number duration phrases (e.g. five-hour, seven-day, one-week)
    if re.search(r"(?<![a-z0-9])five[-_ ]*h(?:(?:ou)?r)?s?(?![a-z0-9])", norm):
        return "5h", 3
    if re.search(
        r"(?<![a-z0-9])(?:seven[-_ ]*d(?:ay)?s?|one[-_ ]*w(?:(?:ee)?k)?s?)(?![a-z0-9])",
        norm,
    ):
        return "wk", 3
    if re.search(r"(?<![a-z0-9])one[-_ ]*d(?:ay)?s?(?![a-z0-9])", norm):
        return "1d", 3
    if re.search(r"(?<![a-z0-9])one[-_ ]*mo(?:nth)?s?(?![a-z0-9])", norm):
        return "mo", 3

    # 2. Explicit numeric durations (e.g. 5h, 5-hour, 7d, 7_days, 1w, 168h, 14-day)
    span_labels = [
        _classify_duration_pair(int(m.group(1)), m.group(2))
        for m in DURATION_SPAN_RE.finditer(norm)
    ]
    if span_labels:
        for preferred in ("5h", "wk", "1d", "mo"):
            if preferred in span_labels:
                return preferred, 3
        return span_labels[0], 3

    # 3. Explicit period keywords (before generic "rolling"/"session")
    if tokens & {"month", "months", "monthly"}:
        return "mo", 3
    if tokens & {"week", "weeks", "weekly"}:
        return "wk", 3
    if tokens & {"day", "days", "daily"}:
        return "1d", 3

    # 4. Long reset countdowns (> 6h) cannot be a 5-hour window
    if reset_sec is not None and reset_sec > 21_600:
        if reset_sec <= 129_600:  # <= 36 hours
            return "1d", 2
        if reset_sec <= 777_600:  # <= 9 days
            return "wk", 2
        return "mo", 2

    # 5. Short rolling / session keywords or positive <= 6h countdown
    if tokens & {"rolling", "session", "short"}:
        return "5h", 2
    if reset_sec is not None and reset_sec > 0:
        return "5h", 1

    return "qt", 0


def select_quota(
    data: dict[str, Any],
    target_window: str = "5h",
) -> tuple[str, dict[str, Any], str, int | None] | None:
    quota = data.get("quota")
    if not isinstance(quota, dict) or not quota:
        return None

    raw_model = data.get("model")
    model = raw_model if isinstance(raw_model, dict) else {}
    raw_m_id = model.get("id")
    raw_m_name = model.get("display_name")
    m_id = raw_m_id if isinstance(raw_m_id, str) else ""
    m_name = raw_m_name if isinstance(raw_m_name, str) else ""
    model_tokens = _tokenize_identifier(f"{m_id} {m_name}")

    active_families = _detect_families(model_tokens)
    active_tiers = [t for t in MODEL_TIERS if t in model_tokens]
    active_tier_set = set(active_tiers)

    candidates: list[
        tuple[tuple[int, int, int, int, float], str, dict[str, Any], str, int | None]
    ] = []

    for bucket_id, entry in quota.items():
        if not isinstance(bucket_id, str) or not isinstance(entry, dict) or entry.get("disabled") is True:
            continue
        rem_frac = entry.get("remaining_fraction")
        rem_amt = entry.get("remaining_amount")
        if not is_num(rem_frac) and not is_num(rem_amt):
            continue

        bucket_tokens = _tokenize_identifier(bucket_id)
        bucket_families = _detect_families(bucket_tokens)
        is_3p_bucket = bool(bucket_tokens & THIRD_PARTY_BUCKET_TOKENS) or (
            "third" in bucket_tokens and "party" in bucket_tokens
        )

        if is_3p_bucket and not bucket_families:
            if "gemini" in active_families and not (active_families - {"gemini"}):
                # 1P Gemini models never draw from third-party (3p) quota pools
                continue
            family_match = 1 if (active_families or model_tokens) else 0
        elif active_families and bucket_families:
            if not (active_families & bucket_families):
                # Never display an unrelated model family's quota
                continue
            family_match = 2 if bucket_families <= active_families else 1
        elif model_tokens and bucket_families:
            # Active model is a third-party/custom model outside Gemini/Claude/GPT
            continue
        else:
            family_match = 0

        reset_sec = parse_reset_seconds(entry)
        raw_window = entry.get("window")
        window_hint = raw_window if isinstance(raw_window, str) else ""
        label, window_rank = classify_quota_window(bucket_id, reset_sec, window_hint)
        if label != target_window:
            continue

        bucket_tiers = {t for t in MODEL_TIERS if t in bucket_tokens}
        if not bucket_tiers:
            tier_rank = 0
        elif not active_tier_set:
            tier_rank = -1
        elif not (bucket_tiers & active_tier_set):
            tier_rank = -2
        else:
            extra_tiers = bucket_tiers - active_tier_set
            best_pos = min(active_tiers.index(t) for t in (bucket_tiers & active_tier_set))
            priority = len(active_tiers) - best_pos
            if not extra_tiers:
                tier_rank = (100 + priority) if bucket_tiers == active_tier_set else (20 + priority)
            elif extra_tiers & NARROW_SUBTIERS:
                # Bucket narrows to a lite/mini/nano variant not present in the active model
                tier_rank = -1
            else:
                # Shared multi-peer-tier pool (e.g. gemini-flash-pro-5h)
                tier_rank = 10 + priority

        tier_valid = 1 if tier_rank >= 0 else 0

        # Prefer lower remaining fraction as a tie-breaker; buckets without a fraction rank behind percentage buckets
        constraint_tie = -float(rem_frac) if is_num(rem_frac) else -2.0

        rank = (
            tier_valid,
            family_match,
            tier_rank,
            window_rank,
            constraint_tie,
        )
        candidates.append((rank, bucket_id, entry, label, reset_sec))

    if not candidates:
        return None

    candidates.sort(key=lambda item: item[0], reverse=True)
    _, best_key, best_entry, best_label, best_reset = candidates[0]
    return best_key, best_entry, best_label, best_reset


def select_5h_quota(data: dict[str, Any]) -> tuple[str, dict[str, Any], str, int | None] | None:
    return select_quota(data, "5h")


def select_weekly_quota(data: dict[str, Any]) -> tuple[str, dict[str, Any], str, int | None] | None:
    return select_quota(data, "wk")


def _fmt_quota_amount(amount: float) -> str:
    clamped = max(0.0, amount)
    if 0 < clamped < 0.05:
        return "<0.1"
    if clamped >= 10_000:
        return fmt_tokens(clamped)
    if clamped == int(clamped):
        return str(int(clamped))
    return f"{clamped:.1f}".rstrip("0").rstrip(".")


def format_quota(
    data: dict[str, Any],
    window: str = "5h",
    *,
    include_reset: bool = True,
) -> str:
    selected = select_quota(data, window)
    if selected is None:
        return f"{GRAY}{window} --{RESET}"

    _, entry, label, reset_sec = selected
    rem_frac = entry.get("remaining_fraction")
    rem_amt = entry.get("remaining_amount")
    reset_str = fmt_duration(reset_sec) if include_reset else ""

    if is_num(rem_frac):
        frac = float(rem_frac)
        if 0 < frac < 0.005:
            val_str = f"{BRIGHT_RED}{BOLD}<1%{RESET}"
        else:
            pct = max(0, min(100, int(frac * 100 + 0.5)))
            if pct <= 20:
                color = BRIGHT_RED
            elif pct <= 50:
                color = BRIGHT_YELLOW
            else:
                color = BRIGHT_GREEN
            val_str = f"{color}{BOLD}{pct}%{RESET}"
    elif is_num(rem_amt):
        val_str = f"{BRIGHT_WHITE}{BOLD}{_fmt_quota_amount(float(rem_amt))}{RESET}"
    else:
        val_str = f"{GRAY}--{RESET}"

    reset_part = f" {GRAY}({reset_str}){RESET}" if reset_str else ""
    return f"{GRAY}{label} {val_str}{reset_part}"


def format_weekly_quota(data: dict[str, Any], *, include_reset: bool = True) -> str:
    return format_quota(data, "wk", include_reset=include_reset)


def _prepare_secure_debug_dir() -> str | None:
    uid = os.getuid() if hasattr(os, "getuid") else None
    candidates: list[str] = []

    xdg_rt = os.environ.get("XDG_RUNTIME_DIR")
    if xdg_rt and os.path.isabs(xdg_rt):
        try:
            rt_st = os.lstat(xdg_rt)
            if stat.S_ISDIR(rt_st.st_mode) and (uid is None or rt_st.st_uid == uid):
                candidates.append(os.path.join(xdg_rt, "agy-statusline"))
        except OSError:
            pass

    candidates.append(os.path.expanduser("~/.cache/agy-statusline"))
    suffix = f"-{uid}" if uid is not None else ""
    candidates.append(os.path.join(tempfile.gettempdir(), f"agy-statusline{suffix}"))

    for directory in candidates:
        try:
            os.makedirs(directory, mode=0o700, exist_ok=True)
            st = os.lstat(directory)
            if not stat.S_ISDIR(st.st_mode):
                continue
            if uid is not None:
                if st.st_uid != uid:
                    continue
                if (st.st_mode & 0o077) != 0:
                    os.chmod(directory, 0o700)
                    st = os.lstat(directory)
                    if (st.st_mode & 0o077) != 0:
                        continue
            return directory
        except OSError:
            continue
    return None


def _write_debug_payload(raw: str) -> None:
    debug_dir = _prepare_secure_debug_dir()
    if not debug_dir:
        return
    tmp_path = ""
    try:
        fd, tmp_path = tempfile.mkstemp(prefix=".debug-", suffix=".tmp", dir=debug_dir)
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(raw)
        os.replace(tmp_path, os.path.join(debug_dir, "agy-statusline-debug.json"))
    except OSError:
        if tmp_path:
            try:
                os.unlink(tmp_path)
            except OSError:
                pass


def _render_right_lines(data: dict[str, Any], cols: int, bar_width: int) -> list[str]:
    ctx_full = format_context(data, bar_width=bar_width, include_tokens=True)
    quota_5h_full = format_quota(data, "5h", include_reset=True)
    quota_wk_full = format_weekly_quota(data, include_reset=True)
    joined = SEP.join([ctx_full, quota_5h_full, quota_wk_full])
    if visible_len(joined) <= cols:
        return [joined]

    ctx_compact = format_context(data, bar_width=min(bar_width, 6), include_tokens=False)
    joined_no_tok = SEP.join([ctx_compact, quota_5h_full, quota_wk_full])
    if visible_len(joined_no_tok) <= cols:
        return [joined_no_tok]

    quota_5h_compact = format_quota(data, "5h", include_reset=False)
    quota_wk_compact = format_weekly_quota(data, include_reset=False)
    joined_compact = SEP.join([ctx_compact, quota_5h_compact, quota_wk_compact])
    if visible_len(joined_compact) <= cols:
        return [joined_compact]

    # Stack context above combined quotas when both fit within cols
    quotas_full = SEP.join([quota_5h_full, quota_wk_full])
    quotas_compact = SEP.join([quota_5h_compact, quota_wk_compact])
    quotas_line = quotas_full if visible_len(quotas_full) <= cols else quotas_compact
    if visible_len(ctx_compact) <= cols and visible_len(quotas_line) <= cols:
        return [ctx_compact, quotas_line]

    # Ultra-narrow fallback: stack context, 5h quota, and weekly quota on separate lines
    lines: list[str] = []
    for seg in (ctx_compact, quota_5h_compact, quota_wk_compact):
        if visible_len(seg) <= cols:
            lines.append(seg)
        else:
            lines.append(f"{GRAY}{truncate_right(seg, cols)}{RESET}")
    return lines


def main() -> int:
    try:
        if hasattr(sys.stdout, "reconfigure"):
            try:
                sys.stdout.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass

        if hasattr(sys.stdin, "buffer"):
            raw = sys.stdin.buffer.read().decode("utf-8", errors="replace")
        else:
            raw = sys.stdin.read()

        if os.environ.get("AGY_STATUSLINE_DEBUG") == "1":
            _write_debug_payload(raw)

        try:
            data = json.loads(raw) if raw.strip() else {}
            if not isinstance(data, dict):
                data = {}
        except json.JSONDecodeError:
            data = {}

        raw_cols = data.get("terminal_width")
        if isinstance(raw_cols, int) and not isinstance(raw_cols, bool) and raw_cols > 0:
            cols = raw_cols
        else:
            cols = shutil.get_terminal_size((100, 24)).columns
            if cols <= 0:
                cols = 100

        narrow = cols < 70
        bar_width = 6 if narrow else 8
        sep_w = visible_len(SEP)

        model_seg = format_model(data, max_len=cols)
        workdir, dir_seg = format_dir(data, max_len=min(cols, 24 if narrow else 36))
        git_branch, git_dirty = _resolve_git_state(data, workdir)
        git_full_w = min(cols, (3 if git_dirty else 2) + visible_len(git_branch)) if git_branch else 0
        git_seg = _render_git(git_branch, git_dirty, max_len=min(cols, 18 if narrow else 28))

        ctx_seg = format_context(data, bar_width=bar_width)
        quota_5h_seg = format_quota(data, "5h")
        quota_wk_seg = format_weekly_quota(data)

        left_parts = [model_seg, dir_seg] + ([git_seg] if git_seg else [])
        single_line = SEP.join(left_parts + [ctx_seg, quota_5h_seg, quota_wk_seg])

        out_lines: list[str]
        if visible_len(single_line) <= cols:
            out_lines = [single_line]
        else:
            right_lines = _render_right_lines(data, cols, bar_width)
            left_line = SEP.join(left_parts)
            if visible_len(left_line) <= cols:
                out_lines = [left_line, *right_lines]
            else:
                seps_w = sep_w * (2 if git_branch else 1)
                avail = cols - visible_len(model_seg) - seps_w
                if git_branch and avail >= 15:
                    git_budget = max(7, min(git_full_w, (avail * 2) // 5))
                    dir_budget = max(8, avail - git_budget)
                    _, dir_seg = format_dir(data, max_len=dir_budget)
                    git_seg = _render_git(git_branch, git_dirty, max_len=git_budget)
                    out_lines = [SEP.join([model_seg, dir_seg, git_seg]), *right_lines]
                elif not git_branch and avail >= 8:
                    _, dir_seg = format_dir(data, max_len=avail)
                    out_lines = [SEP.join([model_seg, dir_seg]), *right_lines]
                else:
                    # Ultra-narrow terminal: stack model above dir + git
                    if git_branch and (cols - sep_w) >= 15:
                        mid_avail = cols - sep_w
                        git_b = max(7, min(git_full_w, (mid_avail * 2) // 5))
                        dir_b = max(8, mid_avail - git_b)
                        _, dir_seg = format_dir(data, max_len=dir_b)
                        git_seg = _render_git(git_branch, git_dirty, max_len=git_b)
                        out_lines = [model_seg, SEP.join([dir_seg, git_seg]), *right_lines]
                    else:
                        _, dir_seg = format_dir(data, max_len=cols)
                        mid_lines = [dir_seg]
                        if git_branch:
                            mid_lines.append(_render_git(git_branch, git_dirty, max_len=cols))
                        out_lines = [model_seg, *mid_lines, *right_lines]

        sys.stdout.write("\n".join(out_lines) + "\n")
        sys.stdout.flush()
    except Exception:
        # Never exit non-zero: Antigravity CLI disables the script after 30 consecutive failures
        try:
            sys.stdout.write(f"{GRAY}* agy{RESET}\n")
            sys.stdout.flush()
        except Exception:
            pass

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
