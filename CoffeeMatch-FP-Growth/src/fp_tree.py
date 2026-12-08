"""
Implementasi Manual Struktur Data FP-Tree dan Algoritma Mining FP-Growth.

Modul edukasi ini mengimplementasikan seluruh komponen inti algoritma FP-Growth
(Han, Pei, & Yin, 2000) secara lengkap tanpa ketergantungan pada library mining eksternal:
1. FPNode (nama item, counter, parent, children, dan pointer node_link).
2. HeaderTableEntry & Header Table untuk menelusuri lintas cabang (node-link traversal).
3. Konstruksi FP-Tree bertahap (merekam setiap langkah penambahan transaksi & perubahan counter).
4. Ekstraksi Conditional Pattern Base dari bawah ke atas Header Table.
5. Pembangunan Conditional FP-Tree beserta penyaringan Minimum Support.
6. Pencarian Frequent Itemset secara rekursif dari FP-Tree dan Conditional FP-Tree.
7. Ekspor struktur pohon ke format JSON dan diagram Mermaid (.mmd).
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import pandas as pd


class FPNode:
    """
    Representasi sebuah simpul (node) pada FP-Tree.

    Atribut
    -------
    node_id : str
        Identitas unik node (contoh: 'N0' untuk Root/NULL, 'N1', 'N2', dst.).
    item : Optional[str]
        Nama produk yang disimpan pada node (`None` untuk node Root/NULL).
    count : int
        Jumlah transaksi yang melewati prefix hingga node ini (`0` untuk Root/NULL).
    parent : Optional[FPNode]
        Referensi ke node induk (parent).
    children : Dict[str, FPNode]
        Dictionary terurut yang memetakan nama item anak ke objek `FPNode` anak.
    node_link : Optional[FPNode]
        Pointer berantai menuju node berikutnya yang memiliki nama item yang sama di cabang lain.
    """

    def __init__(
        self,
        node_id: str,
        item: Optional[str],
        count: int = 0,
        parent: Optional["FPNode"] = None,
    ) -> None:
        self.node_id: str = node_id
        self.item: Optional[str] = item
        self.count: int = count
        self.parent: Optional[FPNode] = parent
        self.children: Dict[str, FPNode] = {}
        self.node_link: Optional[FPNode] = None

    @property
    def label(self) -> str:
        """Label ringkas untuk visualisasi dan pencetakan teks."""
        if self.item is None:
            return "NULL"
        return f"{self.item} : {self.count}"

    def is_root(self) -> bool:
        """Memeriksa apakah node ini merupakan Root (NULL)."""
        return self.item is None


@dataclass
class HeaderTableEntry:
    """
    Entri pada Header Table FP-Tree untuk satu frequent item.

    Atribut
    -------
    item : str
        Nama produk.
    total_count : int
        Total frekuensi kemunculan item di dalam pohon.
    head : Optional[FPNode]
        Pointer ke kemunculan pertama node item tersebut pada FP-Tree.
    tail : Optional[FPNode]
        Pointer ke node terakhir dalam rantai `node_link` (mempercepat penyambungan link baru).
    """

    item: str
    total_count: int = 0
    head: Optional[FPNode] = None
    tail: Optional[FPNode] = None

    def append_node(self, node: FPNode) -> None:
        """Menambahkan node baru ke ujung rantai `node_link` pada Header Table."""
        if self.head is None:
            self.head = node
            self.tail = node
        else:
            assert self.tail is not None
            self.tail.node_link = node
            self.tail = node

    def iter_nodes(self) -> List[FPNode]:
        """Menelusuri seluruh node untuk item ini mengikuti pointer `node_link`."""
        nodes: List[FPNode] = []
        current = self.head
        while current is not None:
            nodes.append(current)
            current = current.node_link
        return nodes


@dataclass
class ConditionalTreeRecord:
    """Merekam detail lengkap pembentukan Conditional Pattern Base & Conditional FP-Tree suatu suffix item."""

    suffix_item: str
    suffix_count: int
    prefix_paths: List[Tuple[List[str], int]]
    raw_item_counts: Dict[str, int]
    surviving_item_counts: Dict[str, int]
    eliminated_item_counts: Dict[str, int]
    conditional_tree: "FPTree"
    generated_patterns: List[Tuple[List[str], int]] = field(default_factory=list)


class FPTree:
    """
    Struktur data Frequent Pattern Tree (FP-Tree) lengkap dengan Header Table,
    perekaman langkah konstruksi, ekstraksi Conditional Pattern Base, dan ekspor visual.
    """

    def __init__(self, ordered_frequent_items: List[str]) -> None:
        self._node_counter: int = 0
        self.root: FPNode = FPNode(node_id="N0", item=None, count=0, parent=None)
        self.ordered_items: List[str] = list(ordered_frequent_items)
        self.header_table: Dict[str, HeaderTableEntry] = {
            item: HeaderTableEntry(item=item, total_count=0)
            for item in self.ordered_items
        }
        self.construction_steps: List[Dict[str, Any]] = [
            {
                "step": 0,
                "transaction_id": "INIT",
                "inserted_items": [],
                "actions": ["Inisialisasi simpul akar Root (NULL) dengan counter = 0."],
                "tree_ascii": self.render_ascii(),
            }
        ]

    def _next_node_id(self) -> str:
        self._node_counter += 1
        return f"N{self._node_counter}"

    def insert_transaction(
        self,
        items: List[str],
        weight: int = 1,
        transaction_id: Optional[str] = None,
        record_step: bool = True,
    ) -> None:
        """
        Memasukkan satu transaksi (atau satu jalur prefix berbobot pada Conditional FP-Tree)
        ke dalam FP-Tree dari Root (NULL).

        Jika node anak dengan item yang sama sudah ada (berbagi prefix yang sama),
        maka counter node tersebut ditambah sebesar `weight`. Jika belum ada,
        dibuat node baru dengan counter = `weight` dan dihubungkan ke Header Table (`node_link`).
        """
        current = self.root
        actions: List[str] = []

        if not items:
            actions.append(
                "Transaksi tidak memiliki frequent item setelah penyaringan (tidak mengubah pohon)."
            )

        for item in items:
            parent_name = "NULL" if current.item is None else f"{current.item} ({current.node_id})"
            if item in current.children:
                child = current.children[item]
                old_count = child.count
                child.count += weight
                actions.append(
                    f"Gabung prefix pada node '{item}' ({child.node_id}) di bawah {parent_name}: "
                    f"counter naik {old_count} -> {child.count}."
                )
            else:
                new_id = self._next_node_id()
                child = FPNode(node_id=new_id, item=item, count=weight, parent=current)
                current.children[item] = child
                if item not in self.header_table:
                    self.header_table[item] = HeaderTableEntry(item=item, total_count=0)
                    self.ordered_items.append(item)
                self.header_table[item].append_node(child)
                actions.append(
                    f"Buat node baru '{item}' ({child.node_id}) di bawah {parent_name} "
                    f"dengan counter = {weight} dan hubungkan ke Header Table."
                )

            self.header_table[item].total_count += weight
            current = child

        if record_step:
            step_num = len(self.construction_steps)
            self.construction_steps.append(
                {
                    "step": step_num,
                    "transaction_id": transaction_id or f"PATH_{step_num}",
                    "inserted_items": list(items),
                    "weight": weight,
                    "actions": actions,
                    "tree_ascii": self.render_ascii(),
                }
            )

    def is_empty(self) -> bool:
        """Memeriksa apakah pohon tidak memiliki anak di bawah Root (NULL)."""
        return len(self.root.children) == 0

    def get_all_nodes(self) -> List[FPNode]:
        """Mengembalikan seluruh node dalam urutan pre-order mulai dari Root (NULL)."""
        result: List[FPNode] = []

        def _dfs(node: FPNode) -> None:
            result.append(node)
            for child in node.children.values():
                _dfs(child)

        _dfs(self.root)
        return result

    def get_conditional_pattern_base(self, suffix_item: str) -> List[Tuple[List[str], int]]:
        """
        Membentuk Conditional Pattern Base untuk `suffix_item` dengan cara:
        1. Mengambil pointer awal dari `header_table[suffix_item].head`.
        2. Menelusuri seluruh node `suffix_item` melalui rantai `node_link`.
        3. Dari setiap node, memanjat pointer `parent` ke atas hingga sebelum `NULL`
           untuk memperoleh jalur prefix (`prefix_path`) beserta frekuensinya (`node.count`).
        """
        if suffix_item not in self.header_table:
            return []

        prefix_paths: List[Tuple[List[str], int]] = []
        for node in self.header_table[suffix_item].iter_nodes():
            path: List[str] = []
            curr_parent = node.parent
            while curr_parent is not None and not curr_parent.is_root():
                assert curr_parent.item is not None
                path.append(curr_parent.item)
                curr_parent = curr_parent.parent

            path.reverse()
            if path:
                prefix_paths.append((path, node.count))

        return prefix_paths

    def render_ascii(self) -> str:
        """Menghasilkan representasi teks pohon bergaya hierarki yang mudah dibaca di terminal/log."""
        lines: List[str] = ["NULL (Root)"]

        def _walk(node: FPNode, prefix: str) -> None:
            children = list(node.children.values())
            for idx, child in enumerate(children):
                is_last = idx == len(children) - 1
                connector = "└── " if is_last else "├── "
                lines.append(f"{prefix}{connector}{child.item} : {child.count} [{child.node_id}]")
                next_prefix = prefix + ("    " if is_last else "│   ")
                _walk(child, next_prefix)

        _walk(self.root, "")
        return "\n".join(lines)

    def to_dict(self) -> Dict[str, Any]:
        """Mengekspor struktur lengkap FP-Tree, Header Table, dan langkah konstruksi ke dictionary JSON."""

        def _node_to_dict(node: FPNode) -> Dict[str, Any]:
            return {
                "node_id": node.node_id,
                "item": "NULL" if node.item is None else node.item,
                "count": node.count,
                "parent_id": None if node.parent is None else node.parent.node_id,
                "next_node_link_id": None if node.node_link is None else node.node_link.node_id,
                "children": [_node_to_dict(ch) for ch in node.children.values()],
            }

        header_info = []
        for item in self.ordered_items:
            entry = self.header_table[item]
            linked_nodes = entry.iter_nodes()
            header_info.append(
                {
                    "item": item,
                    "total_count": entry.total_count,
                    "node_chain": [
                        {"node_id": n.node_id, "count": n.count} for n in linked_nodes
                    ],
                }
            )

        return {
            "total_nodes_including_root": len(self.get_all_nodes()),
            "header_table": header_info,
            "tree": _node_to_dict(self.root),
            "construction_steps": self.construction_steps,
        }

    def to_mermaid(self, title: Optional[str] = None, show_node_links: bool = True) -> str:
        """
        Mengekspor struktur FP-Tree menjadi diagram Mermaid (`flowchart TD`) yang akurat
        sesuai struktur parent-child dan counter sebenarnya.
        """
        lines: List[str] = ["flowchart TD"]
        if title:
            # Komentar judul pada file Mermaid
            lines.insert(0, f"%% {title}")

        lines.append('    N0(["NULL (Root)"])')

        def _emit_nodes(node: FPNode) -> None:
            for child in node.children.values():
                lines.append(f'    {child.node_id}["{child.item} : {child.count}"]')
                lines.append(f"    {node.node_id} --> {child.node_id}")
                _emit_nodes(child)

        _emit_nodes(self.root)

        if show_node_links:
            for item in self.ordered_items:
                chain = self.header_table[item].iter_nodes()
                if len(chain) > 1:
                    for a, b in zip(chain[:-1], chain[1:]):
                        lines.append(f"    {a.node_id} -. node-link .-> {b.node_id}")

        return "\n".join(lines) + "\n"


def build_fp_tree(
    sorted_transactions: List[Tuple[str, List[str]]],
    ordered_frequent_items: List[str],
) -> FPTree:
    """Membangun FP-Tree utama secara bertahap dari daftar transaksi yang telah diurutkan."""
    tree = FPTree(ordered_frequent_items=ordered_frequent_items)
    for tid, items in sorted_transactions:
        tree.insert_transaction(items=items, weight=1, transaction_id=tid, record_step=True)
    return tree


def build_conditional_fp_tree(
    prefix_paths: List[Tuple[List[str], int]],
    min_support_count: int,
    global_item_order: List[str],
) -> Tuple[FPTree, Dict[str, int], Dict[str, int], Dict[str, int]]:
    """
    Membangun Conditional FP-Tree dari sebuah Conditional Pattern Base.

    Langkah:
    1. Menghitung frekuensi total setiap item di seluruh prefix path.
    2. Menyaring item yang memiliki frekuensi >= `min_support_count`.
    3. Mengurutkan item yang lolos dalam setiap prefix path dan memasukkannya
       beserta bobot frekuensinya ke dalam Conditional FP-Tree.
    """
    global_rank = {item: idx for idx, item in enumerate(global_item_order)}
    raw_counts: Dict[str, int] = {}
    for path, count in prefix_paths:
        for item in path:
            raw_counts[item] = raw_counts.get(item, 0) + count

    surviving_counts = {
        item: cnt for item, cnt in raw_counts.items() if cnt >= min_support_count
    }
    eliminated_counts = {
        item: cnt for item, cnt in raw_counts.items() if cnt < min_support_count
    }

    # Urutkan item pada Conditional FP-Tree dari frekuensi bersyarat tertinggi ke terendah
    # (jika seri, ikuti urutan frekuensi global agar konsisten dengan pohon utama)
    ordered_cond_items = sorted(
        surviving_counts.keys(),
        key=lambda x: (-surviving_counts[x], global_rank.get(x, 999), x),
    )
    cond_rank = {item: idx for idx, item in enumerate(ordered_cond_items)}

    cond_tree = FPTree(ordered_frequent_items=ordered_cond_items)
    for idx, (path, count) in enumerate(prefix_paths, start=1):
        filtered_path = sorted(
            [item for item in path if item in surviving_counts],
            key=lambda x: cond_rank[x],
        )
        if filtered_path:
            cond_tree.insert_transaction(
                items=filtered_path,
                weight=count,
                transaction_id=f"CPB_{idx}",
                record_step=True,
            )

    return cond_tree, raw_counts, surviving_counts, eliminated_counts


def mine_fp_tree_recursive(
    tree: FPTree,
    min_support_count: int,
    global_item_order: List[str],
    current_suffix: Optional[List[str]] = None,
    top_level_records: Optional[List[ConditionalTreeRecord]] = None,
) -> Dict[frozenset[str], int]:
    """
    Menambang (mining) seluruh Frequent Itemset dari FP-Tree secara rekursif
    dengan menelusuri Header Table dari frekuensi terendah ke tertinggi (bottom-up).

    Parameter
    ---------
    tree : FPTree
        FP-Tree utama (pada pemanggilan awal) atau Conditional FP-Tree (pada rekursi).
    min_support_count : int
        Batas jumlah transaksi minimum (contoh: 3).
    global_item_order : List[str]
        Urutan global frequent items untuk menata urutan nama item secara konsisten.
    current_suffix : Optional[List[str]]
        Suffix pola saat ini dalam rekursi (`None` atau `[]` pada level teratas).
    top_level_records : Optional[List[ConditionalTreeRecord]]
        Jika diberikan pada level teratas, akan diisi dengan detail lengkap
        Conditional Pattern Base dan Conditional FP-Tree untuk setiap frequent item.

    Return
    ------
    frequent_patterns : Dict[frozenset[str], int]
        Pemetaan dari setiap frequent itemset ke jumlah kemunculannya (frequency count).
    """
    suffix = list(current_suffix) if current_suffix else []
    is_top_level = len(suffix) == 0
    global_rank = {item: idx for idx, item in enumerate(global_item_order)}
    discovered: Dict[frozenset[str], int] = {}

    # Telusuri item pada Header Table dari bawah ke atas (frekuensi terendah ke tertinggi)
    bottom_up_items = [
        item
        for item in reversed(tree.ordered_items)
        if tree.header_table[item].total_count >= min_support_count
    ]

    for item in bottom_up_items:
        item_count = tree.header_table[item].total_count
        new_pattern_list = sorted([item] + suffix, key=lambda x: global_rank.get(x, 999))
        new_pattern_set = frozenset(new_pattern_list)
        discovered[new_pattern_set] = item_count

        # Ekstrak Conditional Pattern Base untuk item ini
        cpb = tree.get_conditional_pattern_base(item)

        # Bangun Conditional FP-Tree
        cond_tree, raw_counts, surviving_counts, eliminated_counts = build_conditional_fp_tree(
            prefix_paths=cpb,
            min_support_count=min_support_count,
            global_item_order=global_item_order,
        )

        sub_patterns: Dict[frozenset[str], int] = {}
        if not cond_tree.is_empty():
            sub_patterns = mine_fp_tree_recursive(
                tree=cond_tree,
                min_support_count=min_support_count,
                global_item_order=global_item_order,
                current_suffix=new_pattern_list,
                top_level_records=None,
            )
            discovered.update(sub_patterns)

        if is_top_level and top_level_records is not None:
            # Gabungkan 1-itemset suffix itu sendiri + seluruh frequent itemset yang lahir dari conditional tree-nya
            all_for_suffix: List[Tuple[List[str], int]] = [(new_pattern_list, item_count)]
            for pat_set, pat_cnt in sorted(
                sub_patterns.items(),
                key=lambda kv: (len(kv[0]), -kv[1], [global_rank.get(x, 999) for x in sorted(kv[0], key=lambda y: global_rank.get(y, 999))]),
            ):
                ordered_pat = sorted(pat_set, key=lambda x: global_rank.get(x, 999))
                all_for_suffix.append((ordered_pat, pat_cnt))

            top_level_records.append(
                ConditionalTreeRecord(
                    suffix_item=item,
                    suffix_count=item_count,
                    prefix_paths=cpb,
                    raw_item_counts=raw_counts,
                    surviving_item_counts=surviving_counts,
                    eliminated_item_counts=eliminated_counts,
                    conditional_tree=cond_tree,
                    generated_patterns=all_for_suffix,
                )
            )

    return discovered


def export_fp_tree_artifacts(
    tree: FPTree,
    json_path: Path,
    mermaid_path: Path,
) -> None:
    """Menyimpan struktur FP-Tree utama ke file JSON dan file Mermaid (.mmd)."""
    json_path.parent.mkdir(parents=True, exist_ok=True)
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(tree.to_dict(), f, indent=2, ensure_ascii=False)

    mermaid_path.parent.mkdir(parents=True, exist_ok=True)
    mermaid_content = tree.to_mermaid(
        title="FP-Tree CoffeeMatch (12 Transaksi, Minimum Support Count = 3)",
        show_node_links=True,
    )
    with open(mermaid_path, "w", encoding="utf-8") as f:
        f.write(mermaid_content)


def export_conditional_artifacts(
    records: List[ConditionalTreeRecord],
    cpb_csv_path: Path,
    cond_trees_dir: Path,
) -> pd.DataFrame:
    """
    Menyimpan tabel Conditional Pattern Base ke `results/conditional_pattern_base.csv`
    serta menyimpan detail JSON, Mermaid (.mmd), dan ringkasan CSV setiap Conditional FP-Tree
    ke dalam folder `results/conditional_trees/`.
    """
    cpb_rows: List[Dict[str, Any]] = []
    summary_rows: List[Dict[str, Any]] = []

    cond_trees_dir.mkdir(parents=True, exist_ok=True)

    for rec in records:
        if rec.prefix_paths:
            for path, freq in rec.prefix_paths:
                cpb_rows.append(
                    {
                        "Suffix Item": rec.suffix_item,
                        "Prefix Path": " -> ".join(path),
                        "Frequency": freq,
                    }
                )
        else:
            cpb_rows.append(
                {
                    "Suffix Item": rec.suffix_item,
                    "Prefix Path": "(Kosong / Langsung dari NULL)",
                    "Frequency": 0,
                }
            )

        slug = rec.suffix_item.lower().replace(" ", "_")
        rec_json = {
            "suffix_item": rec.suffix_item,
            "suffix_frequency": rec.suffix_count,
            "prefix_paths": [
                {"path": path, "frequency": freq} for path, freq in rec.prefix_paths
            ],
            "raw_item_counts_in_cpb": rec.raw_item_counts,
            "surviving_items_min_support": rec.surviving_item_counts,
            "eliminated_items_below_min_support": rec.eliminated_item_counts,
            "conditional_fp_tree": rec.conditional_tree.to_dict(),
            "generated_frequent_patterns": [
                {"itemset": pat, "frequency": cnt}
                for pat, cnt in rec.generated_patterns
            ],
        }
        with open(cond_trees_dir / f"conditional_tree_{slug}.json", "w", encoding="utf-8") as f:
            json.dump(rec_json, f, indent=2, ensure_ascii=False)

        with open(cond_trees_dir / f"conditional_tree_{slug}.mmd", "w", encoding="utf-8") as f:
            f.write(
                rec.conditional_tree.to_mermaid(
                    title=f"Conditional FP-Tree untuk Suffix '{rec.suffix_item}'",
                    show_node_links=True,
                )
            )

        raw_str = (
            ", ".join(f"{k}: {v}" for k, v in rec.raw_item_counts.items())
            if rec.raw_item_counts
            else "-"
        )
        surv_str = (
            ", ".join(f"{k}: {v}" for k, v in rec.surviving_item_counts.items())
            if rec.surviving_item_counts
            else "- (Pohon Bersyarat Kosong)"
        )
        elim_str = (
            ", ".join(f"{k}: {v}" for k, v in rec.eliminated_item_counts.items())
            if rec.eliminated_item_counts
            else "-"
        )
        pats_str = "; ".join(
            f"{{{', '.join(pat)}}}: {cnt}" for pat, cnt in rec.generated_patterns
        )
        summary_rows.append(
            {
                "Suffix_Item": rec.suffix_item,
                "Frekuensi_Suffix": rec.suffix_count,
                "Frekuensi_Item_CPB": raw_str,
                "Item_Lolos_MinSupport": surv_str,
                "Item_Tidak_Lolos": elim_str,
                "Frequent_Pattern_Dihasilkan": pats_str,
            }
        )

    cpb_df = pd.DataFrame(cpb_rows)
    cpb_csv_path.parent.mkdir(parents=True, exist_ok=True)
    cpb_df.to_csv(cpb_csv_path, index=False)

    summary_df = pd.DataFrame(summary_rows)
    summary_df.to_csv(cond_trees_dir / "conditional_fp_trees_summary.csv", index=False)

    return cpb_df
