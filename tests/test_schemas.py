import unittest
from pydantic import ValidationError
from screening.schemas import Resume, MatchResult
from screening.prompts import match_prompt
from screening.schemas import JobD

class SchemaTests(unittest.TestCase):
    def test_independent_lists(self):
        first, second = Resume(), Resume()
        first.skills.append("Go")
        self.assertEqual(second.skills, [])

    def test_score_bounds(self):
        with self.assertRaises(ValidationError):
            MatchResult(score=101, details={})

    def test_contact_redaction(self):
        job = JobD(role="Engineer", required_skills=[], preferred_skills=[],
                   minimum_experience=None, education_requirements=[], responsibilities=[])
        _, user = match_prompt(job, Resume(name="Private Name", email="private@example.test"))
        self.assertNotIn("private@example.test", user)
        self.assertNotIn("Private Name", user)

if __name__ == "__main__":
    unittest.main()
