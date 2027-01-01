import os
import re
import sys
from functools import lru_cache

RESET = "\033[0m"
_CSI_RE = re.compile(r"(\x1b\[[0-?]*[ -/]*[@-~])")
_RGB_RE = re.compile(r"\x1b\[38;2;(\d{1,3});(\d{1,3});(\d{1,3})m")
_RGB256_RE = re.compile(r"\x1b\[38;5;(\d{1,3})m")

_CUBE_LEVELS = (0, 95, 135, 175, 215, 255)
_PALETTE256 = [
    (16 + 36 * r + 6 * g + b, (_CUBE_LEVELS[r], _CUBE_LEVELS[g], _CUBE_LEVELS[b]))
    for r in range(6) for g in range(6) for b in range(6)
] + [(232 + i, (8 + 10 * i,) * 3) for i in range(24)]

_PALETTE16 = (
    (0, 0, 0), (170, 0, 0), (0, 170, 0), (170, 85, 0),
    (0, 0, 170), (170, 0, 170), (0, 170, 170), (170, 170, 170),
    (85, 85, 85), (255, 85, 85), (85, 255, 85), (255, 255, 85),
    (85, 85, 255), (255, 85, 255), (85, 255, 255), (255, 255, 255),
)


def _color_mode():
    env = os.environ
    if "NO_COLOR" in env:
        return None
    force = env.get("FORCE_COLOR")
    if force is not None:
        if force == "0":
            return None
        if force == "3":
            return "truecolor"
        if force == "1":
            return "basic"
        return "256"
    try:
        if not sys.stdout.isatty():
            return None
    except Exception:
        return None
    term = env.get("TERM", "").lower()
    if term == "dumb":
        return None
    if env.get("COLORTERM", "").lower() in ("truecolor", "24bit", "yes"):
        return "truecolor"
    if any(x in term for x in ("vt100", "linux", "ansi")):
        return "basic"
    return "256"


def _to_rgb(entry):
    if isinstance(entry, (list, tuple)) and len(entry) == 3:
        try:
            return tuple(max(0, min(255, int(c))) for c in entry)
        except (TypeError, ValueError):
            return None
    if isinstance(entry, str):
        s = entry.strip()
        m = _RGB_RE.fullmatch(s)
        if m:
            return tuple(int(m.group(i)) for i in (1, 2, 3))
        parts = s.split(";")
        if len(parts) == 3:
            try:
                return tuple(max(0, min(255, int(p))) for p in parts)
            except ValueError:
                return None
    return None


def _palette256_rgb(index):
    if 0 <= index < 16:
        return _PALETTE16[index]
    if 16 <= index < 232:
        n = index - 16
        return (_CUBE_LEVELS[n // 36], _CUBE_LEVELS[(n // 6) % 6], _CUBE_LEVELS[n % 6])
    if 232 <= index < 256:
        return (8 + 10 * (index - 232),) * 3
    return None


@lru_cache(maxsize=512)
def _code(rgb, mode):
    r, g, b = rgb
    if mode == "truecolor":
        return f"\033[38;2;{r};{g};{b}m"
    if mode == "256":
        best, best_dist = 16, None
        for idx, (pr, pg, pb) in _PALETTE256:
            dist = (r - pr) ** 2 + (g - pg) ** 2 + (b - pb) ** 2
            if best_dist is None or dist < best_dist:
                best, best_dist = idx, dist
        return f"\033[38;5;{best}m"
    best = min(
        range(16),
        key=lambda i: (r - _PALETTE16[i][0]) ** 2
        + (g - _PALETTE16[i][1]) ** 2
        + (b - _PALETTE16[i][2]) ** 2,
    )
    return f"\033[{30 + best if best < 8 else 90 + best - 8}m"


def _render_gradient(text, codes):
    # One escape per run of equal colour; spaces are emitted plain (their
    # foreground colour is invisible), so a 100-char border line carries a
    # handful of escapes instead of one per character.
    lines, emitted = [], False
    for line in text.split("\n"):
        tokens = _CSI_RE.split(line)
        visible = sum(len(t) for t in tokens if not t.startswith("\x1b"))
        buf, last, idx = [], None, 0
        for tok in tokens:
            if tok.startswith("\x1b"):
                buf.append(tok)
                last = None
                continue
            for ch in tok:
                if ch in " \t\r":
                    buf.append(ch)
                    idx += 1
                    continue
                ci = 0 if visible <= 1 else round(idx * (len(codes) - 1) / (visible - 1))
                code = codes[ci]
                if code != last:
                    buf.append(code)
                    last, emitted = code, True
                buf.append(ch)
                idx += 1
        lines.append("".join(buf))
    result = "\n".join(lines)
    return result + RESET if emitted else result


def horizontal(color, text):
    if not text:
        return text

    mode = _color_mode()
    if mode is None:
        return text

    if isinstance(color, str):
        rgb = _to_rgb(color)
        if rgb is None:
            m = _RGB256_RE.fullmatch(color.strip())
            if m:
                rgb = _palette256_rgb(int(m.group(1)))
        if rgb is not None:
            return f"{_code(rgb, mode)}{text}{RESET}"
        if color.startswith("\033"):
            return f"{color}{text}{RESET}"
        return text

    if isinstance(color, (list, tuple)) and color:
        if len(color) == 3 and all(isinstance(c, int) for c in color):
            return f"{_code(_to_rgb(color), mode)}{text}{RESET}"
        codes = []
        for entry in color:
            rgb = _to_rgb(entry)
            if rgb is not None:
                codes.append(_code(rgb, mode))
            elif mode == "truecolor" and isinstance(entry, str) and entry.startswith("\033"):
                codes.append(entry.strip())
        if not codes:
            return text
        return _render_gradient(text, codes)

    return text
