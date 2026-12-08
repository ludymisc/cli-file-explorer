"""CLI file explorer in-memory.

Jalankan:  python -m explorer.cli [--order N] [--script FILE]
"""

import argparse
import shlex
import sys

from explorer.core.errors import FsError, InvalidArgumentError
from explorer.core.node import DIR, LINK
from explorer.core.vfs import VFS, FILE
from explorer.ds.graph import OK, BROKEN, CYCLE

HELP = """\
Perintah:
  mkdir <name>                  buat folder (nama duplikat ditolak)
  touch <name> --size <n>       buat file berukuran n (default 0)
  cd <path>                     pindah folder ('/', '..', relatif, link ke folder)
  ls [path]                     isi folder, urut nama
  stat <path>                   info node (lookup lewat hash table)
  ln <target> <name>            buat symlink <name> -> <target>
  tree [path] [--follow-links]  tampilkan pohon; cycle tidak membuat infinite loop
  find --size <min>..<max>      cari file dengan min <= size <= max (inklusif)
  rm <name>                     hapus file atau link, perbarui semua index
  pwd                           folder saat ini
  info                          statistik index (tinggi BST, order B-tree, dll)
  help                          tampilkan bantuan ini
  exit | quit                   keluar"""

MARK_TEXT = {BROKEN: "[BROKEN]", CYCLE: "[CYCLE]"}


