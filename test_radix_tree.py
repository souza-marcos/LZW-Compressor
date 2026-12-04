import unittest

from radixTree import RadixTree


class RadixTreeTests(unittest.TestCase):
    def test_split_preserves_words_below_the_split_node(self):
        tree = RadixTree()
        words = (b"abcdef", b"abcdefg", b"abcxyz")
        for code, word in enumerate(words):
            tree.insert(word, code)

        for code, word in enumerate(words):
            with self.subTest(word=word):
                self.assertEqual(tree.search(word).value, code)
                self.assertEqual(tree.getWord(tree.indexTable[code]), word)
