from explorer.core.errors import InvalidArgumentError


class _Entry:
    def __init__(self, key):
        self.key = key        
        self.deleted = False  


class _BTreeNode:
    def __init__(self):
        self.entries = []   
        self.children = []  

    def is_leaf(self):
        return len(self.children) == 0


class BTree:
    def __init__(self, order):
        if order < 3:
            raise InvalidArgumentError("Order B-Tree minimal 3")

        self.order = order
        self.root = _BTreeNode()
        self.last_visited = 0  

    def _find_index(self, entries, key):
        # Cari posisi pertama yang key-nya >= key (linear scan).
        i = 0

        while i < len(entries) and entries[i].key < key:
            i += 1

        return i

    def insert(self, size, node_id):
        # True jika masuk, False jika key sudah ada dan masih aktif.
        inserted = self._insert(self.root, (size, node_id))

        if len(self.root.entries) == self.order: 
            new_root = _BTreeNode()
            new_root.children.append(self.root)
            self.root = new_root
            self._split_child(new_root, 0)

        return inserted

    def _insert(self, node, key):
        i = self._find_index(node.entries, key)

        if i < len(node.entries) and node.entries[i].key == key:
            if node.entries[i].deleted == False:
                return False

            node.entries[i].deleted = False  #
            return True

        if node.is_leaf():
            node.entries.insert(i, _Entry(key))
            return True

        inserted = self._insert(node.children[i], key)

        if len(node.children[i].entries) == self.order:  
            self._split_child(node, i)

        return inserted

    def _split_child(self, parent, index):
        # Pecah anak ke-index; entry tengahnya naik ke parent.
        left = parent.children[index]
        right = _BTreeNode()
        mid = len(left.entries) // 2
        middle = left.entries[mid]

        right.entries = left.entries[mid + 1:]
        left.entries = left.entries[:mid]

        if left.is_leaf() == False:
            right.children = left.children[mid + 1:]
            left.children = left.children[:mid + 1]

        parent.entries.insert(index, middle)
        parent.children.insert(index + 1, right)

    def delete(self, size, node_id):
        entry = self._find(self.root, (size, node_id))

        if entry is None:
            return False

        if entry.deleted == True:
            return False

        entry.deleted = True
        return True

    def _find(self, node, key):
        i = self._find_index(node.entries, key)

        if i < len(node.entries) and node.entries[i].key == key:
            return node.entries[i]

        if node.is_leaf():
            return None

        return self._find(node.children[i], key)

    def range_search(self, min_size, max_size):
        # List (size, node_id) dengan min_size <= size <= max_size.
        self.last_visited = 0
        result = []

        if min_size <= max_size:
            self._range(self.root, min_size, max_size, result)

        return result

    def _range(self, node, min_size, max_size, result):
        self.last_visited += 1  

        # Cari index pertama yang size-nya >= min_size.
        i = 0

        while i < len(node.entries) and node.entries[i].key[0] < min_size:
            i += 1

        while i < len(node.entries):
            if node.is_leaf() == False:
                self._range(node.children[i], min_size, max_size, result)

            entry = node.entries[i]

            if entry.key[0] > max_size:
                return  

            if entry.deleted == False:
                result.append(entry.key)

            i += 1

        if node.is_leaf() == False:
            self._range(node.children[i], min_size, max_size, result)