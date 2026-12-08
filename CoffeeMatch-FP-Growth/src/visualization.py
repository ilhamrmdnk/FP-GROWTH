"""
Modul Visualisasi Studi Kasus CoffeeMatch – Algoritma FP-Growth.

Seluruh visualisasi dibangun langsung dari objek dan tabel hasil komputasi aktual
(bukan ilustrasi dekoratif), meliputi:
1. Grafik frekuensi dan support setiap produk (`visualizations/item_frequencies.png`).
2. Diagram FP-Tree utama lengkap dengan Header Table, counter, relasi parent-child,
   dan node-link (`results/fp_tree.png` dan `visualizations/fp_tree.png`).
3. Diagram setiap Conditional FP-Tree di `results/conditional_trees/` serta
   panel gabungan seluruh Conditional FP-Tree (`visualizations/conditional_fp_tree.png`).
4. Visualisasi Frequent Itemset per kategori k-itemset (`visualizations/frequent_itemsets.png`).
5. Visualisasi Association Rules berdasarkan Support, Confidence, dan Lift
   (`visualizations/association_rules.png`).
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Tuple
import warnings

warnings.filterwarnings("ignore", message="Unable to import Axes3D")

import matplotlib
matplotlib.use("Agg")
import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
import networkx as nx
import pandas as pd

from src.fp_tree import ConditionalTreeRecord, FPNode, FPTree


# Palet warna bertema Coffee Shop yang bersih dan kontras tinggi untuk presentasi akademik
COFFEE_DARK = "#3E2723"
COFFEE_MAIN = "#6F4E37"
COFFEE_MED = "#8D6E63"
COFFEE_LIGHT = "#EFEBE9"
CREAM_BG = "#FAF8F5"
TEAL_PASS = "#1B7F79"
AMBER_ACCENT = "#D97706"
CORAL_FAIL = "#C0392B"
BLUE_LINK = "#2563EB"
SLATE_NEUTRAL = "#64748B"

ITEM_COLORS: Dict[str, str] = {
    "Kopi Susu": "#6F4E37",
    "Croissant": "#C67D3B",
    "Donat": "#2A7B76",
    "Americano": "#3B5998",
    "Teh": "#558B2F",
    "Roti Cokelat": "#9E9E9E",
}


def _compute_hierarchy_positions(
    root: FPNode,
    x_spacing: float = 2.4,
    y_spacing: float = 1.75,
) -> Dict[str, Tuple[float, float]]:
    """
    Menghitung koordinat (x, y) setiap node pada pohon secara deterministik
    agar tidak ada node yang saling bertumpuk (berbasis lebar daun subtree).
    """
    positions: Dict[str, Tuple[float, float]] = {}
    next_leaf_x = [0.0]

    def _assign(node: FPNode, depth: int) -> float:
        children = list(node.children.values())
        y = -depth * y_spacing
        if not children:
            x = next_leaf_x[0]
            next_leaf_x[0] += x_spacing
            positions[node.node_id] = (x, y)
            return x

        child_xs = [_assign(ch, depth + 1) for ch in children]
        x = (child_xs[0] + child_xs[-1]) / 2.0
        positions[node.node_id] = (x, y)
        return x

    _assign(root, 0)
    return positions


def _build_networkx_tree(tree: FPTree) -> nx.DiGraph:
    """Mengonversi objek FPTree ke objek `networkx.DiGraph` untuk verifikasi & tata letak graf."""
    graph = nx.DiGraph()
    for node in tree.get_all_nodes():
        graph.add_node(
            node.node_id,
            item="NULL" if node.item is None else node.item,
            count=node.count,
        )
        if node.parent is not None:
            graph.add_edge(node.parent.node_id, node.node_id)
    return graph


def _draw_fptree_on_axes(
    ax: plt.Axes,
    tree: FPTree,
    title: str,
    subtitle: str = "",
    show_header_table: bool = True,
    show_node_links: bool = True,
    compact: bool = False,
) -> None:
    """Menggambar struktur FP-Tree pada sebuah `matplotlib.Axes` secara presisi."""
    ax.set_facecolor(CREAM_BG)
    ax.axis("off")

    graph = _build_networkx_tree(tree)
    x_spacing = 2.1 if compact else 2.5
    y_spacing = 1.55 if compact else 1.85
    pos = _compute_hierarchy_positions(tree.root, x_spacing=x_spacing, y_spacing=y_spacing)

    all_nodes = tree.get_all_nodes()
    xs = [pos[n.node_id][0] for n in all_nodes]
    ys = [pos[n.node_id][1] for n in all_nodes]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)

    box_w = 1.65 if compact else 1.85
    box_h = 0.72 if compact else 0.82

    # 1. Gambar garis panah parent -> child terlebih dahulu
    for u, v in graph.edges():
        x1, y1 = pos[u]
        x2, y2 = pos[v]
        arrow = FancyArrowPatch(
            posA=(x1, y1 - box_h / 2.0 + 0.03),
            posB=(x2, y2 + box_h / 2.0 - 0.03),
            arrowstyle="-|>,head_length=7,head_width=4.5",
            connectionstyle="arc3,rad=0.0",
            color=COFFEE_DARK,
            linewidth=1.6,
            zorder=2,
        )
        ax.add_patch(arrow)

    # 2. Gambar garis putus-putus node-link antar-node yang memiliki item sama
    if show_node_links:
        for item in tree.ordered_items:
            chain = tree.header_table[item].iter_nodes()
            if len(chain) > 1:
                link_color = ITEM_COLORS.get(item, BLUE_LINK)
                for n_a, n_b in zip(chain[:-1], chain[1:]):
                    xa, ya = pos[n_a.node_id]
                    xb, yb = pos[n_b.node_id]
                    rad = 0.25 if xa < xb else -0.25
                    link_arrow = FancyArrowPatch(
                        posA=(xa, ya - box_h * 0.48),
                        posB=(xb, yb - box_h * 0.48),
                        arrowstyle="->,head_length=5.5,head_width=3.5",
                        connectionstyle=f"arc3,rad={rad}",
                        linestyle=(0, (4, 3)),
                        color=link_color,
                        alpha=0.82,
                        linewidth=1.35,
                        zorder=2.5,
                    )
                    ax.add_patch(link_arrow)

    # 3. Gambar kotak setiap node beserta Nama Item, Counter, dan ID Node
    for node in all_nodes:
        cx, cy = pos[node.node_id]
        if node.is_root():
            face_color = COFFEE_DARK
            edge_color = "#1F1311"
            title_text = "NULL"
            sub_text = "Root (0)"
            text_color = "#FFFFFF"
        else:
            assert node.item is not None
            base_col = ITEM_COLORS.get(node.item, COFFEE_MAIN)
            face_color = "#FFFFFF"
            edge_color = base_col
            title_text = f"{node.item}"
            sub_text = f"Counter: {node.count}  [{node.node_id}]"
            text_color = COFFEE_DARK

        rect = FancyBboxPatch(
            (cx - box_w / 2.0, cy - box_h / 2.0),
            box_w,
            box_h,
            boxstyle="round,pad=0.06,rounding_size=0.14",
            facecolor=face_color,
            edgecolor=edge_color,
            linewidth=2.2,
            zorder=4,
        )
        ax.add_patch(rect)

        if not node.is_root():
            # Pita aksen warna di bagian atas kartu node
            band_h = box_h * 0.16
            band = FancyBboxPatch(
                (cx - box_w / 2.0 + 0.02, cy + box_h / 2.0 - band_h - 0.01),
                box_w - 0.04,
                band_h,
                boxstyle="round,pad=0.01,rounding_size=0.08",
                facecolor=edge_color,
                edgecolor="none",
                zorder=4.5,
            )
            ax.add_patch(band)

        title_fs = 9.5 if compact else 10.5
        sub_fs = 8.0 if compact else 8.8
        ax.text(
            cx,
            cy + (0.09 if not node.is_root() else 0.12),
            title_text,
            ha="center",
            va="center",
            fontsize=title_fs,
            fontweight="bold",
            color=text_color,
            zorder=5,
        )
        ax.text(
            cx,
            cy - (0.20 if not node.is_root() else 0.17),
            sub_text,
            ha="center",
            va="center",
            fontsize=sub_fs,
            color="#E0E0E0" if node.is_root() else "#475569",
            fontweight="bold" if not node.is_root() else "normal",
            zorder=5,
        )

    # 4. Panel Header Table di sisi kiri (untuk pohon utama)
    left_margin = 1.6
    if show_header_table and tree.ordered_items:
        ht_x = min_x - 3.6
        left_margin = 4.9
        ht_top = max_y + 0.35
        row_h = 0.68
        ht_w = 2.6

        ax.text(
            ht_x + ht_w / 2.0,
            ht_top + 0.32,
            "HEADER TABLE",
            ha="center",
            va="bottom",
            fontsize=10,
            fontweight="bold",
            color=COFFEE_DARK,
        )

        for idx, item in enumerate(tree.ordered_items):
            entry = tree.header_table[item]
            ry = ht_top - idx * (row_h + 0.14) - row_h
            col = ITEM_COLORS.get(item, COFFEE_MAIN)
            box = FancyBboxPatch(
                (ht_x, ry),
                ht_w,
                row_h,
                boxstyle="round,pad=0.04,rounding_size=0.10",
                facecolor="#FFFFFF",
                edgecolor=col,
                linewidth=1.8,
                zorder=4,
            )
            ax.add_patch(box)

            chain_ids = " -> ".join(f"{n.node_id}({n.count})" for n in entry.iter_nodes())
            ax.text(
                ht_x + 0.12,
                ry + row_h * 0.64,
                f"{item}  [Total: {entry.total_count}]",
                ha="left",
                va="center",
                fontsize=9.0,
                fontweight="bold",
                color=COFFEE_DARK,
                zorder=5,
            )
            ax.text(
                ht_x + 0.12,
                ry + row_h * 0.25,
                f"Link: {chain_ids}",
                ha="left",
                va="center",
                fontsize=7.8,
                color=col,
                zorder=5,
            )

        min_y = min(min_y, ht_top - len(tree.ordered_items) * (row_h + 0.14) - 0.3)

    ax.set_xlim(min_x - left_margin, max_x + 1.6)
    ax.set_ylim(min_y - 0.95, max_y + (1.55 if subtitle else 1.2))

    ax.text(
        (min_x - left_margin + max_x + 1.6) / 2.0,
        max_y + (1.22 if subtitle else 0.90),
        title,
        ha="center",
        va="center",
        fontsize=11.5 if compact else 14,
        fontweight="bold",
        color=COFFEE_DARK,
    )
    if subtitle:
        ax.text(
            (min_x - left_margin + max_x + 1.6) / 2.0,
            max_y + 0.78,
            subtitle,
            ha="center",
            va="center",
            fontsize=8.6 if compact else 10,
            color="#475569",
        )


def plot_main_fp_tree(tree: FPTree, output_paths: List[Path]) -> None:
    """Menyimpan diagram FP-Tree utama ke `results/fp_tree.png` dan `visualizations/fp_tree.png`."""
    fig, ax = plt.subplots(figsize=(14, 9.2), dpi=220)
    fig.patch.set_facecolor(CREAM_BG)

    _draw_fptree_on_axes(
        ax=ax,
        tree=tree,
        title="Struktur FP-Tree CoffeeMatch (12 Transaksi, Minimum Support = 25% / 3 Transaksi)",
        subtitle="Panah tebal: relasi Parent -> Child  |  Garis putus-putus: Node-Link antar-cabang dari Header Table",
        show_header_table=True,
        show_node_links=True,
        compact=False,
    )

    plt.tight_layout()
    for p in output_paths:
        p.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(p, dpi=220, bbox_inches="tight", facecolor=CREAM_BG)
    plt.close(fig)


def plot_conditional_fp_trees(
    records: List[ConditionalTreeRecord],
    cond_trees_dir: Path,
    combined_output_paths: List[Path],
) -> None:
    """
    Membuat diagram individual untuk setiap Conditional FP-Tree yang tidak kosong
    di `results/conditional_trees/` serta panel gabungan 2x2 di `visualizations/conditional_fp_tree.png`.
    """
    non_empty_records = [r for r in records if not r.conditional_tree.is_empty()]
    cond_trees_dir.mkdir(parents=True, exist_ok=True)

    # 1. Diagram individual per suffix item
    for rec in non_empty_records:
        slug = rec.suffix_item.lower().replace(" ", "_")
        fig, ax = plt.subplots(figsize=(8.5, 5.8), dpi=200)
        fig.patch.set_facecolor(CREAM_BG)

        elim_txt = (
            ", ".join(f"{k}({v})" for k, v in rec.eliminated_item_counts.items())
            if rec.eliminated_item_counts
            else "Tidak ada"
        )
        pats_txt = ", ".join(
            f"{{{', '.join(p)}}}:{c}" for p, c in rec.generated_patterns if len(p) >= 2
        )
        sub = f"Dieliminasi (<3): {elim_txt}  |  Pola Dihasilkan: {pats_txt}"

        _draw_fptree_on_axes(
            ax=ax,
            tree=rec.conditional_tree,
            title=f"Conditional FP-Tree untuk Suffix '{rec.suffix_item}' (Total = {rec.suffix_count})",
            subtitle=sub,
            show_header_table=False,
            show_node_links=True,
            compact=True,
        )
        plt.tight_layout()
        fig.savefig(
            cond_trees_dir / f"conditional_tree_{slug}.png",
            dpi=200,
            bbox_inches="tight",
            facecolor=CREAM_BG,
        )
        plt.close(fig)

    # 2. Panel gabungan seluruh Conditional FP-Tree yang relevan
    n_panels = len(non_empty_records)
    if n_panels == 0:
        return

    ncols = 2 if n_panels > 1 else 1
    nrows = (n_panels + ncols - 1) // ncols
    fig, axes = plt.subplots(nrows=nrows, ncols=ncols, figsize=(15, 5.4 * nrows), dpi=220)
    fig.patch.set_facecolor(CREAM_BG)

    if nrows * ncols == 1:
        axes_flat = [axes]
    else:
        axes_flat = list(axes.flatten())

    for idx, rec in enumerate(non_empty_records):
        ax = axes_flat[idx]
        elim_txt = (
            ", ".join(f"{k}:{v}" for k, v in rec.eliminated_item_counts.items())
            if rec.eliminated_item_counts
            else "Tidak ada"
        )
        pats_txt = "; ".join(
            f"{{{', '.join(p)}}}:{c}" for p, c in rec.generated_patterns if len(p) >= 2
        )
        _draw_fptree_on_axes(
            ax=ax,
            tree=rec.conditional_tree,
            title=f"Suffix: {rec.suffix_item} (Freq = {rec.suffix_count})",
            subtitle=f"Filter (<3): {elim_txt} | Pola: {pats_txt}",
            show_header_table=False,
            show_node_links=True,
            compact=True,
        )
        for spine in ax.spines.values():
            spine.set_visible(True)
            spine.set_edgecolor("#D7CCC8")

    for extra_ax in axes_flat[n_panels:]:
        extra_ax.axis("off")

    fig.suptitle(
        "Conditional FP-Tree CoffeeMatch untuk Setiap Frequent Suffix Item (Min. Support Count = 3)",
        fontsize=15,
        fontweight="bold",
        color=COFFEE_DARK,
        y=0.99,
    )
    plt.tight_layout(rect=[0, 0, 1, 0.965])
    for out_path in combined_output_paths:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(out_path, dpi=220, bbox_inches="tight", facecolor=CREAM_BG)
    plt.close(fig)


def plot_item_frequencies(
    freq_df: pd.DataFrame,
    min_support_count: int,
    min_support_ratio: float,
    output_path: Path,
) -> None:
    """Membuat grafik batang frekuensi dan support setiap produk CoffeeMatch."""
    df = freq_df.iloc[::-1].copy()  # Balik urutan agar frekuensi tertinggi di bagian atas

    fig, ax = plt.subplots(figsize=(10.5, 5.8), dpi=220)
    fig.patch.set_facecolor(CREAM_BG)
    ax.set_facecolor("#FFFFFF")

    colors = [
        TEAL_PASS if status == "Lolos" else CORAL_FAIL for status in df["Status"]
    ]
    bars = ax.barh(
        df["Item"],
        df["Frekuensi"],
        color=colors,
        edgecolor=COFFEE_DARK,
        linewidth=0.9,
        height=0.58,
    )

    ax.axvline(
        min_support_count,
        color=AMBER_ACCENT,
        linestyle="--",
        linewidth=2.0,
        label=f"Minimum Support = {min_support_count} Transaksi ({min_support_ratio*100:.0f}%)",
    )

    max_freq = max(int(df["Frekuensi"].max()), min_support_count)
    for bar, (_, row) in zip(bars, df.iterrows()):
        freq = int(row["Frekuensi"])
        sup_pct = float(row["Support"]) * 100.0
        status = row["Status"]
        ax.text(
            freq + 0.18,
            bar.get_y() + bar.get_height() / 2.0,
            f"{freq} transaksi ({sup_pct:.2f}%) - {status}",
            va="center",
            ha="left",
            fontsize=9.8,
            fontweight="bold",
            color=COFFEE_DARK if status == "Lolos" else CORAL_FAIL,
        )

    ax.set_xlim(0, max_freq + 3.4)
    ax.set_xlabel("Frekuensi Kemunculan (Jumlah Transaksi)", fontsize=11, fontweight="bold", color=COFFEE_DARK)
    ax.set_ylabel("Produk CoffeeMatch", fontsize=11, fontweight="bold", color=COFFEE_DARK)
    ax.set_title(
        "Frekuensi & Nilai Support Produk CoffeeMatch (12 Transaksi)",
        fontsize=13.5,
        fontweight="bold",
        color=COFFEE_DARK,
        pad=14,
    )
    ax.grid(axis="x", linestyle=":", alpha=0.55)
    ax.set_axisbelow(True)

    pass_patch = mpatches.Patch(color=TEAL_PASS, label="Lolos Minimum Support (>= 25%)")
    fail_patch = mpatches.Patch(color=CORAL_FAIL, label="Tidak Lolos Minimum Support (< 25%)")
    line_handle, _ = ax.get_legend_handles_labels()
    ax.legend(
        handles=[pass_patch, fail_patch] + line_handle,
        loc="lower right",
        frameon=True,
        facecolor=CREAM_BG,
        fontsize=9.2,
    )

    plt.tight_layout()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=220, bbox_inches="tight", facecolor=CREAM_BG)
    plt.close(fig)


def plot_frequent_itemsets(
    frequent_df: pd.DataFrame,
    min_support_ratio: float,
    output_path: Path,
) -> None:
    """Membuat visualisasi seluruh Frequent Itemset yang dikelompokkan menurut ukuran k-itemset."""
    df = frequent_df.iloc[::-1].copy()
    cat_colors = {
        "1-itemset": COFFEE_MAIN,
        "2-itemset": TEAL_PASS,
        "3-itemset": AMBER_ACCENT,
        "4-itemset": BLUE_LINK,
    }

    fig, ax = plt.subplots(figsize=(11.5, 7.2), dpi=220)
    fig.patch.set_facecolor(CREAM_BG)
    ax.set_facecolor("#FFFFFF")

    bar_colors = [cat_colors.get(cat, SLATE_NEUTRAL) for cat in df["Kategori"]]
    labels = [f"{{{row['Frequent Itemset']}}}" for _, row in df.iterrows()]
    supports_pct = [float(s) * 100.0 for s in df["Support"]]

    bars = ax.barh(
        labels,
        supports_pct,
        color=bar_colors,
        edgecolor=COFFEE_DARK,
        linewidth=0.85,
        height=0.62,
    )

    ax.axvline(
        min_support_ratio * 100.0,
        color=CORAL_FAIL,
        linestyle="--",
        linewidth=1.8,
        label=f"Batas Minimum Support ({min_support_ratio*100:.0f}%)",
    )

    for bar, (_, row) in zip(bars, df.iterrows()):
        sup_pct = float(row["Support"]) * 100.0
        freq = int(row["Frequency"])
        ax.text(
            sup_pct + 1.0,
            bar.get_y() + bar.get_height() / 2.0,
            f"{sup_pct:.2f}% ({freq}/12 transaksi)",
            va="center",
            ha="left",
            fontsize=9.2,
            fontweight="bold",
            color=COFFEE_DARK,
        )

    ax.set_xlim(0, max(supports_pct) + 22)
    ax.set_xlabel("Nilai Support (%)", fontsize=11, fontweight="bold", color=COFFEE_DARK)
    ax.set_ylabel("Frequent Itemset", fontsize=11, fontweight="bold", color=COFFEE_DARK)
    ax.set_title(
        "Daftar Lengkap Frequent Itemset CoffeeMatch Berdasarkan Kategori k-Itemset",
        fontsize=13.5,
        fontweight="bold",
        color=COFFEE_DARK,
        pad=14,
    )
    ax.grid(axis="x", linestyle=":", alpha=0.55)
    ax.set_axisbelow(True)

    observed_cats = sorted(frequent_df["Kategori"].unique())
    patches = [
        mpatches.Patch(color=cat_colors.get(cat, SLATE_NEUTRAL), label=cat)
        for cat in observed_cats
    ]
    line_handles, _ = ax.get_legend_handles_labels()
    ax.legend(
        handles=patches + line_handles,
        loc="lower right",
        frameon=True,
        facecolor=CREAM_BG,
        fontsize=9.2,
    )

    plt.tight_layout()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=220, bbox_inches="tight", facecolor=CREAM_BG)
    plt.close(fig)


def plot_association_rules(
    rules_df: pd.DataFrame,
    min_confidence: float,
    output_path: Path,
) -> None:
    """
    Membuat visualisasi 2-panel Association Rules:
    - Panel Kiri: Peta sebaran seluruh kandidat aturan (Support vs Confidence, ukuran & warna = Lift).
    - Panel Kanan: Perbandingan nilai Lift untuk aturan yang Lolos Minimum Confidence (>= 60%),
      memperlihatkan perbedaan Lift > 1 (positif), Lift = 1 (independen), dan Lift < 1 (negatif).
    """
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.5, 6.8), dpi=220)
    fig.patch.set_facecolor(CREAM_BG)

    # --- PANEL KIRI: Support vs Confidence seluruh aturan ---
    ax1.set_facecolor("#FFFFFF")
    passed_df = rules_df[rules_df["Status"] == "Lolos"].copy()
    failed_df = rules_df[rules_df["Status"] == "Tidak Lolos"].copy()

    ax1.scatter(
        failed_df["Support"] * 100.0,
        failed_df["Confidence"] * 100.0,
        s=failed_df["Lift"] * 130.0,
        color="#CBD5E1",
        edgecolor="#64748B",
        linewidth=1.1,
        alpha=0.75,
        label="Tidak Lolos Min. Confidence (< 60%)",
        zorder=3,
    )

    for _, row in passed_df.iterrows():
        lift_val = float(row["Lift"])
        if lift_val > 1.0 + 1e-6:
            col = TEAL_PASS
        elif abs(lift_val - 1.0) <= 1e-6:
            col = AMBER_ACCENT
        else:
            col = CORAL_FAIL

        ax1.scatter(
            float(row["Support"]) * 100.0,
            float(row["Confidence"]) * 100.0,
            s=lift_val * 180.0,
            color=col,
            edgecolor=COFFEE_DARK,
            linewidth=1.3,
            alpha=0.90,
            zorder=4,
        )

    ax1.axhline(
        min_confidence * 100.0,
        color=CORAL_FAIL,
        linestyle="--",
        linewidth=1.8,
        label=f"Minimum Confidence ({min_confidence*100:.0f}%)",
    )

    # Anotasi aturan-aturan yang lolos tanpa saling menumpuk
    seen_coords: Dict[Tuple[int, int], int] = {}
    for idx_r, (_, row) in enumerate(passed_df.iterrows()):
        sx = float(row["Support"]) * 100.0
        cy = float(row["Confidence"]) * 100.0
        coord_key = (round(sx), round(cy))
        occ = seen_coords.get(coord_key, 0)
        seen_coords[coord_key] = occ + 1
        if round(cy) >= 99 and round(sx) < 30:
            dx, dy = -1.5, 4.3
        elif round(cy) >= 99:
            dx, dy = 1.4, -4.8
        elif sx > 50:
            dx, dy = -16.5, (3.2 if occ % 2 == 0 else -4.2)
        else:
            dx = 1.4
            dy = 3.0 if occ % 2 == 0 else -4.6
        short_label = f"{row['Antecedent']} -> {row['Consequent']} (L={row['Lift']:.2f})"
        ax1.annotate(
            short_label,
            xy=(sx, cy),
            xytext=(sx + dx, cy + dy),
            fontsize=7.8,
            fontweight="bold",
            color=COFFEE_DARK,
            arrowprops=dict(arrowstyle="-", color="#94A3B8", lw=0.8),
        )

    ax1.set_xlim(19, 68)
    ax1.set_ylim(25, 112)
    ax1.set_xlabel("Support (%)", fontsize=10.8, fontweight="bold", color=COFFEE_DARK)
    ax1.set_ylabel("Confidence (%)", fontsize=10.8, fontweight="bold", color=COFFEE_DARK)
    ax1.set_title(
        "Sebaran Seluruh Kandidat Association Rules\n(Ukuran Lingkaran Proporsional terhadap Lift)",
        fontsize=12,
        fontweight="bold",
        color=COFFEE_DARK,
    )
    ax1.grid(True, linestyle=":", alpha=0.55)

    p_pos = mpatches.Patch(color=TEAL_PASS, label="Lolos & Lift > 1 (Asosiasi Positif)")
    p_neu = mpatches.Patch(color=AMBER_ACCENT, label="Lolos & Lift = 1 (Independen)")
    p_neg = mpatches.Patch(color=CORAL_FAIL, label="Lolos & Lift < 1 (Asosiasi Negatif)")
    p_fail = mpatches.Patch(color="#CBD5E1", label="Tidak Lolos (< 60% Confidence)")
    ax1.legend(handles=[p_pos, p_neu, p_neg, p_fail], loc="lower right", fontsize=8.3, frameon=True, facecolor=CREAM_BG)

    # --- PANEL KANAN: Ranking Lift untuk Aturan yang Lolos Confidence ---
    ax2.set_facecolor("#FFFFFF")
    ranked = passed_df.iloc[::-1].copy()
    rule_names = [f"{{{r['Antecedent']}}} -> {{{r['Consequent']}}}" for _, r in ranked.iterrows()]
    lifts = [float(r["Lift"]) for _, r in ranked.iterrows()]
    confs = [float(r["Confidence"]) * 100.0 for _, r in ranked.iterrows()]

    bar_cols = []
    for lv in lifts:
        if lv > 1.0 + 1e-6:
            bar_cols.append(TEAL_PASS)
        elif abs(lv - 1.0) <= 1e-6:
            bar_cols.append(AMBER_ACCENT)
        else:
            bar_cols.append(CORAL_FAIL)

    bars = ax2.barh(rule_names, lifts, color=bar_cols, edgecolor=COFFEE_DARK, linewidth=0.9, height=0.58)
    ax2.axvline(1.0, color=COFFEE_DARK, linestyle="--", linewidth=1.8, label="Batas Netral (Lift = 1.00)")

    for bar, lv, cf in zip(bars, lifts, confs):
        label_x = max(lv + 0.03, 1.03) if lv > 0.90 else lv + 0.03
        ax2.text(
            label_x,
            bar.get_y() + bar.get_height() / 2.0,
            f"Lift = {lv:.4f}  (Conf: {cf:.1f}%)",
            va="center",
            ha="left",
            fontsize=8.8,
            fontweight="bold",
            color=COFFEE_DARK,
        )

    ax2.set_xlim(0, max(lifts) + 0.58)
    ax2.set_xlabel("Nilai Lift", fontsize=10.8, fontweight="bold", color=COFFEE_DARK)
    ax2.set_title(
        f"Evaluasi Nilai Lift pada Aturan yang Lolos Confidence >= {min_confidence*100:.0f}%\n"
        "(Membuktikan Confidence Tinggi Tetap Wajib Diuji dengan Lift)",
        fontsize=12,
        fontweight="bold",
        color=COFFEE_DARK,
    )
    ax2.grid(axis="x", linestyle=":", alpha=0.55)
    ax2.set_axisbelow(True)
    ax2.legend(loc="lower right", fontsize=8.8, frameon=True, facecolor=CREAM_BG)

    fig.suptitle(
        "Analisis Association Rules CoffeeMatch – Support, Confidence, dan Lift",
        fontsize=14.5,
        fontweight="bold",
        color=COFFEE_DARK,
        y=0.99,
    )
    plt.tight_layout(rect=[0, 0, 1, 0.95])
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=220, bbox_inches="tight", facecolor=CREAM_BG)
    plt.close(fig)
