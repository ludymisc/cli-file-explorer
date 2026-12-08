from explorer.core.errors import (
    FsError,
    DuplicateFolderName,
    DuplicateFileName,
    MissingDirectory,
    DeleteFailure,
    NotADirError,
    IsADirError,
    InvalidNameError,
    InvalidArgumentError,
    LinkLoopError,
    PathNotFoundError,
)
from explorer.core.node import DIR, LINK
from explorer.ds.bst import BST
from explorer.ds.btree import BTree
from explorer.ds.graph import DirectedGraph, OK, BROKEN, CYCLE
from explorer.ds.hashTable import HashTable

FILE = "file"

def _error(error_class, detail):
    default = error_class().args[0].rstrip(".")
    return error_class("%s: %s" % (default, detail))

class FSNode:
    def __init__(self, node_id, name, node_type, path, size=0, target=None):
        self.id = node_id
        self.name = name
        self.type = node_type
        self.path = path
        self.size = size          
        self.target = target    
        self.entries = BST() if node_type == DIR else None 

    def __repr__(self):
        return "FSNode(%d, %r, %s)" % (self.id, self.path, self.type)

def _join(parent_path, name):
    if parent_path == "/":
        return "/" + name
    return parent_path + "/" + name

def _parts_to_path(parts):
    return "/" + "/".join(parts)

class VFS:
    def __init__(self, btree_order=4, hash_capacity=16):
        self.path_index = HashTable(hash_capacity)
        self.size_index = BTree(btree_order)
        self.graph = DirectedGraph(self.path_index)
        self.next_id = 0

        self.root = self._new_node("", DIR, "/")
        self.path_index.insert("/", self.root)
        self.graph.add_node(self.root)
        self.cwd = self.root

    def _new_node(self, name, node_type, path, size=0, target=None):
        node = FSNode(self.next_id, name, node_type, path, size, target)
        self.next_id += 1
        return node

    def _normalize(self, path):
        if path is None or path == "":
            path = "."

        if path.startswith("/"):
            parts = []
        else:
            parts = [p for p in self.cwd.path.split("/") if p != ""]

        for comp in path.split("/"):
            if comp == "" or comp == ".":
                continue
            if comp == "..":
                if len(parts) > 0:
                    parts.pop()
            else:
                parts.append(comp)

        return parts

    def _walk(self, parts, follow_last):
        node = self.root

        for i in range(len(parts)):
            if node.type != DIR:
                raise _error(NotADirError, "'%s'" % node.path)

            child_path = _join(node.path, parts[i])
            child = self.path_index.search(child_path)
            is_last = i == len(parts) - 1

            if child is None:
                if is_last:
                    raise _error(PathNotFoundError, "'%s'" % child_path)
                raise _error(MissingDirectory, "'%s'" % child_path)

            if child.type == LINK and (not is_last or follow_last):
                status, target = self.graph.resolve(child.id)

                if status == BROKEN:
                    raise _error(PathNotFoundError, "link '%s' -> '%s' rusak"
                                 % (child.path, child.target))
                if status == CYCLE:
                    raise _error(LinkLoopError, "'%s'" % child.path)

                child = target

            node = child

        return node

    def lookup(self, path, follow_last=False):
        parts = self._normalize(path)
        node = self.path_index.search(_parts_to_path(parts))

        if node is not None and not (follow_last and node.type == LINK):
            return node

        return self._walk(parts, follow_last)

    def _parent_and_name(self, path):
        parts = self._normalize(path)

        if len(parts) == 0:
            raise _error(InvalidNameError, "'%s'" % path)

        name = path.rstrip("/").split("/")[-1]
        self._validate_name(name)

        try:
            parent = self._walk(parts[:-1], follow_last=True)
        except PathNotFoundError:
            raise _error(MissingDirectory, "'%s'" % _parts_to_path(parts[:-1]))

        if parent.type != DIR:
            raise _error(NotADirError, "'%s'" % parent.path)

        return parent, parts[-1]

    def _validate_name(self, name):
        if name == "" or name == "." or name == "..":
            raise _error(InvalidNameError, "'%s'" % name)
        if "/" in name:
            raise _error(InvalidNameError, "nama tidak boleh mengandung '/'")

    def _attach(self, parent, node):
        parent.entries.insert(node.name, node)
        self.path_index.insert(node.path, node)
        self.graph.add_node(node)
        self.graph.add_contains(parent.id, node.id)

    def _check_duplicate(self, parent, name, error_class):
        if parent.entries.contains(name):
            raise _error(error_class, "'%s'" % _join(parent.path, name))

    def mkdir(self, path):
        parent, name = self._parent_and_name(path)
        self._check_duplicate(parent, name, DuplicateFolderName)

        node = self._new_node(name, DIR, _join(parent.path, name))
        self._attach(parent, node)
        return node

    def touch(self, path, size=0):
        if not isinstance(size, int) or isinstance(size, bool) or size < 0:
            raise _error(InvalidArgumentError, "size harus bilangan bulat >= 0")

        parent, name = self._parent_and_name(path)
        self._check_duplicate(parent, name, DuplicateFileName)

        node = self._new_node(name, FILE, _join(parent.path, name), size=size)
        self._attach(parent, node)
        self.size_index.insert(size, node.id)
        return node

    def ln(self, target, path):
        parent, name = self._parent_and_name(path)
        self._check_duplicate(parent, name, DuplicateFileName)

        target_path = self._canonical_target(target)
        node = self._new_node(name, LINK, _join(parent.path, name), target=target_path)
        self._attach(parent, node)
        self.graph.add_link(node.id, target_path)
        return node

    def _canonical_target(self, target):
        parts = self._normalize(target)

        if len(parts) == 0:
            return "/"

        try:
            parent = self._walk(parts[:-1], follow_last=True)
            if parent.type == DIR:
                return _join(parent.path, parts[-1])
        except FsError:
            pass

        return _parts_to_path(parts)

    def cd(self, path="/"):
        node = self.lookup(path, follow_last=True)

        if node.type != DIR:
            raise _error(NotADirError, "'%s'" % node.path)

        self.cwd = node
        return node

    def ls(self, path=None):
        node = self.lookup(path, follow_last=True)

        if node.type != DIR:
            return [node]

        return [value for _, value in node.entries.inorder()]

    def stat(self, path):
        return self.lookup(path, follow_last=False)

    def link_status(self, node):
        return self.graph.resolve(node.id)

    def tree(self, path=None, follow_links=False):
        start = self.lookup(path, follow_last=True)
        return self.graph.traverse(start.id, follow_links)

    def find_size(self, min_size, max_size):
        if min_size > max_size:
            raise _error(InvalidArgumentError,
                         "rentang tidak valid, min (%s) > max (%s)" % (min_size, max_size))

        result = []
        for size, node_id in self.size_index.range_search(min_size, max_size):
            node = self.graph.get_node(node_id)
            if node is not None:
                result.append(node)

        return result

    def last_btree_visited(self):
        return self.size_index.last_visited

    def rm(self, path):
        try:
            node = self.stat(path)
        except (PathNotFoundError, MissingDirectory):
            raise _error(DeleteFailure, "'%s'" % path)

        if node.type == DIR:
            raise _error(IsADirError, "'%s' (rm hanya untuk file atau link)" % node.path)

        parent_path = node.path.rsplit("/", 1)[0] or "/"
        parent = self.path_index.search(parent_path)

        parent.entries.delete(node.name)
        self.path_index.delete(node.path)
        if node.type == FILE:
            self.size_index.delete(node.size, node.id)
        self.graph.remove_node(node.id)
        return node

    def pwd(self):
        return self.cwd.path