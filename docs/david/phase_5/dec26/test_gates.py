"""Negative tests only. No connection or export."""
import unittest
from separate_export import require, APPROVED_TARGETS, SPECS


class Gates(unittest.TestCase):
    def test_sources(self):
        for status in ("pending_review","restricted","rejected","approved"):
            terms = {"Konami YCS decklists":status,"YGOPRODeck tournament archive":"approved"}
            with self.assertRaises(PermissionError):
                require(True,terms,("test","train_candidate","unused"))

    def test_accounts(self):
        with self.assertRaises(PermissionError):
            require(False,{"Konami YCS decklists":"approved",
                           "YGOPRODeck tournament archive":"approved"},None)

    def test_disabled(self):
        self.assertFalse(APPROVED_TARGETS)
        self.assertEqual(set(SPECS),{"train_candidate","test_only"})
        self.assertEqual(len({v[0] for v in SPECS.values()}),2)


if __name__ == "__main__":
    unittest.main()
