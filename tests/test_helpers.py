import unittest
from config.settings import CHUNK_SIZE
from utils.helpers import split_message

class SplitMessageTest(unittest.TestCase):
    def test_short_message_is_sent_whole(self):
        self.assertEqual(split_message("hi | there"), ["hi | there"])

    def test_empty_or_blank_message_sends_nothing(self):
        self.assertEqual(split_message(""), [])
        self.assertEqual(split_message("  \n "), [])

    def test_long_message_keeps_every_character(self):
        text = "x" * 1500 + ". Run `cat a | grep b || true`. Done.\n" + "y" * 600 + "\n" + "z" * 1200
        chunks = split_message(text)
        self.assertEqual("".join(chunks), text)
        self.assertTrue(all(len(c) <= CHUNK_SIZE for c in chunks))
        self.assertTrue(chunks[0].endswith("\n"))  # cut at the line break, not mid-line

    def test_long_line_without_breaks_is_cut_hard(self):
        chunks = split_message("a" * 5000)
        self.assertEqual([len(c) for c in chunks], [CHUNK_SIZE, CHUNK_SIZE, 5000 - 2 * CHUNK_SIZE])

    def test_leading_newline_does_not_make_blank_chunk(self):
        chunks = split_message("\n" + "a" * 3000)
        self.assertTrue(all(c.strip() for c in chunks))

if __name__ == "__main__":
    unittest.main()
