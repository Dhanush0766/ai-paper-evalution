"""
Key Parser — Heuristic NLP parser specifically for converting messy OCR Answer Keys into JSON arrays.
"""
import re

# Match "1.", "1)", "Q1:", "Question 2 -", etc at the beginning of lines
_Q_PATTERN = re.compile(
    r"(?:^|\n)\s*(?:Q(?:uestion)?\.?\s*)?(\d{1,2})\s*[.):\-]\s*",
    re.VERBOSE | re.IGNORECASE,
)

# Extract any "Marks: 5" or "Mark: 10" or "Marks:5.5" string anywhere globally in the block
_MARKS_PATTERN = re.compile(r"Marks?:\s*(\d+(?:\.\d+)?)", re.IGNORECASE)

# Extract "Keywords: photo, synthesis, water" globally in the block
_KEYWORDS_PATTERN = re.compile(r"Keywords?:\s*(.+)", re.IGNORECASE)

def parse_answer_key_text(text: str) -> list:
    """
    Executes Regex pattern extraction on a raw block of text from Tesseract.
    Returns the explicitly structured array matching the exact JSON schema required by the DB.
    """
    raw_matches = list(_Q_PATTERN.finditer(text))
    matches = []
    last_q = 0
    
    # Filter out false positives (bulleted lists inside answers)
    # Answer keys are strictly monotonic. If q_no <= last_q, it's a list item.
    for m in raw_matches:
        q_no = int(m.group(1))
        if q_no > last_q:
            matches.append(m)
            last_q = q_no

    if not matches:
        return []

    results = []
    
    for idx, match in enumerate(matches):
        q_no = int(match.group(1))
        start = match.end()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(text)
        
        block = text[start:end].strip()
        
        # Extract marks
        marks_match = _MARKS_PATTERN.search(block)
        marks = float(marks_match.group(1)) if marks_match else 10.0
        
        # Clean block of the marks line
        if marks_match:
            block = block.replace(marks_match.group(0), "")
            
        # Extract keywords
        kw_match = _KEYWORDS_PATTERN.search(block)
        keywords = []
        if kw_match:
            kw_str = kw_match.group(1)
            keywords = [k.strip() for k in kw_str.split(",") if k.strip()]
            block = block.replace(kw_match.group(0), "")
            
        answer_text = block.strip()
        
        results.append({
            "question_no": q_no,
            "answer": answer_text,
            "marks": marks,
            "keywords": keywords
        })
        
    return results
