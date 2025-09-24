# case_txt_runner.py
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import List

@dataclass
class TestCase:
    name: str
    tags: List[str]
    steps: List[str]

@dataclass
class CaseSuite:
    name: str
    description: List[str]
    background: List[str]
    tests: List[TestCase]

def load_case_txt(path: Path) -> CaseSuite:
    """
    Very simple plain-text case format:

    # Suite Name
    # Optional description lines...

    @background
    <step>
    <step>

    @test <Name words...> @tag1 @tag2
    <step>
    <step>
    """
    lines = path.read_text(encoding="utf-8").splitlines()

    suite_name = ""
    description: List[str] = []
    background: List[str] = []
    tests: List[TestCase] = []

    current_steps: List[str] | None = None
    current_name: str | None = None
    current_tags: List[str] = []

    def flush_current():
        nonlocal current_steps, current_name, current_tags, tests
        if current_steps is not None and current_name:
            tests.append(TestCase(current_name, current_tags, current_steps))
        current_steps, current_name, current_tags = None, None, []

    mode = "desc"  # 'desc' until we see @background or @test

    for raw in lines:
        line = raw.strip()
        if not line:
            continue

        # Comments / header lines start with '#'
        if line.startswith("#"):
            text = line[1:].strip()
            if not suite_name:
                suite_name = text or "Untitled Suite"
            else:
                if mode == "desc":
                    description.append(text)
            continue

        # Background section
        if line.lower().startswith("@background"):
            flush_current()
            mode = "background"
            continue

        # Test header: @test <name tokens> [@tags...]
        if line.lower().startswith("@test"):
            flush_current()
            mode = "test"
            parts = line.split()
            # Collect tags (words starting with @ except the '@test' itself)
            tags = [p for p in parts if p.startswith("@") and p.lower() != "@test"]
            # Name = all non-tag tokens after '@test'
            name_words = [p for p in parts[1:] if not p.startswith("@")]
            current_name = " ".join(name_words).strip() or "Unnamed Test"
            current_tags = tags
            current_steps = []
            continue

        # Step lines
        if mode == "background" and current_name is None:
            background.append(line)
        else:
            if current_steps is None:
                # Step encountered before any @test — treat as background continuation
                background.append(line)
            else:
                current_steps.append(line)

    # Flush last test if any
    flush_current()

    # Fallback suite name
    if not suite_name:
        suite_name = path.stem

    return CaseSuite(suite_name, description, background, tests)