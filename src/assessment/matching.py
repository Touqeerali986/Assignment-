from dataclasses import dataclass
from typing import Any


SUBJECT_WEIGHT = 40
LEVEL_WEIGHT = 25
AVAILABILITY_WEIGHT = 20
LOCATION_WEIGHT = 15
MIN_STRONG_MATCH_SCORE = 70

LEVEL_RANKS = {
    "beginner": {1},
    "beginner-intermediate": {1, 2},
    "intermediate": {2},
    "intermediate-advanced": {2, 3},
    "advanced": {3},
}

RELATED_SUBJECT_TERMS = {
    frozenset(("programming", "development")),
    frozenset(("coding", "programming")),
    frozenset(("software", "development")),
}


@dataclass(frozen=True)
class FactorScore:
    name: str
    score: int
    max_score: int
    reason: str


@dataclass(frozen=True)
class MatchRecommendation:
    student_id: int
    tutor_id: int | None
    confidence_score: int
    is_strong_match: bool
    factors: tuple[FactorScore, ...]


def recommend_tutors(
    students: list[dict[str, Any]],
    tutors: list[dict[str, Any]],
    min_score: int = MIN_STRONG_MATCH_SCORE,
) -> dict[int, list[MatchRecommendation]]:
    recommendations: dict[int, list[MatchRecommendation]] = {}

    for student in students:
        matches = [score_match(student, tutor, min_score) for tutor in tutors]
        strong_matches = [match for match in matches if match.is_strong_match]
        recommendations[student["id"]] = sorted(
            strong_matches or matches,
            key=lambda match: match.confidence_score,
            reverse=True,
        )

    return recommendations


def score_match(
    student: dict[str, Any],
    tutor: dict[str, Any],
    min_score: int = MIN_STRONG_MATCH_SCORE,
) -> MatchRecommendation:
    factors = (
        score_subject(student["subject"], tutor["subject"]),
        score_level(student["level"], tutor["level"]),
        score_availability(student["availability"], tutor["availability"]),
        score_location(student["location"], tutor["location"]),
    )
    total = sum(factor.score for factor in factors)

    return MatchRecommendation(
        student_id=student["id"],
        tutor_id=tutor["id"],
        confidence_score=total,
        is_strong_match=total >= min_score,
        factors=factors,
    )


def score_subject(student_subject: str, tutor_subject: str) -> FactorScore:
    student_tokens = tokenize(student_subject)
    tutor_tokens = tokenize(tutor_subject)

    if student_tokens <= tutor_tokens or tutor_tokens <= student_tokens:
        return FactorScore("subject", SUBJECT_WEIGHT, SUBJECT_WEIGHT, "Subject is a direct specialization match.")

    overlap = student_tokens & tutor_tokens
    related_bonus = has_related_subject_terms(student_tokens, tutor_tokens)
    if overlap and related_bonus:
        return FactorScore("subject", 32, SUBJECT_WEIGHT, "Subject shares a core topic and closely related terminology.")

    similarity = len(overlap) / max(len(student_tokens | tutor_tokens), 1)
    score = round((similarity * 0.5 + related_bonus * 0.3) * SUBJECT_WEIGHT)

    return FactorScore("subject", score, SUBJECT_WEIGHT, "Subject shares core concepts and related terminology.")


def score_level(student_level: str, tutor_level: str) -> FactorScore:
    student_ranks = level_ranks(student_level)
    tutor_ranks = level_ranks(tutor_level)

    if student_ranks & tutor_ranks:
        return FactorScore("level", LEVEL_WEIGHT, LEVEL_WEIGHT, "Tutor level covers the student's current level.")

    distance = min(abs(student - tutor) for student in student_ranks for tutor in tutor_ranks)
    score = max(0, LEVEL_WEIGHT - distance * 12)
    return FactorScore("level", score, LEVEL_WEIGHT, "Tutor level is close but not an exact fit.")


def score_availability(student_availability: str, tutor_availability: str) -> FactorScore:
    student_slots = tokenize(student_availability)
    tutor_slots = tokenize(tutor_availability)

    if student_slots & tutor_slots:
        return FactorScore("availability", AVAILABILITY_WEIGHT, AVAILABILITY_WEIGHT, "Availability overlaps.")

    return FactorScore("availability", 0, AVAILABILITY_WEIGHT, "No availability overlap.")


def score_location(student_location: str, tutor_location: str) -> FactorScore:
    if normalize(student_location) == normalize(tutor_location):
        return FactorScore("location", LOCATION_WEIGHT, LOCATION_WEIGHT, "Same preferred location.")

    return FactorScore("location", 0, LOCATION_WEIGHT, "Different preferred location.")


def tokenize(value: str) -> set[str]:
    separators = str.maketrans({char: " " for char in "-_/,"})
    return {
        normalize(token)
        for token in value.translate(separators).split()
        if token.strip()
    }


def normalize(value: str) -> str:
    return value.strip().lower()


def level_ranks(level: str) -> set[int]:
    normalized_level = normalize(level).replace(" ", "-")
    return LEVEL_RANKS.get(normalized_level, {2})


def has_related_subject_terms(student_tokens: set[str], tutor_tokens: set[str]) -> int:
    combined = student_tokens | tutor_tokens
    return int(any(terms <= combined for terms in RELATED_SUBJECT_TERMS))
