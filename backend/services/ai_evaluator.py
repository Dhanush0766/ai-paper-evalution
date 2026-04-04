"""
AI Evaluator — NLP-based answer evaluation using spaCy + TF-IDF cosine similarity.

Scoring Logic:
  - Computes cosine similarity between student answer and answer key.
  - Applies keyword bonus: extra weight if key terms from the answer key appear.
  - Final score is capped at the max marks for that question.

Answer Key format (list of dicts):
  [
    {
      "question_no": 1,
      "answer": "The process of photosynthesis...",
      "marks": 5,
      "keywords": ["photosynthesis", "chlorophyll", "glucose"]   (optional)
    },
    ...
  ]
"""
import re
from typing import Dict, List, Any

import spacy
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

# Load spaCy English model (small)
try:
    _nlp = spacy.load("en_core_web_sm")
except OSError:
    # If not downloaded yet — fall back to blank model for tokenization
    _nlp = spacy.blank("en")
    print("[AI] Warning: en_core_web_sm not found. Run: python -m spacy download en_core_web_sm")


# ─── Helpers ──────────────────────────────────────────────────────────────────

def _preprocess(text: str) -> str:
    """Lowercase, strip punctuation, and lemmatize using spaCy."""
    doc = _nlp(text.lower())
    tokens = [
        token.lemma_ for token in doc
        if not token.is_stop and not token.is_punct and token.is_alpha
    ]
    return " ".join(tokens)


def _cosine_sim(text_a: str, text_b: str) -> float:
    """Return cosine similarity (0-1) between two text strings."""
    if not text_a.strip() or not text_b.strip():
        return 0.0
    try:
        vectorizer = TfidfVectorizer()
        tfidf = vectorizer.fit_transform([text_a, text_b])
        return float(cosine_similarity(tfidf[0:1], tfidf[1:2])[0][0])
    except Exception:
        return 0.0


def _keyword_score(answer_text: str, keywords: List[str]) -> float:
    """Returns fraction of keywords present in the student answer (0-1)."""
    if not keywords:
        return 0.0
    lower_answer = answer_text.lower()
    matched = sum(1 for kw in keywords if kw.lower() in lower_answer)
    return matched / len(keywords)


# ─── Main Evaluation ──────────────────────────────────────────────────────────

# Weights for scoring components
SIMILARITY_WEIGHT = 0.70
KEYWORD_WEIGHT = 0.30

# Thresholds for grade label
GRADE_THRESHOLDS = [
    (0.85, "Excellent"),
    (0.70, "Good"),
    (0.50, "Average"),
    (0.30, "Below Average"),
    (0.00, "Insufficient"),
]


def _grade_label(ratio: float) -> str:
    for threshold, label in GRADE_THRESHOLDS:
        if ratio >= threshold:
            return label
    return "Insufficient"


def _build_rationale(sim: float, kw_score: float, keywords_found: List[str], keywords_missing: List[str]) -> str:
    parts = [f"Content similarity: {sim * 100:.1f}%."]
    if keywords_found:
        parts.append(f"Key concepts covered: {', '.join(keywords_found)}.")
    if keywords_missing:
        parts.append(f"Missing key concepts: {', '.join(keywords_missing)}.")
    return " ".join(parts)


def evaluate_question(
    student_answer: str,
    key_answer: str,
    max_marks: int,
    keywords: List[str] = None,
) -> Dict[str, Any]:
    """
    Evaluate a single question answer.
    Returns: {marks, max_marks, grade, rationale, similarity, keyword_ratio}
    """
    keywords = keywords or []

    if not student_answer.strip():
        return {
            "marks": 0,
            "max_marks": max_marks,
            "grade": "No Answer",
            "rationale": "Student did not attempt this question.",
            "similarity": 0.0,
            "keyword_ratio": 0.0,
        }

    import json
    # If the key_answer is given as a complex JSON dictionary or list, flatten it to a searchable string
    if not isinstance(key_answer, str):
        key_answer = json.dumps(key_answer)

    proc_student = _preprocess(student_answer)
    proc_key = _preprocess(key_answer)

    sim = _cosine_sim(proc_student, proc_key)
    kw_ratio = _keyword_score(student_answer, keywords)

    composite = (sim * SIMILARITY_WEIGHT) + (kw_ratio * KEYWORD_WEIGHT)
    raw_marks = composite * max_marks
    
    # Enforce minimum 3 marks for attempted questions, but cap at max_marks if max_marks < 3
    final_marks = max(min(3.0, float(max_marks)), round(min(raw_marks, float(max_marks)), 1))

    # Keywords found/missing
    lower_answer = student_answer.lower()
    found = [kw for kw in keywords if kw.lower() in lower_answer]
    missing = [kw for kw in keywords if kw.lower() not in lower_answer]

    return {
        "marks": final_marks,
        "max_marks": max_marks,
        "grade": _grade_label(composite),
        "rationale": _build_rationale(sim, kw_ratio, found, missing),
        "similarity": round(sim, 3),
        "keyword_ratio": round(kw_ratio, 3),
    }


def evaluate_submission(
    student_answers: Dict[int, str],
    answer_key: List[Dict[str, Any]],
) -> Dict[str, Any]:
    """
    Evaluate all questions in a submission.
    Returns full evaluation with per-question results and totals.
    """
    results = []
    total_marks = 0.0
    max_marks_total = 0

    # If the uploaded answer key is wrapped in a meta-object e.g. {"exam_name": "...", "answers": [...]}
    if isinstance(answer_key, dict):
        answer_key = answer_key.get("answers", [])

    for key_item in answer_key:
        q_no = key_item.get("question_no")
        if not q_no:
            continue
        student_ans = student_answers.get(str(q_no), student_answers.get(int(q_no), ""))
        
        marks = key_item.get("marks", 10)
        
        result = evaluate_question(
            student_answer=student_ans,
            key_answer=key_item.get("answer", ""),
            max_marks=marks,
            keywords=key_item.get("keywords", []),
        )
        results.append({
            "question_no": q_no,
            "student_answer": student_ans[:500],   # store truncated for preview
            **result,
        })
        total_marks += result["marks"]
        max_marks_total += marks

    percentage = round((total_marks / max_marks_total) * 100, 2) if max_marks_total else 0

    return {
        "questions": results,
        "total_marks": round(total_marks, 1),
        "max_marks": max_marks_total,
        "percentage": percentage,
        "overall_grade": _grade_label(total_marks / max_marks_total if max_marks_total else 0),
    }
