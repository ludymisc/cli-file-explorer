#Model/Blueprint BST
class _BSTNode:
    def __init__(self, key, value=None, left=None, right=None):
        self.key = key
        self.value = value
        self.left = left
        self.right = right

class BST:
    def __init__(self):
        self.root = None
        self.size = 0

    def insert(self, key, value=None):
        if self.root is None:
            self.root = _BSTNode(key, value)
            self.size += 1
            return

        current = self.root

        while True:
            if key < current.key:
                if current.left is None:
                    current.left = _BSTNode(key, value)
                    self.size += 1
                    return
                current = current.left

            elif key > current.key:
                if current.right is None:
                    current.right = _BSTNode(key, value)
                    self.size += 1
                    return
                current = current.right

            else:
                current.value = value
                return

    def search(self, key):
        current = self.root

        while current is not None:
            if key < current.key:
                current = current.left
            elif key > current.key:
                current = current.right
            else:
                return current.value

        return None

    def contains(self, key):
        current = self.root

        while current is not None:
            if key < current.key:
                current = current.left
            elif key > current.key:
                current = current.right
            else:
                return True

        return False

    def delete(self, key):
        parent = None
        current = self.root

        # Cari node yang akan dihapus
        while current is not None:
            if key < current.key:
                parent = current
                current = current.left
            elif key > current.key:
                parent = current
                current = current.right
            else:
                break

        if current is None:
            return False

        # Kasus 1: Node yang dihapus memiliki dua anak 
        if current.left is not None and current.right is not None:
            successor_parent = current
            successor = current.right

            while successor.left is not None:
                successor_parent = successor
                successor = successor.left

            current.key = successor.key
            current.value = successor.value

            parent = successor_parent
            current = successor

        # Kasus 2 dan 3: Node yang dihapus memiliki maksimal satu anak
        if current.left is not None:
            child = current.left
        else:
            child = current.right

        if parent is None:
            self.root = child
        elif parent.left is current:
            parent.left = child
        else:
            parent.right = child

        self.size -= 1
        return True

    def height(self):
        if self.root is None:
            return 0

        max_height = 0
        stack = [[self.root, 1]]

        while len(stack) > 0:
            node, depth = stack.pop()

            if depth > max_height:
                max_height = depth

            if node.left is not None:
                stack.append([node.left, depth + 1])

            if node.right is not None:
                stack.append([node.right, depth + 1])

        return max_height

    def inorder(self):
        result = []
        stack = []
        current = self.root

        while current is not None or len(stack) > 0:
            while current is not None:
                stack.append(current)
                current = current.left

            current = stack.pop()
            result.append((current.key, current.value))
            current = current.right

        return result

    def min(self):
        current = self.root

        if current is None:
            return None

        while current.left is not None:
            current = current.left

        return current.key

    def max(self):
        current = self.root

        if current is None:
            return None

        while current.right is not None:
            current = current.right

        return current.key

    def __len__(self):
        return self.size

