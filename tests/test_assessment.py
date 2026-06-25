import unittest

from src.assessment.duplicate_emails import find_duplicate_emails
from src.assessment.matching import recommend_tutors, score_match


class DuplicateEmailTests(unittest.TestCase):
    def test_returns_each_duplicate_once(self) -> None:
        users = [
            {"id": 1, "email": "john@example.com"},
            {"id": 2, "email": "sara@example.com"},
            {"id": 3, "email": "john@example.com"},
            {"id": 4, "email": "JOHN@example.com "},
        ]

        self.assertEqual(find_duplicate_emails(users), ["john@example.com"])

    def test_ignores_missing_or_blank_email(self) -> None:
        users = [
            {"id": 1, "email": ""},
            {"id": 2},
            {"id": 3, "email": None},
        ]

        self.assertEqual(find_duplicate_emails(users), [])

    def test_unique_emails_return_empty_list(self) -> None:
        users = [
            {"id": 1, "email": "a@example.com"},
            {"id": 2, "email": "b@example.com"},
        ]

        self.assertEqual(find_duplicate_emails(users), [])


class MatchingTests(unittest.TestCase):
    def setUp(self) -> None:
        self.students = [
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
        self.tutors = [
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

    def test_recommends_expected_best_tutors(self) -> None:
        recommendations = recommend_tutors(self.students, self.tutors)

        self.assertEqual(recommendations[1][0].tutor_id, 101)
        self.assertEqual(recommendations[1][0].confidence_score, 92)
        self.assertEqual(recommendations[2][0].tutor_id, 102)
        self.assertEqual(recommendations[2][0].confidence_score, 85)

    def test_no_strong_match_still_returns_best_available_match(self) -> None:
        student = {
            "id": 3,
            "subject": "Calculus",
            "level": "Advanced",
            "availability": "Weekend",
            "location": "Campus Z",
        }

        match = score_match(student, self.tutors[0])

        self.assertFalse(match.is_strong_match)
        self.assertLess(match.confidence_score, 70)


if __name__ == "__main__":
    unittest.main()
