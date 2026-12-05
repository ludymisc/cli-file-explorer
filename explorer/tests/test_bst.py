import unittest
from explorer.ds.bst import BST


class TestBST(unittest.TestCase):

    def setUp(self):
        self.tree = BST()

    def test_empty_tree(self):
        self.assertEqual(len(self.tree), 0)
        self.assertEqual(self.tree.height(), 0)
        self.assertIsNone(self.tree.search(10))
        self.assertFalse(self.tree.contains(10))

    def test_insert_and_search(self):
        self.tree.insert(10, "A")
        self.tree.insert(5, "B")
        self.tree.insert(15, "C")

        self.assertEqual(self.tree.search(10), "A")
        self.assertEqual(self.tree.search(5), "B")
        self.assertEqual(self.tree.search(15), "C")

    def test_duplicate_key(self):
        self.tree.insert(10, "Old")
        self.tree.insert(10, "New")

        self.assertEqual(len(self.tree), 1)
        self.assertEqual(self.tree.search(10), "New")

    def test_contains(self):
        self.tree.insert(10)

        self.assertTrue(self.tree.contains(10))
        self.assertFalse(self.tree.contains(99))

    def test_sorted_insert_1000(self):
        for number in range(1, 1001):
            self.tree.insert(number, number)

        self.assertEqual(len(self.tree), 1000)
        self.assertEqual(self.tree.height(), 1000)
        self.assertEqual(self.tree.search(500), 500)

    def test_inorder(self):
        for number in [50, 30, 70, 20, 40, 60, 80]:
            self.tree.insert(number)

        self.assertEqual(
            self.tree.inorder(),
            [
                (20, None),
                (30, None),
                (40, None),
                (50, None),
                (60, None),
                (70, None),
                (80, None)
            ]
        )

    def test_min_max(self):
        for number in [50, 30, 70, 20, 80]:
            self.tree.insert(number)

        self.assertEqual(self.tree.min(), 20)
        self.assertEqual(self.tree.max(), 80)

    def test_delete_leaf(self):
        self.tree.insert(10)
        self.tree.insert(5)

        self.assertTrue(self.tree.delete(5))
        self.assertFalse(self.tree.contains(5))

    def test_delete_one_child(self):
        for number in [10, 5, 3]:
            self.tree.insert(number)

        self.assertTrue(self.tree.delete(5))
        self.assertTrue(self.tree.contains(3))
        self.assertFalse(self.tree.contains(5))

    def test_delete_two_children(self):
        for number in [50, 30, 70, 20, 40, 60, 80]:
            self.tree.insert(number)

        self.assertTrue(self.tree.delete(50))
        self.assertFalse(self.tree.contains(50))

        self.assertEqual(
            self.tree.inorder(),
            [(20, None), (30, None), (40, None),
             (60, None), (70, None), (80, None)]
        )

    def test_delete_root(self):
        self.tree.insert(10)

        self.assertTrue(self.tree.delete(10))
        self.assertIsNone(self.tree.root)
        self.assertEqual(len(self.tree), 0)

    def test_delete_missing(self):
        self.tree.insert(10)

        self.assertFalse(self.tree.delete(99))
        self.assertEqual(len(self.tree), 1)


    if __name__ == "__main__":
        print("RUNNING UNIT TESTS")
        unittest.main(verbosity=2)