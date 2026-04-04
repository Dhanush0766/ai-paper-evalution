"""
Answer Segmenter — splits OCR'd raw text into per-question answers.
Strategy:
  1. Look for patterns like "1.", "Q1", "Question 1:", "1)", etc.
  2. Split text on those markers, associate each block to a question number.
"""
import re
from typing import Dict

# Patterns that indicate a new question number in handwritten OCR text (handles noise)
_Q_PATTERN = re.compile(
    r"""
    (?:^|\n)                    # line start
    \s*                         # optional leading space
    (?:(?:Q|q|Ans|Answer|Ans\.|Q\.|Question)\s*)? # optional prefix
    (\d{1,2})                   # question number (1–99)
    \s*[\.\)\:\-\|\]\}\>]\s*    # delimiter (period, paren, colon, dash, etc)
    """,
    re.VERBOSE | re.IGNORECASE,
)


def segment_answers(text: str) -> Dict[int, str]:
    """
    Parse raw OCR text and return a dict: {question_no (int): answer_text (str)}.
    If no question markers are detected, returns the entire text as question 1.
    """
    matches = list(_Q_PATTERN.finditer(text))

    if not matches:
        # Fallback: treat entire text as a single answer
        return {1: text.strip()}

    answers: Dict[int, str] = {}
    for idx, match in enumerate(matches):
        q_no = int(match.group(1))
        start = match.end()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(text)
        answer_block = text[start:end].strip()
        # If same question number appears twice (OCR artifact), concatenate
        if q_no in answers:
            answers[q_no] += " " + answer_block
        else:
            answers[q_no] = answer_block

    return answers
