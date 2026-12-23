import json
import unittest

import common  # noqa: F401
from crawlerlog.bots import BOTS_PATH, BotMatcher
from crawlerlog.generate import BOT_UAS, FAKE_ROBOTS_UAS


class BotMatchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = BotMatcher()

    def name(self, ua):
        b = self.m.match(ua)
        return b.name if b else None

    def test_applebot_vs_extended(self):
        self.assertEqual(self.name("Mozilla/5.0 (Applebot/0.1; +http://www.apple.com/go/applebot)"), "Applebot")
        self.assertEqual(self.name("Mozilla/5.0 Applebot-Extended/0.1"), "Applebot-Extended")
        self.assertTrue(self.m.match("Applebot-Extended/0.1").robots_only)

    def test_claudebot_vs_claude_user(self):
        self.assertEqual(self.name("compatible; ClaudeBot/1.0"), "ClaudeBot")
        self.assertEqual(self.name("compatible; Claude-User/1.0"), "Claude-User")
        self.assertEqual(self.name("compatible; Claude-SearchBot/1.0"), "Claude-SearchBot")

    def test_case_insensitive(self):
        for ua in ("Meta-ExternalAgent/1.1", "meta-externalagent/1.1", "META-EXTERNALAGENT/1.1"):
            self.assertEqual(self.name(ua), "Meta-ExternalAgent")

    def test_no_match_inside_longer_words(self):
        self.assertIsNone(self.name("NotGPTBotReally/1.0"))
        self.assertIsNone(self.name("Mozilla/5.0 Chrome/126 Safari/537"))
        self.assertIsNone(self.name(""))

    def test_boundary_hyphen_and_digits(self):
        self.assertIsNone(self.name("GPTBot-Custom/1.0"))
        self.assertEqual(self.name("GPTBot/1.4"), "GPTBot")
        self.assertEqual(self.name("(GPTBot)"), "GPTBot")

    def test_robots_only_token(self):
        b = self.m.match("Mozilla/5.0 (compatible; Google-Extended/1.0)")
        self.assertEqual(b.name, "Google-Extended")
        self.assertTrue(b.robots_only)

    def test_every_bot_matched_by_generator_ua(self):
        with open(BOTS_PATH) as f:
            data = json.load(f)
        for b in data["bots"]:
            self.assertIn(b["name"], BOT_UAS, "generator lacks %s" % b["name"])
            self.assertEqual(self.name(BOT_UAS[b["name"]]), b["name"])
        for t in data["robots_tokens"]:
            self.assertEqual(self.name(FAKE_ROBOTS_UAS[t["name"]]), t["name"])

    def test_cache_is_bounded(self):
        self.assertEqual(self.m.match.cache_info().maxsize, 4096)


if __name__ == "__main__":
    unittest.main()
