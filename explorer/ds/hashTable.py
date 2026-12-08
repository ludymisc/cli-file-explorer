
class HashTable:
    """Hash Table dengan separate chaining dan automatic resizing."""

    def __init__(self, capacity=16):
        if capacity <= 0:
            raise ValueError("Capacity must be greater than 0")

        self.capacity = capacity
        self.buckets = [[] for _ in range(capacity)]
        self.size = 0

    def _hash(self, key):
        if not isinstance(key, str):
            raise TypeError("Key must be a string")

        hash_value = 5381
        for c in key:
            hash_value = hash_value * 33 + ord(c)

        return hash_value % self.capacity

    def _resize(self):
        old_buckets = self.buckets

        self.capacity *= 2
        self.buckets = [[] for _ in range(self.capacity)]

        for bucket in old_buckets:
            for entry in bucket:
                index = self._hash(entry[0])
                self.buckets[index].append(entry)

    def insert(self, key, value=None):
        index = self._hash(key)
        bucket = self.buckets[index]

        for entry in bucket:
            if entry[0] == key:
                entry[1] = value
                return

        bucket.append([key, value])
        self.size += 1

        if self.size / self.capacity > 0.75:
            self._resize()

    def search(self, key):
        index = self._hash(key)
        bucket = self.buckets[index]

        for entry in bucket:
            if entry[0] == key:
                return entry[1]

        return None

    def contains(self, key):
        index = self._hash(key)
        bucket = self.buckets[index]

        for entry in bucket:
            if entry[0] == key:
                return True

        return False

    def delete(self, key):
        index = self._hash(key)
        bucket = self.buckets[index]

        for i in range(len(bucket)):
            if bucket[i][0] == key:
                bucket.pop(i)
                self.size -= 1
                return True

        return False

    def __len__(self):
        return self.size
