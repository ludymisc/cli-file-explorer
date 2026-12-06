DIR = "dir"
FILE = "file"
LINK = "link"


class Node:
    """Satu entitas di file system: folder, file, atau symlink."""

    def __init__(self, node_id, name, node_type, parent=None, size=0, target=None):
        self.id = node_id
        self.name = name
        self.type = node_type
        self.parent = parent    
        self.size = size        
        self.target = target    
        self.children = None    