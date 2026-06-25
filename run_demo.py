from src.assessment.duplicate_emails import find_duplicate_emails
from src.assessment.matching import recommend_tutors


USERS = [
    {"id": 1, "email": "john@example.com"},
    {"id": 2, "email": "sara@example.com"},
    {"id": 3, "email": "john@example.com"},
]

STUDENTS = [
    {
        "id": 1,
        "subject": "Python Programming",
        "level": "Beginner",
        "availability": "Evening",
        "location": "Campus A",
    },
    {
        "id": 2,
        "subject": "Data Structures",
        "level": "Intermediate",
        "availability": "Morning",
        "location": "Campus B",
    },
]

TUTORS = [
    {
        "id": 101,
        "subject": "Python Development",
        "level": "Beginner-Intermediate",
        "availability": "Evening",
        "location": "Campus A",
    },
    {
        "id": 102,
        "subject": "Advanced Data Structures",
        "level": "Intermediate",
        "availability": "Morning",
        "location": "Campus C",
    },
]


def main() -> None:
    print("Question 1")
    print(find_duplicate_emails(USERS))

    print("\nQuestion 3")
    print("Student ID | Tutor ID | Confidence Score")
    print("------------------------------------------")
    for matches in recommend_tutors(STUDENTS, TUTORS).values():
        best_match = matches[0]
        print(f"{best_match.student_id:<10} | {best_match.tutor_id:<8} | {best_match.confidence_score}")
        for factor in best_match.factors:
            print(f"  - {factor.name}: {factor.score}/{factor.max_score} - {factor.reason}")


if __name__ == "__main__":
    main()
