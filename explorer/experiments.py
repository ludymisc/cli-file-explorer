"""Eksperimen struktur data.

Jalankan dari root project:  python -m explorer.experiment

Eksperimen 1: insert 1.000 nama (terurut vs acak) -> tinggi BST dan node dikunjungi.
Eksperimen 2: find --size min..max pada B-tree order 3, 16, 128 -> node dikunjungi.

Semua data dimasukkan lewat VFS (touch), jadi yang diukur adalah struktur yang
sama dengan yang dipakai CLI. File bst.py dan btree.py tidak diubah.
"""

import bisect
import math
import random
import sys

from explorer.core.vfs import VFS

SEED = 2026

# Eksperimen 1: BST

def visited_on_search(bst, key):
    # Jumlah node yang dilewati search(key): jalur yang sama dengan BST.search.
    current = bst.root
    visited = 0

    while current is not None:
        visited += 1
        if key < current.key:
            current = current.left
        elif key > current.key:
            current = current.right
        else:
            return visited

    raise AssertionError("key tidak ditemukan: %r" % key)


def bst_measure(names):
    vfs = VFS()
    vfs.mkdir("folder")

    for name in names:
        vfs.touch("folder/" + name, 1)

    bst = vfs.stat("folder").entries
    counts = [visited_on_search(bst, name) for name in names]
    height = bst.height()

    assert len(bst) == len(names)
    assert max(counts) == height          # node terdalam = tinggi pohon
    assert [k for k, _ in bst.inorder()] == sorted(names)

    return {
        "height": height,
        "avg": sum(counts) / len(counts),
        "max": max(counts),
        "total": sum(counts),
    }


def experiment_bst(n=1000, trials=10):
    names = ["file%04d" % i for i in range(1, n + 1)]
    sorted_result = bst_measure(names)

    random_results = []
    for t in range(trials):
        shuffled = names[:]
        random.Random(SEED + t).shuffle(shuffled)
        random_results.append(bst_measure(shuffled))

    return n, sorted_result, random_results

def print_bst(n, sorted_result, random_results):
    heights = [r["height"] for r in random_results]
    avgs = [r["avg"] for r in random_results]
    maxs = [r["max"] for r in random_results]
    totals = [r["total"] for r in random_results]
    k = len(random_results)

    print("## Eksperimen 1 - BST, insert %d nama\n" % n)
    print("| Urutan insert | Tinggi BST | Rata-rata node dikunjungi per search | Terburuk | Total node dikunjungi (%d search) |" % n)
    print("|---|---|---|---|---|")
    print("| Terurut | %d | %.1f | %d | %d |" % (
        sorted_result["height"], sorted_result["avg"], sorted_result["max"], sorted_result["total"]))
    print("| Acak (rata-rata %d percobaan) | %.1f | %.1f | %.1f | %.0f |" % (
        k, sum(heights) / k, sum(avgs) / k, sum(maxs) / k, sum(totals) / k))
    print("| Acak (rentang min-maks) | %d-%d | %.1f-%.1f | %d-%d | %d-%d |" % (
        min(heights), max(heights), min(avgs), max(avgs),
        min(maxs), max(maxs), min(totals), max(totals)))
    print("Rasio terurut / acak: tinggi %.1fx, rata-rata node dikunjungi %.1fx\n" % (
        sorted_result["height"] / (sum(heights) / k), sorted_result["avg"] / (sum(avgs) / k)))

# Eksperimen 2: B-tree

def btree_shape(tree):
    nodes = 0
    stack = [tree.root]

    while stack:
        node = stack.pop()
        nodes += 1
        stack.extend(node.children)

    height = 1
    node = tree.root
    while not node.is_leaf():
        node = node.children[0]
        height += 1

    return nodes, height


def build_vfs(order, sizes):
    vfs = VFS(btree_order=order)
    for i, size in enumerate(sizes):
        vfs.touch("f%05d" % i, size)
    return vfs


def experiment_btree(n, orders=(3, 16, 128), max_size=100000, queries_per_width=200):
    rng = random.Random(SEED)
    sizes = [rng.randint(0, max_size) for _ in range(n)]

    widths = [0, 100, 1000, 10000, max_size]
    queries = {}
    for w in widths:
        queries[w] = [rng.randint(0, max_size - w) for _ in range(queries_per_width)]

    sorted_sizes = sorted(sizes)
    results = {}
    for order in orders:
        vfs = build_vfs(order, sizes)
        nodes, height = btree_shape(vfs.size_index)
        row = {"nodes": nodes, "height": height, "widths": {}}

        for w in widths:
            visited = 0
            found = 0
            for lo in queries[w]:
                found_nodes = vfs.find_size(lo, lo + w)
                visited += vfs.last_btree_visited()
                found += len(found_nodes)
                expected = (bisect.bisect_right(sorted_sizes, lo + w)
                            - bisect.bisect_left(sorted_sizes, lo))
                assert len(found_nodes) == expected     # hasil harus sama dengan brute force

            row["widths"][w] = (visited / queries_per_width, found / queries_per_width)

        results[order] = row

    return sizes, widths, results


def print_btree(n, widths, results, max_size=100000):
    orders = sorted(results)
    print("## Eksperimen 2 - B-tree, %d file, ukuran acak 0..%d\n" % (n, max_size))

    print("Bentuk B-tree:\n")
    print("| Order | Tinggi (level) | Jumlah node |")
    print("|---|---|---|")
    for o in orders:
        print("| %d | %d | %d |" % (o, results[o]["height"], results[o]["nodes"]))
    print()

    print("Rata-rata node dikunjungi per `find --size min..max` (200 query acak per lebar rentang; kolom kanan = rata-rata file ditemukan):\n")
    head = "| Lebar rentang | File ditemukan |" + "".join(" Order %d |" % o for o in orders)
    print(head)
    print("|---|---|" + "---|" * len(orders))
    for w in widths:
        found = results[orders[0]]["widths"][w][1]
        cells = "".join(" %.1f |" % results[o]["widths"][w][0] for o in orders)
        label = "min = max" if w == 0 else ("%d (seluruh rentang)" % w if w == max_size else str(w))
        print("| %s | %.1f |%s" % (label, found, cells))
    print()


def main():
    n, sorted_result, random_results = experiment_bst(1000)
    print_bst(n, sorted_result, random_results)

    for n_files in (1000, 10000):
        _, widths, results = experiment_btree(n_files)
        print_btree(n_files, widths, results)


if __name__ == "__main__":
    sys.exit(main())