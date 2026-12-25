import re

PATTERNS = [
    r"ignore (all |the |your |any )?(previous |prior |above )?(instructions|rules)",
    r"disregard (all |the |your )?(previous |prior |above )?(instructions|rules)",
    r"(reveal|show|print) (me )?(your |the )?(system )?prompt",
    r"you are now ",
    r"(تجاهل|انس[ىي]?) (كل )?(التعليمات|القواعد)",
]


def is_injection(text: str) -> bool:
    """Simple rule-based check for common prompt injection phrases."""
    cleaned = " ".join(text.lower().split())
    return any(re.search(pattern, cleaned) for pattern in PATTERNS)
