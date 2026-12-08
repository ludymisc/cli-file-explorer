import random
import unittest

from explorer.core.errors import InvalidArgumentError
from explorer.ds.btree import BTree

ORDERS = [3, 4, 16, 128]


def sizes(node):
    result = []
    for entry in node.entries:
        result.append(entry.key[0])
    return result


def count_nodes(node):
    total = 1
    for child in node.children:
        total += count_nodes(child)
    return total


def collect_inorder(node):
    # Kumpulkan semua key dengan urutan in-order.
    result = []

    if node.is_leaf():
        for entry in node.entries:
            result.append(entry.key)
        return result

    for i, child in enumerate(node.children):
        result.extend(collect_inorder(child))
        if i < len(node.entries):
            result.append(node.entries[i].key)

    return result


def collect_leaf_depths(node, depth):
    # Kumpulkan kedalaman semua daun.
    if node.is_leaf():
        return [depth]

    result = []
    for child in node.children:
        result.extend(collect_leaf_depths(child, depth + 1))
    return result


def required_visits(node, min_size, max_size):
    # Jumlah node yang menurut key pemisah mungkin berisi hasil.
    total = 1

    for i, child in enumerate(node.children):
        if i > 0:
            left = node.entries[i - 1].key
        else:
            left = None

        if i < len(node.entries):
            right = node.entries[i].key
        else:
            right = None

        left_ok = (left is None) or (left[0] <= max_size)
        right_ok = (right is None) or (right[0] >= min_size)

        if left_ok and right_ok:
            total += required_visits(child, min_size, max_size)

    return total


def random_tree(order, count, seed):
    # Isi tree dengan banyak size kembar. Hasil: (tree, list key).
    rng = random.Random(seed)
    keys = []

    for node_id in range(count):
        size = rng.randint(0, 50)
        keys.append((size, node_id))

    rng.shuffle(keys)

    tree = BTree(order)
    for size, node_id in keys:
        tree.insert(size, node_id)

    return tree, keys


class TestBTree(unittest.TestCase):

    def assert_valid(self, tree):
        # Periksa semua aturan B-Tree.
        in_order = collect_inorder(tree.root)
        depths = collect_leaf_depths(tree.root, 1)
        min_keys = (tree.order + 1) // 2 - 1

        self.assertEqual(len(set(depths)), 1)
        self.assertEqual(in_order, sorted(in_order))

        stack = [tree.root]
        while len(stack) > 0:
            node = stack.pop()

            self.assertLessEqual(len(node.entries), tree.order - 1)

            if node is not tree.root:
                self.assertGreaterEqual(len(node.entries), min_keys)

            if node.is_leaf() == False:
                self.assertEqual(len(node.children), len(node.entries) + 1)

            for child in node.children:
                stack.append(child)

        return len(in_order), depths[0]

    def test_order_3_first_split(self):
        tree = BTree(3)

        for i, size in enumerate([10, 20, 30]):
            tree.insert(size, i)

        self.assertEqual(sizes(tree.root), [20])

        child_sizes = []
        for child in tree.root.children:
            child_sizes.append(sizes(child))

        self.assertEqual(child_sizes, [[10], [30]])

    def test_order_3_height_grows_from_root(self):
        tree = BTree(3)

        for i, size in enumerate([10, 20, 30, 40, 50, 60, 70]):
            tree.insert(size, i)

        self.assertEqual(sizes(tree.root), [40])
        self.assertEqual(self.assert_valid(tree), (7, 3))

    def test_rules_hold_for_all_orders(self):
        for order in ORDERS:
            tree, keys = random_tree(order, 2000, seed=order)
            self.assertEqual(self.assert_valid(tree)[0], len(keys))

    def test_rules_hold_for_sorted_insert(self):
        for order in ORDERS:
            tree = BTree(order)

            for i in range(2000):
                tree.insert(i, i)

            self.assertEqual(self.assert_valid(tree)[0], 2000)

    def test_order_below_3_rejected(self):
        with self.assertRaises(InvalidArgumentError):
            BTree(2)

    def test_same_size_on_both_sides_of_separator(self):
        tree = BTree(3)

        for node_id in [3, 5, 7]:
            tree.insert(20, node_id)

        self.assertEqual(tree.root.entries[0].key, (20, 5))
        self.assertEqual(tree.range_search(20, 20),
                         [(20, 3), (20, 5), (20, 7)])
        self.assertEqual(tree.last_visited, 3)

    def test_range_search_matches_brute_force(self):
        rng = random.Random(7)

        for order in ORDERS:
            tree, keys = random_tree(order, 1000, seed=order)
            alive = set(keys)

            sample = rng.sample(keys, 300)
            for key in sample:
                self.assertTrue(tree.delete(key[0], key[1]))
                alive.remove(key)

            for i in range(300):
                low = rng.randint(-5, 55)
                high = rng.randint(low, 55)

                expected = []
                for k in alive:
                    if low <= k[0] <= high:
                        expected.append(k)
                expected.sort()

                self.assertEqual(tree.range_search(low, high), expected)

    def test_pruning_visits_only_required_nodes(self):
        rng = random.Random(11)

        for order in ORDERS:
            tree, keys = random_tree(order, 1000, seed=order)

            for i in range(300):
                low = rng.randint(-5, 55)
                high = rng.randint(low, 55)

                tree.range_search(low, high)

                expected = required_visits(tree.root, low, high)
                self.assertEqual(tree.last_visited, expected)

    def test_last_visited_counts_nodes_not_keys(self):
        tree = BTree(128)

        for i in range(100):
            tree.insert(i, i)

        result = tree.range_search(0, 99)
        self.assertEqual(len(result), 100)
        self.assertEqual(tree.last_visited, 1)

    def test_last_visited_full_and_narrow_range(self):
        tree = BTree(3)

        for i in range(500):
            tree.insert(i, i)

        total = count_nodes(tree.root)

        tree.range_search(0, 499)
        self.assertEqual(tree.last_visited, total)

        tree.range_search(10, 12)
        self.assertLess(tree.last_visited, total)

        first = tree.last_visited
        tree.range_search(10, 12)
        self.assertEqual(tree.last_visited, first)

    def test_deleted_key_stays_hidden_after_splits(self):
        tree = BTree(3)
        tree.insert(10, 1)
        self.assertTrue(tree.delete(10, 1))

        for i in range(2, 100):
            tree.insert(i, i)

        result = tree.range_search(0, 100)
        self.assertNotIn((10, 1), result)

    def test_delete_missing_or_twice(self):
        tree = BTree(3)
        tree.insert(10, 1)

        self.assertFalse(tree.delete(10, 2))
        self.assertTrue(tree.delete(10, 1))
        self.assertFalse(tree.delete(10, 1))

    def test_duplicate_rejected_and_deleted_revived(self):
        tree = BTree(3)

        self.assertTrue(tree.insert(10, 1))
        self.assertFalse(tree.insert(10, 1))

        tree.delete(10, 1)
        self.assertTrue(tree.insert(10, 1))

        self.assertEqual(tree.range_search(10, 10), [(10, 1)])

    def test_empty_tree_and_reversed_range(self):
        tree = BTree(3)

        self.assertEqual(tree.range_search(0, 100), [])

        tree.insert(10, 1)

        self.assertEqual(tree.range_search(20, 5), [])
        self.assertEqual(tree.last_visited, 0)


if __name__ == "__main__":
    print("RUNNING UNIT TESTS")
    unittest.main(verbosity=2)