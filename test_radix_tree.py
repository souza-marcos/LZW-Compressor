import unittest

from radixTree import RadixTree


class RadixTreeTests(unittest.TestCase):
    def test_inverse_lookup_uses_codes_instead_of_insertion_positions(self):
        tree = RadixTree()
        tree.insert(b"abcdef", 12)
        tree.insert(b"abcxyz", 20)
        with self.assertRaises(ValueError):
            tree.insert(b"nostored", 12)

        self.assertEqual(tree.getWord(tree.indexTable[12]), b"abcdef")
        self.assertEqual(tree.getWord(tree.indexTable[20]), b"abcxyz")
        self.assertIsNone(tree.search(b"nostored"))
        self.assertEqual(tree.manyWords, 2)

    def test_empty_word_is_inserted_once_and_returns_its_node(self):
        tree = RadixTree()
        self.assertIs(tree.insert(b"", 0), tree.root)
        with self.assertRaises(ValueError):
            tree.insert(b"", 1)
        self.assertEqual(tree.manyWords, 1)
        self.assertEqual(len(tree.indexTable), 1)
        self.assertEqual(tree.search(b"").value, 0)

    def test_insert_returns_the_existing_prefix_when_it_becomes_a_word(self):
        tree = RadixTree()
        tree.insert(b"abcdef", 0)
        self.assertIs(tree.insert(b"abc", 1), tree.search(b"abc"))
        self.assertEqual(tree.manyWords, 2)

    def test_split_preserves_words_below_the_split_node(self):
        tree = RadixTree()
        words = (b"abcdef", b"abcdefg", b"abcxyz")
        for code, word in enumerate(words):
            tree.insert(word, code)

        for code, word in enumerate(words):
            with self.subTest(word=word):
                self.assertEqual(tree.search(word).value, code)
                self.assertEqual(tree.getWord(tree.indexTable[code]), word)
