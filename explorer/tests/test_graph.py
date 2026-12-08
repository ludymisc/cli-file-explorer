import unittest

from explorer.core.node import DIR, FILE, LINK, Node
from explorer.ds.graph import BROKEN, CYCLE, OK, DirectedGraph
from explorer.ds.hashTable import HashTable


class CountingHashTable(HashTable):
    # HashTable yang menghitung berapa kali search() dipanggil
    def __init__(self):
        super().__init__()
        self.lookups = 0

    def search(self, key):
        self.lookups += 1
        return super().search(key)

class TestDirectedGraph(unittest.TestCase):

    def setUp(self):
        self.index = CountingHashTable()
        self.graph = DirectedGraph(self.index)
        self.next_id = 0
        self.root = self._create("/", "/", DIR)

    def _create(self, path, name, node_type, parent=None, target=None):
        node = Node(self.next_id, name, node_type,
                    parent=parent, target=target)
        self.next_id += 1
        self.graph.add_node(node)
        self.index.insert(path, node)
        return node

    def add(self, path, node_type, target=None):
        parent_path, name = path.rsplit("/", 1)

        if parent_path == "":
            parent = self.index.search("/")
        else:
            parent = self.index.search(parent_path)

        node = self._create(path, name, node_type, parent, target)
        self.graph.add_contains(parent.id, node.id)

        if node_type == LINK:
            self.graph.add_link(node.id, target)

        return node

    def delete(self, path):
        node = self.index.search(path)
        self.assertTrue(self.graph.remove_node(node.id))
        self.index.delete(path)

    def status(self, path):
        node = self.index.search(path)
        result = self.graph.resolve(node.id)
        return result[0]

    def tree(self, follow_links, start=None):
        if start is None:
            start = self.root

        result = []
        for depth, node, mark in self.graph.traverse(start.id, follow_links):
            result.append((depth, node.name, mark))
        return result

    def test_neighbors_and_search_node(self):
        docs = self.add("/docs", DIR)
        a = self.add("/docs/a", FILE)
        link = self.add("/s", LINK, "/docs/a")

        self.assertEqual(self.graph.neighbors(self.root.id),
                         [docs.id, link.id])
        self.assertEqual(self.graph.neighbors(docs.id), [a.id])
        self.assertEqual(self.graph.neighbors(link.id), [a.id])
        self.assertEqual(self.graph.neighbors(a.id), [])

        self.assertIs(self.graph.get_node(a.id), a)
        self.assertIsNone(self.graph.get_node(999))

    def test_delete_file_updates_parent(self):
        a = self.add("/a", FILE)
        self.delete("/a")

        self.assertEqual(self.graph.neighbors(self.root.id), [])
        self.assertIsNone(self.graph.get_node(a.id))
        self.assertFalse(self.graph.remove_node(a.id))

    def test_delete_folder_rejected(self):
        docs = self.add("/docs", DIR)

        self.assertFalse(self.graph.remove_node(docs.id))
        self.assertIs(self.graph.get_node(docs.id), docs)

    def test_deleted_target_leaves_broken_link(self):
        self.add("/a", FILE)
        link = self.add("/s", LINK, "/a")
        self.delete("/a")

        self.assertIs(self.graph.get_node(link.id), link)
        self.assertEqual(self.status("/s"), BROKEN)
        self.assertEqual(self.graph.neighbors(link.id), [])

    def test_recreated_target_is_ok_again(self):
        self.add("/a", FILE)
        self.add("/s", LINK, "/a")
        self.delete("/a")
        new_a = self.add("/a", FILE)

        link_node = self.index.search("/s")
        result = self.graph.resolve(link_node.id)

        self.assertEqual(result, (OK, new_a))

    def test_broken_chain(self):
        self.add("/f", FILE)
        self.add("/a", LINK, "/f")
        self.add("/b", LINK, "/a")

        self.assertEqual(self.status("/b"), OK)

        self.delete("/f")

        self.assertEqual(self.status("/a"), BROKEN)
        self.assertEqual(self.status("/b"), BROKEN)

    def test_link_loop_is_cycle(self):
        self.add("/f", FILE)
        self.add("/a", LINK, "/f")
        self.add("/b", LINK, "/a")
        self.delete("/a")
        self.add("/a", LINK, "/b")

        self.assertEqual(self.status("/a"), CYCLE)
        self.assertEqual(self.status("/b"), CYCLE)

        expected = [
            (0, "/", None),
            (1, "a", CYCLE),
            (1, "b", CYCLE),
            (1, "f", None)
        ]
        self.assertEqual(self.tree(True), expected)

    def test_delete_link_keeps_target(self):
        a = self.add("/a", FILE)
        self.add("/s", LINK, "/a")
        self.delete("/s")

        self.assertIs(self.graph.get_node(a.id), a)

    def test_link_to_ancestor_is_cycle(self):
        self.add("/docs", DIR)
        self.add("/docs/up", LINK, "/")

        expected = [
            (0, "/", None),
            (1, "docs", None),
            (2, "up", CYCLE)
        ]
        self.assertEqual(self.tree(True), expected)

    def test_cycle_when_starting_below_root(self):
        docs = self.add("/docs", DIR)
        self.add("/docs/up", LINK, "/")

        expected = [
            (0, "docs", None),
            (1, "up", None),
            (2, "docs", CYCLE)
        ]
        self.assertEqual(self.tree(True, docs), expected)

    def test_tree_without_follow_does_not_expand(self):
        self.add("/docs", DIR)
        self.add("/docs/a", FILE)
        self.add("/s", LINK, "/docs")

        expected = [
            (0, "/", None),
            (1, "docs", None),
            (2, "a", None),
            (1, "s", None)
        ]
        self.assertEqual(self.tree(False), expected)

    def test_two_links_to_same_folder_is_not_cycle(self):
        self.add("/docs", DIR)
        self.add("/docs/a", FILE)
        self.add("/x", LINK, "/docs")
        self.add("/y", LINK, "/docs")

        expected = [
            (0, "/", None),
            (1, "docs", None),
            (2, "a", None),
            (1, "x", None),
            (2, "a", None),
            (1, "y", None),
            (2, "a", None)
        ]
        self.assertEqual(self.tree(True), expected)

    def test_deep_folders_no_recursion_error(self):
        parent = self.root

        for i in range(2000):
            node = Node(self.next_id, "d", DIR, parent=parent)
            self.next_id += 1
            self.graph.add_node(node)
            self.graph.add_contains(parent.id, node.id)
            parent = node

        result = self.graph.traverse(self.root.id, True)
        self.assertEqual(len(result), 2001)

    def test_resolve_does_one_lookup_per_link(self):
        self.add("/f", FILE)

        previous = "/f"
        for i in range(500):
            self.add("/l" + str(i), LINK, previous)
            previous = "/l" + str(i)

        last = self.index.search(previous)
        self.index.lookups = 0

        result = self.graph.resolve(last.id)
        self.assertEqual(result[0], OK)
        self.assertEqual(self.index.lookups, 500)


if __name__ == "__main__":
    print("RUNNING UNIT TESTS")
    unittest.main(verbosity=2)