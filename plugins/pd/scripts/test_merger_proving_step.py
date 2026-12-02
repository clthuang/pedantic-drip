"""merger.md calls the proving step and never types a proving command (shape.md B8; cases C14, C15)."""
import re
from pathlib import Path

MERGER = Path(__file__).resolve().parents[1] / "agents" / "merger.md"
LINES = MERGER.read_text().splitlines()
OPENS_BLOCK = re.compile(r"^(\d+\. |#)")


def paragraph(start):
    """Lines from `start` to the line before the next blank line, list item or heading."""
    end = start + 1
    while end < len(LINES) and LINES[end].strip() and not OPENS_BLOCK.match(LINES[end]):
        end += 1
    return "\n".join(LINES[start:end])


def section(prefix):
    begin = next(i for i, line in enumerate(LINES) if line.startswith(prefix))
    end = next((i for i in range(begin + 1, len(LINES)) if LINES[i].startswith("## ")), len(LINES))
    return begin, end


def test_c14_no_runner_and_no_typed_proving_command():
    for line in LINES:
        assert not re.search(r"\b(pytest|uv run|npm|jest)\b", line), line
        low = line.lower()
        if "proving command" in low:
            assert "pd-proof run" in low or "information only" in low, line
        assert "proving command yourself" not in low and "run the proving command" not in low, line


def test_c15_proving_paragraphs_call_the_step():
    begin, end = section("## The check")
    items = {n: i for i in range(begin, end) for n in "235" if LINES[i].startswith(f"{n}. ")}
    assert set(items) == set("235")
    starts = list(items.values())
    starts.append(next(i for i, line in enumerate(LINES) if re.match(r"\*\*`proof: green-only`", line)))
    starts.append(next(i for i, line in enumerate(LINES) if line.startswith("An unexpected result")))
    for start in starts:
        assert "pd-proof run" in paragraph(start), paragraph(start)


def test_c15_every_call_names_four_arguments():
    text = "\n".join(LINES)
    assert "pd-proof run" in text
    for found in re.finditer(r"pd-proof run", text):
        rest = text[found.start():]
        assert re.match(r"pd-proof run (first|head)( (<[^>]+>|[^\s`]+)){4}|pd-proof run` call", rest), rest[:80]


def test_c15_result_quotes_exit_and_prompt_is_information_only():
    begin, end = section("## Result")
    reasons = [line for line in LINES[begin:end] if "`reason`" in line]
    assert reasons and all("`exit`" in line for line in reasons)
    assert any("information only" in line for line in LINES)


def test_rerun_repeats_the_same_call_with_only_the_copy_renamed():
    start = next(i for i, line in enumerate(LINES) if line.startswith("An unexpected result"))
    text = paragraph(start)
    assert not re.search(r"pd-proof run (first|head)", text), text  # a typed call would fix a mode
    assert "same mode" in text and "--first" in text and "-2.xml" in text, text
