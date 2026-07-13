import unittest

from examiner import generate_verdict_display


class GenerateVerdictDisplayTests(unittest.TestCase):
    def test_handles_none_model_output(self):
        verdict_dict = {
            "verdict": "revise",
            "principles": [
                {
                    "name": "clarity",
                    "pass": False,
                    "weakness": "Needs more detail",
                    "question": "What should be improved?"
                }
            ]
        }

        display, passed = generate_verdict_display(verdict_dict, None)

        self.assertIn("### Model Output", display)
        self.assertIn("No model output was returned.", display)
        self.assertFalse(passed)


if __name__ == "__main__":
    unittest.main()
