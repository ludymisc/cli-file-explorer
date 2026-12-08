import io
import random
import unittest

from explorer.cli import CLI
from explorer.core.errors import (
    FsError, DuplicateFolderName, DuplicateFileName, MissingDirectory, DeleteFailure,
    NotADirError, IsADirError, InvalidNameError, InvalidArgumentError, LinkLoopError,
    PathNotFoundError,
)
from explorer.core.node import DIR, LINK
from explorer.core.vfs import VFS, FILE
from explorer.ds.graph import BROKEN, CYCLE


class TestVFS(unittest.TestCase):
    def setUp(self):
        self.vfs = VFS(btree_order=3)

    def test_order_btree_minimal_3(self):
        with self.assertRaises(InvalidArgumentError):
            VFS(btree_order=2)

    def test_mkdir_touch_duplikat_ditolak(self):
        self.vfs.mkdir("a")
        self.vfs.touch("f", 10)
        with self.assertRaises(DuplicateFolderName):
            self.vfs.mkdir("a")
        with self.assertRaises(DuplicateFolderName):
            self.vfs.mkdir("f")
        with self.assertRaises(DuplicateFileName):
            self.vfs.touch("a", 1)
        with self.assertRaises(DuplicateFileName):
            self.vfs.ln("/x", "f")

    def test_nama_tidak_valid(self):
        for name in ("", ".", "..", "a/.."):
            with self.assertRaises(InvalidNameError):
                self.vfs.mkdir(name)

    def test_semua_error_turunan_fserror(self):
        for cls in (DuplicateFolderName, DuplicateFileName, MissingDirectory, DeleteFailure,
                    NotADirError, IsADirError, InvalidNameError, InvalidArgumentError,
                    LinkLoopError, PathNotFoundError):
            self.assertTrue(issubclass(cls, FsError))

    def test_ls_urut_nama(self):
        for name in ["m", "c", "x", "a", "q"]:
            self.vfs.touch(name, 1)
        self.vfs.mkdir("b")
        self.assertEqual([n.name for n in self.vfs.ls()], ["a", "b", "c", "m", "q", "x"])

    def test_cd_relatif_absolut_dan_link(self):
        self.vfs.mkdir("a")
        self.vfs.mkdir("a/b")
        self.vfs.cd("a/b")
        self.assertEqual(self.vfs.pwd(), "/a/b")
        self.vfs.cd("../..")
        self.assertEqual(self.vfs.pwd(), "/")
        self.vfs.ln("/a/b", "lb")
        self.vfs.cd("lb")
        self.assertEqual(self.vfs.pwd(), "/a/b")
        self.vfs.cd("/")
        self.vfs.touch("f", 1)
        with self.assertRaises(NotADirError):
            self.vfs.cd("f")
        with self.assertRaises(PathNotFoundError):
            self.vfs.cd("tidak_ada")
        with self.assertRaises(MissingDirectory):
            self.vfs.touch("tidak_ada/x", 1)
        with self.assertRaises(MissingDirectory):
            self.vfs.stat("tidak_ada/x")

    def test_stat_lewat_link_di_tengah_path(self):
        self.vfs.mkdir("a")
        self.vfs.touch("a/f", 7)
        self.vfs.ln("a", "la")
        self.assertEqual(self.vfs.stat("/la/f").path, "/a/f")
        self.assertEqual(self.vfs.stat("la").type, LINK)

    def test_link_broken_dan_cycle(self):
        self.vfs.ln("/nope", "dead")
        self.vfs.ln("l2", "l1")
        self.vfs.ln("l1", "l2")
        self.vfs.ln("self", "self")
        self.assertEqual(self.vfs.link_status(self.vfs.stat("dead"))[0], BROKEN)
        self.assertEqual(self.vfs.link_status(self.vfs.stat("l1"))[0], CYCLE)
        self.assertEqual(self.vfs.link_status(self.vfs.stat("self"))[0], CYCLE)
        with self.assertRaises(LinkLoopError):
            self.vfs.cd("l1")
        with self.assertRaises(PathNotFoundError):
            self.vfs.cd("dead")

    def test_tree_follow_links_berhenti_saat_cycle(self):
        self.vfs.mkdir("a")
        self.vfs.mkdir("a/b")
        self.vfs.ln("/a", "a/b/up")  
        self.vfs.ln("/a/b", "a/down")    
        result = self.vfs.tree("/", follow_links=True)
        cycles = [n.path for _, n, m in result if m == CYCLE]
        self.assertIn("/a/b/up", cycles)
        self.assertLess(len(result), 20)

    def test_find_inklusif(self):
        for i, size in enumerate([5, 10, 10, 20, 30]):
            self.vfs.touch("f%d" % i, size)
        sizes = [n.size for n in self.vfs.find_size(10, 20)]
        self.assertEqual(sizes, [10, 10, 20])
        with self.assertRaises(InvalidArgumentError):
            self.vfs.find_size(20, 10)
        with self.assertRaises(InvalidArgumentError):
            self.vfs.touch("neg", -1)

    def test_rm_memperbarui_semua_index(self):
        self.vfs.mkdir("d")
        self.vfs.touch("d/f", 42)
        self.vfs.ln("/d/f", "lf")
        node = self.vfs.stat("/d/f")
        self.vfs.rm("d/f")

        self.assertIsNone(self.vfs.path_index.search("/d/f"))
        self.assertFalse(self.vfs.stat("d").entries.contains("f"))
        self.assertEqual(self.vfs.find_size(42, 42), [])
        self.assertIsNone(self.vfs.graph.get_node(node.id))
        self.assertNotIn(node.id, self.vfs.graph.vertices[self.vfs.stat("d").id].children)
        self.assertEqual(self.vfs.link_status(self.vfs.stat("lf"))[0], BROKEN)

        self.vfs.rm("lf")
        self.assertIsNone(self.vfs.path_index.search("/lf"))
        with self.assertRaises(IsADirError):
            self.vfs.rm("d")
        with self.assertRaises(DeleteFailure):
            self.vfs.rm("lf")
        with self.assertRaises(DeleteFailure):
            self.vfs.rm("nope/x")

    def test_acak_find_sama_dengan_brute_force(self):
        for order in (3, 4, 5, 8):
            vfs = VFS(btree_order=order)
            rng = random.Random(order)
            alive = {}
            for step in range(600):
                if alive and rng.random() < 0.35:
                    name = rng.choice(list(alive))
                    vfs.rm(name)
                    del alive[name]
                else:
                    name = "f%d" % step
                    size = rng.randint(0, 200)
                    vfs.touch(name, size)
                    alive[name] = size
                lo = rng.randint(0, 200)
                hi = rng.randint(lo, 220)
                got = sorted((n.size, n.name) for n in vfs.find_size(lo, hi))
                want = sorted((s, n) for n, s in alive.items() if lo <= s <= hi)
                self.assertEqual(got, want)
            self.assertEqual(len(vfs.path_index), len(alive) + 1)
            self.assertEqual(len(vfs.root.entries), len(alive))


class TestCLI(unittest.TestCase):
    def run_lines(self, *lines):
        buf = io.StringIO()
        cli = CLI(VFS(), out=lambda s: buf.write(s + "\n"))
        for line in lines:
            cli.execute(line)
        return buf.getvalue()

    def test_alur_dasar(self):
        out = self.run_lines("mkdir docs", "touch 'my file.txt' --size 3", "ls")
        self.assertIn("docs/", out)
        self.assertIn("my file.txt", out)

    def test_error_tidak_menghentikan_cli(self):
        out = self.run_lines("cd nope", "foo", "touch x --size abc", "find --size 1-2")
        self.assertIn("cd:", out)
        self.assertIn("tidak dikenal", out)
        self.assertIn("bukan bilangan bulat", out)
        self.assertIn("penggunaan", out)

    def test_find_dan_tree_output(self):
        out = self.run_lines("touch a --size 5", "touch b --size 50", "ln . me",
                             "find --size 1..10", "tree --follow-links")
        self.assertIn("1 file ditemukan", out)
        self.assertIn("me -> / [CYCLE]", out)


if __name__ == "__main__":
    unittest.main()