class CLI:
    def __init__(self, vfs, out=print):
        self.vfs = vfs
        self.out = out
        self.commands = {
            "mkdir": self.cmd_mkdir,
            "touch": self.cmd_touch,
            "cd": self.cmd_cd,
            "ls": self.cmd_ls,
            "stat": self.cmd_stat,
            "ln": self.cmd_ln,
            "tree": self.cmd_tree,
            "find": self.cmd_find,
            "rm": self.cmd_rm,
            "pwd": self.cmd_pwd,
            "info": self.cmd_info,
            "help": self.cmd_help,
        }

    def prompt(self):
        return "explorer:%s$ " % self.vfs.pwd()

    def execute(self, line):
        line = line.strip()

        if line == "" or line.startswith("#"):
            return True

        try:
            tokens = shlex.split(line)
        except ValueError as e:
            self.out("error: %s" % e)
            return True

        name, args = tokens[0], tokens[1:]

        if name in ("exit", "quit"):
            return False

        handler = self.commands.get(name)

        if handler is None:
            self.out("error: perintah tidak dikenal '%s' (ketik 'help')" % name)
            return True

        try:
            handler(args)
        except FsError as e:
            self.out("%s: %s" % (name, e))

        return True

    def _describe(self, node, show_status=True):
        if node.type == DIR:
            return node.name + "/"

        if node.type == LINK:
            text = "%s -> %s" % (node.name, node.target)
            if show_status:
                status, _ = self.vfs.link_status(node)
                if status != OK:
                    text += " " + MARK_TEXT[status]
            return text

        return node.name

    def _expect(self, args, count, usage):
        if len(args) != count:
            raise InvalidArgumentError("penggunaan: %s" % usage)

    def cmd_mkdir(self, args):
        self._expect(args, 1, "mkdir <name>")
        self.vfs.mkdir(args[0])

    def cmd_touch(self, args):
        usage = "touch <name> --size <n>"
        name = None
        size = 0
        i = 0

        while i < len(args):
            arg = args[i]

            if arg == "--size":
                if i + 1 >= len(args):
                    raise InvalidArgumentError("penggunaan: %s" % usage)
                size = self._parse_int(args[i + 1])
                i += 2
            elif arg.startswith("--size="):
                size = self._parse_int(arg[len("--size="):])
                i += 1
            elif name is None:
                name = arg
                i += 1
            else:
                raise InvalidArgumentError("penggunaan: %s" % usage)

        if name is None:
            raise InvalidArgumentError("penggunaan: %s" % usage)

        self.vfs.touch(name, size)

    def _parse_int(self, text):
        try:
            value = int(text)
        except ValueError:
            raise InvalidArgumentError("'%s' bukan bilangan bulat" % text)

        if value < 0:
            raise InvalidArgumentError("size tidak boleh negatif")

        return value

    def cmd_cd(self, args):
        if len(args) > 1:
            raise InvalidArgumentError("penggunaan: cd <path>")
        self.vfs.cd(args[0] if args else "/")

    def cmd_ls(self, args):
        if len(args) > 1:
            raise InvalidArgumentError("penggunaan: ls [path]")

        for node in self.vfs.ls(args[0] if args else None):
            if node.type == FILE:
                self.out("%-30s %10d" % (self._describe(node), node.size))
            else:
                self.out(self._describe(node))

    def cmd_stat(self, args):
        self._expect(args, 1, "stat <path>")
        node = self.vfs.stat(args[0])

        self.out("  Path : %s" % node.path)
        self.out("  Nama : %s" % (node.name or "/"))
        self.out("  Tipe : %s" % node.type)
        self.out("  ID   : %d" % node.id)

        if node.type == FILE:
            self.out("  Size : %d" % node.size)
        elif node.type == DIR:
            self.out("  Isi  : %d item" % len(node.entries))
        else:
            status, target = self.vfs.link_status(node)
            self.out("  Link : %s" % node.target)
            if status == OK:
                self.out("  Status: ok -> %s (%s)" % (target.path, target.type))
            else:
                self.out("  Status: %s" % status)

    def cmd_ln(self, args):
        self._expect(args, 2, "ln <target> <name>")
        self.vfs.ln(args[0], args[1])

    def cmd_tree(self, args):
        follow = False
        path = None

        for arg in args:
            if arg == "--follow-links":
                follow = True
            elif path is None:
                path = arg
            else:
                raise InvalidArgumentError("penggunaan: tree [path] [--follow-links]")

        entries = self.vfs.tree(path, follow)
        is_last = self._last_siblings(entries)
        last_at_depth = {}

        for i in range(len(entries)):
            depth, node, mark = entries[i]

            if depth == 0:
                line = node.path
            else:
                prefix = ""
                for d in range(1, depth):
                    prefix += "    " if last_at_depth[d] else "│   "
                prefix += "└── " if is_last[i] else "├── "
                line = prefix + self._describe(node, show_status=False)

            if mark is not None:
                line += " " + MARK_TEXT[mark]

            last_at_depth[depth] = is_last[i]
            self.out(line)

    def _last_siblings(self, entries):
        is_last = [False] * len(entries)
        has_next = {}

        for i in range(len(entries) - 1, -1, -1):
            depth = entries[i][0]
            is_last[i] = not has_next.get(depth, False)
            has_next[depth] = True

            for d in list(has_next.keys()):
                if d > depth:
                    has_next[d] = False

        return is_last

    def cmd_find(self, args):
        usage = "find --size <min>..<max>"
        if len(args) == 2 and args[0] == "--size":
            spec = args[1]
        elif len(args) == 1 and args[0].startswith("--size="):
            spec = args[0][len("--size="):]
        else:
            raise InvalidArgumentError("penggunaan: %s" % usage)

        if ".." not in spec:
            raise InvalidArgumentError("penggunaan: %s" % usage)

        low_text, high_text = spec.split("..", 1)
        low = self._parse_int(low_text) if low_text != "" else 0
        high = self._parse_int(high_text) if high_text != "" else float("inf")

        nodes = self.vfs.find_size(low, high)

        for node in nodes:
            self.out("%10d  %s" % (node.size, node.path))

        self.out("%d file ditemukan (B-tree: %d node dikunjungi)"
                 % (len(nodes), self.vfs.last_btree_visited()))

    def cmd_rm(self, args):
        self._expect(args, 1, "rm <name>")
        self.vfs.rm(args[0])

    def cmd_pwd(self, args):
        self._expect(args, 0, "pwd")
        self.out(self.vfs.pwd())

    def cmd_info(self, args):
        self._expect(args, 0, "info")
        vfs = self.vfs
        self.out("  Entri hash table : %d (kapasitas %d)"
                 % (len(vfs.path_index), vfs.path_index.capacity))
        self.out("  Order B-tree     : %d" % vfs.size_index.order)
        self.out("  BST %-12s : %d item, tinggi %d"
                 % (vfs.pwd(), len(vfs.cwd.entries), vfs.cwd.entries.height()))

    def cmd_help(self, args):
        self.out(HELP)


def run(cli, stream, interactive):
    while True:
        if interactive:
            try:
                line = input(cli.prompt())
            except EOFError:
                print()
                break
            except KeyboardInterrupt:
                print()
                continue
        else:
            line = stream.readline()
            if line == "":
                break
            if line.strip() != "" and not line.strip().startswith("#"):
                print(cli.prompt() + line.rstrip("\n"))

        if not cli.execute(line):
            break


def main(argv=None):
    parser = argparse.ArgumentParser(description="CLI file explorer in-memory")
    parser.add_argument("--order", type=int, default=4,
                        help="order B-tree untuk index ukuran file (minimal 3, default 4)")
    parser.add_argument("--script", help="jalankan perintah dari file, satu per baris")
    opts = parser.parse_args(argv)

    try:
        vfs = VFS(btree_order=opts.order)
    except InvalidArgumentError as e:
        print("error: %s" % e)
        return 1

    cli = CLI(vfs)

    if opts.script:
        with open(opts.script, encoding="utf-8") as f:
            run(cli, f, interactive=False)
    elif sys.stdin.isatty():
        print("File explorer in-memory. Ketik 'help' untuk daftar perintah.")
        run(cli, sys.stdin, interactive=True)
    else:
        run(cli, sys.stdin, interactive=False)

    return 0


if __name__ == "__main__":
    sys.exit(main())