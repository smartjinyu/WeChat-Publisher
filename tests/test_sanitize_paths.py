"""Tests for Windows-safe filename and directory sanitization."""

import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.downloader import sanitize
from backend.collection_export.folder_export import _sanitize_title


def test_windows_safe_sanitization():
    cases = [
        ("一年倒赚1571.61美元\n精确到分的财报大披露！", "一年倒赚1571.61美元 精确到分的财报大披露！"),
        ("标题带回车\r\n和制表符\t与末尾点...", "标题带回车 和制表符 与末尾点"),
        ('非法字符:\\/*?"<>|测试', "非法字符_________测试"),
        ("CON", "_CON"),
        ("nul.txt", "_nul.txt"),
        ("SummerAfar", "SummerAfar"),
        ("🔥含Emoji标题🎉\u200b\n副标题", "🔥含Emoji标题🎉 副标题"),
        ("   \n\t...   ", "article"),
        ("Title&#10;Line2&nbsp;End", "Title Line2 End"),
    ]

    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        for raw, expected in cases:
            got = sanitize(raw)
            assert got == expected, f"sanitize({raw!r}) = {got!r}, expected {expected!r}"
            assert not any(ord(ch) < 32 for ch in got), f"Control char left in {got!r}"
            assert not got.endswith((" ", ".")), f"Trailing dot/space in {got!r}"

            # Actually create directory + media subfolder on the host OS
            media_dir = root / got / "media"
            media_dir.mkdir(parents=True, exist_ok=True)
            assert media_dir.is_dir()

            t = _sanitize_title(raw)
            assert not any(ord(ch) < 32 for ch in t), f"Control char left in _sanitize_title: {t!r}"
            assert not t.endswith((" ", ".")), f"Trailing dot/space in _sanitize_title: {t!r}"
            (root / f"01_{t}.md").write_text("ok", encoding="utf-8")

    # Verify optional emoji stripping mode
    stripped = sanitize("🔥含Emoji标题🎉\ufe0f\n副标题", strip_emoji=True)
    assert stripped == "含Emoji标题 副标题", f"Unexpected stripped result: {stripped!r}"

    print("ALL WINDOWS PATH SANITIZATION TESTS PASSED")


if __name__ == "__main__":
    test_windows_safe_sanitization()
