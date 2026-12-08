import unittest
import itertools
from explorer.ds.hashTable import HashTable


class TestHashTable(unittest.TestCase):

    def setUp(self):
        self.table = HashTable(capacity=4)

    def test_empty_table(self):
        self.assertEqual(len(self.table), 0)
        self.assertIsNone(self.table.search("missing"))
        self.assertFalse(self.table.contains("missing"))
        self.assertFalse(self.table.delete("missing"))
    
    def test_identical_hash(self):
        self.assertEqual(
            self.table._hash("abc"),
            self.table._hash("cba")
        )

    def test_insert_and_search(self):
        self.table.insert("docs", ["docs", "folder"])
        self.table.insert("notes.txt", ["notes.txt", "file", 120])

        self.assertEqual(len(self.table), 2)
        self.assertEqual(self.table.search("docs"), ["docs", "folder"])
        self.assertEqual(self.table.search("notes.txt"), ["notes.txt", "file", 120])

    def test_duplicate_key_updates_value(self):
        self.table.insert("config", "v1")
        self.table.insert("config", "v2")

        self.assertEqual(len(self.table), 1)
        self.assertEqual(self.table.search("config"), "v2")

    def test_contains(self):
        self.table.insert("alpha", 100)

        self.assertTrue(self.table.contains("alpha"))
        self.assertFalse(self.table.contains("beta"))

    def test_collision_handling(self):
        small_table = HashTable(capacity=1)
        small_table.insert("k1", "val1")
        small_table.insert("k2", "val2")
        small_table.insert("k3", "val3")

        self.assertEqual(len(small_table), 3)
        self.assertEqual(small_table.search("k1"), "val1")
        self.assertEqual(small_table.search("k2"), "val2")
        self.assertEqual(small_table.search("k3"), "val3")

        self.assertTrue(small_table.delete("k2"))
        self.assertFalse(small_table.contains("k2"))
        self.assertEqual(small_table.search("k1"), "val1")
        self.assertEqual(small_table.search("k3"), "val3")
        self.assertEqual(len(small_table), 2)

    def test_delete(self):
        self.table.insert("temp", 42)

        self.assertTrue(self.table.delete("temp"))
        self.assertFalse(self.table.contains("temp"))
        self.assertIsNone(self.table.search("temp"))
        self.assertEqual(len(self.table), 0)
        self.assertFalse(self.table.delete("temp"))

if __name__ == "__main__":
    unittest.main(verbosity=2)