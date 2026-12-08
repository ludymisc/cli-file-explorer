from explorer.core.node import DIR, LINK

OK = "ok"
BROKEN = "broken"
CYCLE = "cycle"

class _Vertex:
    def __init__(self, node):
        self.node = node
        self.parent_id = None
        self.children = []       
        self.target_path = None  

class DirectedGraph:
    def __init__(self, path_index):
        self.path_index = path_index  
        self.vertices = []

    def add_node(self, node):
        while len(self.vertices) <= node.id:
            self.vertices.append(None)
        self.vertices[node.id] = _Vertex(node)

    def _vertex(self, node_id):
        if 0 <= node_id < len(self.vertices):
            return self.vertices[node_id]
        return None

    def get_node(self, node_id):
        vertex = self._vertex(node_id)

        if vertex is None:
            return None

        return vertex.node

    def add_contains(self, parent_id, child_id):
        self.vertices[parent_id].children.append(child_id)
        self.vertices[child_id].parent_id = parent_id

    def add_link(self, link_id, target_path):
        self.vertices[link_id].target_path = target_path

    def _target_id(self, vertex):
        node = self.path_index.search(vertex.target_path)

        if node is None:
            return None

        if self._vertex(node.id) is None:
            return None

        return node.id

    def neighbors(self, node_id):
        vertex = self._vertex(node_id)

        if vertex is None:
            return []

        if vertex.node.type == LINK:
            target_id = self._target_id(vertex)

            if target_id is None:
                return []

            return [target_id]

        return list(vertex.children)

    def remove_node(self, node_id):
        vertex = self._vertex(node_id)

        if vertex is None or vertex.node.type == DIR:
            return False

        if vertex.parent_id is not None:
            self.vertices[vertex.parent_id].children.remove(node_id)

        self.vertices[node_id] = None
        return True

    def resolve(self, link_id):
        # Ikuti rantai link sampai ujung. Hasil: (status, node tujuan).
        visited = []
        vertex = self.vertices[link_id]

        while vertex.node.type == LINK:
            if vertex.node.id in visited:
                return CYCLE, None

            visited.append(vertex.node.id)

            target_id = self._target_id(vertex)

            if target_id is None:
                return BROKEN, None

            vertex = self.vertices[target_id]

        return OK, vertex.node

    def _sorted_children(self, folder_id):
        children = self.vertices[folder_id].children
        return sorted(
            children,
            key=lambda child_id: self.vertices[child_id].node.name
        )

    def traverse(self, start_id, follow_links=False):
        # DFS iteratif. Hasil: list (depth, node, mark).
        # mark bernilai None, BROKEN, atau CYCLE.
        result = []
        path = []  
        stack = [(start_id, 0, False)]  

        while len(stack) > 0:
            node_id, depth, leaving = stack.pop()

            if leaving:
                path.pop()
                continue

            node = self.vertices[node_id].node
            mark = None
            folder = None

            if node.type == DIR:
                folder = node

            elif node.type == LINK:
                status, target = self.resolve(node_id)

                if status != OK:
                    mark = status
                elif follow_links and target.type == DIR:
                    folder = target

            if folder is not None and folder.id in path:
                mark = CYCLE
                folder = None

            result.append((depth, node, mark))

            if folder is not None:
                path.append(folder.id)
                stack.append((folder.id, depth, True))

                for child_id in reversed(self._sorted_children(folder.id)):
                    stack.append((child_id, depth + 1, False))

        return result