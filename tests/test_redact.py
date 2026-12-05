import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from cleartext.redact import counts, luhn_ok, redact


class RedactTests(unittest.TestCase):
    def test_email_phone_and_pan_in_one_sentence(self):
        raw = "Priya is priya@example.com, PAN ABCDE1234F, phone +91 98765 43210."
        self.assertEqual(
            redact(raw),
            "Priya is [email], PAN [pan], phone [phone].",
        )

    def test_lowercase_pan_and_leading_zero_mobile(self):
        raw = "pan abcde1234f and mobile 09876543210"
        self.assertEqual(redact(raw), "pan [pan] and mobile [phone]")

    def test_aadhaar_needs_separators(self):
        self.assertEqual(redact("id 2345 6789 0123"), "id [aadhaar]")
        self.assertEqual(redact("id 2345-6789-0123"), "id [aadhaar]")
        self.assertEqual(redact("id 234567890123"), "id 234567890123")

    def test_card_must_pass_luhn(self):
        self.assertTrue(luhn_ok("4242424242424242"))
        self.assertFalse(luhn_ok("4242424242424243"))
        raw = "card 4242 4242 4242 4242 and not 4242 4242 4242 4243"
        self.assertEqual(
            redact(raw),
            "card [card] and not 4242 4242 4242 4243",
        )

    def test_pan_inside_a_gstin_is_left_alone(self):
        raw = "GSTIN 22ABCDE1234F1Z5 and real PAN ABCDE1234F"
        self.assertEqual(redact(raw), "GSTIN 22ABCDE1234F1Z5 and real PAN [pan]")

    def test_short_numbers_and_years_stay(self):
        raw = "Room 12, year 2024, bill 399, code 98765."
        self.assertEqual(redact(raw), raw)

    def test_eleven_digits_are_not_a_mobile(self):
        self.assertEqual(redact("ref 98765432101"), "ref 98765432101")

    def test_counts(self):
        raw = "a@b.co and a@c.co and 9876543210"
        self.assertEqual(counts(raw)["email"], 2)
        self.assertEqual(counts(raw)["phone"], 1)
        self.assertEqual(counts(raw)["card"], 0)


if __name__ == "__main__":
    unittest.main()
