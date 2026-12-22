# Tahap 4: pencarian rute wisata Sumatera Barat memakai A* dan Greedy.
# Node adalah kota atau destinasi, edge adalah jalan penghubung
# dengan bobot jarak kilometer perkiraan dari sheet Edge_Rute.

import heapq
import math
from pathlib import Path

from openpyxl import load_workbook

FILE_DATA = Path(__file__).parent / "data_wisata_sumbar.xlsx"


def baca_peta():
    # Baca node beserta koordinatnya dan edge beserta jaraknya dari Excel.
    wb = load_workbook(FILE_DATA, read_only=True)
    koordinat = {}
    for node, latitude, longitude in wb["Node_Rute"].iter_rows(
            min_row=2, values_only=True):
        if node:
            koordinat[str(node)] = (float(latitude), float(longitude))

    graf = {node: [] for node in koordinat}
    for dari, ke, jarak in wb["Edge_Rute"].iter_rows(
            min_row=2, values_only=True):
        if dari and ke:
            graf[str(dari)].append((str(ke), float(jarak)))
            graf[str(ke)].append((str(dari), float(jarak)))
    return koordinat, graf


def jarak_lurus(koordinat, node_a, node_b):
    # Heuristik h: perkiraan sisa jarak garis lurus memakai rumus haversine.
    lat_a, lon_a = koordinat[node_a]
    lat_b, lon_b = koordinat[node_b]
    radius_bumi = 6371
    d_lat = math.radians(lat_b - lat_a)
    d_lon = math.radians(lon_b - lon_a)
    a = (math.sin(d_lat / 2) ** 2
         + math.cos(math.radians(lat_a)) * math.cos(math.radians(lat_b))
         * math.sin(d_lon / 2) ** 2)
    return 2 * radius_bumi * math.asin(math.sqrt(a))


def cari_rute(koordinat, graf, awal, tujuan, metode="astar"):
    # A* menilai simpul dengan f = g + h.
    # g adalah jarak yang sudah ditempuh, h perkiraan sisa jarak.
    # Greedy hanya menilai h, jadi terlihat paling dekat tetapi
    # hasilnya belum tentu paling pendek.
    antrean = []
    heapq.heappush(antrean, (0, awal))
    jarak_ditempuh = {awal: 0}
    asal = {awal: None}
    dikunjungi = []

    while antrean:
        _, node = heapq.heappop(antrean)
        if node in dikunjungi:
            continue
        dikunjungi.append(node)
        if node == tujuan:
            break
        for tetangga, jarak in graf[node]:
            jarak_baru = jarak_ditempuh[node] + jarak
            if tetangga not in jarak_ditempuh or jarak_baru < jarak_ditempuh[tetangga]:
                jarak_ditempuh[tetangga] = jarak_baru
                asal[tetangga] = node
                h = jarak_lurus(koordinat, tetangga, tujuan)
                if metode == "astar":
                    nilai = jarak_baru + h
                else:
                    nilai = h
                heapq.heappush(antrean, (nilai, tetangga))

    if tujuan not in asal:
        return None, None, dikunjungi

    # Susun rute dari tujuan mundur ke awal, lalu balik urutannya.
    rute = []
    node = tujuan
    while node is not None:
        rute.append(node)
        node = asal[node]
    rute.reverse()
    return rute, jarak_ditempuh[tujuan], dikunjungi


def nama_rapi(node):
    # Padang_Panjang menjadi Padang Panjang untuk ditampilkan.
    return node.replace("_", " ")
