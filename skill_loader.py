"""Loads markdown 'skills' and folds their content into an agent's
instruction at construction time.

This is the context-engineering pattern from the course: subject-matter
knowledge (policies, tone, edge cases) lives in editable markdown files
instead of being hard-coded into the agent's Python instruction string,
so a non-engineer (e.g. a policy owner) can update it without touching
code.
"""

from pathlib import Path

SKILLS_DIR = Path(__file__).parent


def load_skill(skill_name: str) -> str:
    """Read a skill's SKILL.md content.

    Args:
        skill_name: the skill's folder name, e.g. "refund_policy".

    Returns:
        The skill's markdown content, or an empty string if it
        doesn't exist (the agent just runs without that extra
        context rather than crashing).
    """
    skill_path = SKILLS_DIR / skill_name / "SKILL.md"
    if not skill_path.exists():
        return ""
    return skill_path.read_text(encoding="utf-8")
