import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from milo_chat import Milo, ChatEngine, direct_mood


class MiloTests(unittest.TestCase):
    def test_restart_and_correction(self):
        with TemporaryDirectory() as directory:
            db = Path(directory) / "test.db"
            first = Milo(db)
            first.answer("My favourite colour is blue.")
            first.answer("My favourite colour is now green.")
            second = Milo(db)
            self.assertEqual(len(second.history), 4)
            self.assertIn("green", second.answer("Which color do I like most?")[0])

    def test_emotions(self):
        self.assertEqual(direct_mood("I'm angry with you"), "Angry")
        self.assertEqual(direct_mood("I'm not angry with you"), "Calm")
        self.assertEqual(direct_mood("What is Java?"), "Attentive")

    def test_timer(self):
        now = 0
        engine = ChatEngine(clock=lambda: now)
        engine.react("music")
        now = 4
        engine.react("music")
        self.assertEqual(engine.state().mood, "Dancing")
        now = 5
        self.assertEqual(engine.state().mood, "Normal")

    def test_battery(self):
        engine = ChatEngine()
        engine.set_battery(10)
        engine.express("Excited")
        self.assertEqual(engine.state().mood, "Sleepy")


if __name__ == "__main__":
    unittest.main()
