import re

_ABBREVIATIONS = ("Dr", "Mr", "Mrs", "Ms", "Prof", "St", "Jan", "Feb", "Mar", "Apr",
                  "Aug", "Sept", "Sep", "Oct", "Nov", "Dec", "e.g", "i.e", "Bw", "Bi")


def split_sentences(text: str) -> list:
    """Split after . ! ? followed by space, keeping decimals and common abbreviations."""
    parts = re.split(r"(?<=[.!?])\s+|\n{2,}", text.strip())
    sentences = []
    for part in (p.strip() for p in parts):
        if not part:
            continue
        previous = sentences[-1] if sentences else ""
        if previous.endswith(".") and previous[:-1].split()[-1:] and previous[:-1].split()[-1] in _ABBREVIATIONS:
            sentences[-1] = f"{previous} {part}"
        else:
            sentences.append(part)
    return sentences
