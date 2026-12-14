from datetime import datetime
from types import SimpleNamespace


class TransaksiController:
    URUTAN_STATUS = [
        "DITERIMA",
        "DICUCI",
        "DIKERINKAN",
        "DISETRIKA",
        "SIAP_DIAMBIL",
        "SELESAI",
    ]

    def __init__(self, dao, view):
        self.dao = dao
        self.view = view

    def _panggil_dao(self, kandidat_method: list, *args, default=None, wajib=True):
        for nama in kandidat_method:
            if hasattr(self.dao, nama) and callable(getattr(self.dao, nama)):
                return getattr(self.dao, nama)(*args)
        if wajib:
            raise AttributeError(
                f"Method tidak ditemukan di {type(self.dao).__name__}: {kandidat_method}"
            )
        return default

    def generate_no_nota(self) -> str:
        hasil = self._panggil_dao(
            ["generate_no_nota", "buat_no_nota", "get_next_no_nota"],
            wajib=False,
        )
        if hasil:
            return str(hasil)
        sekarang = datetime.now().strftime("%Y%m%d-%H%M%S")
        return f"NOTA-{sekarang}"

    def ambil_daftar_layanan(self) -> list:
        data = self._panggil_dao(
            [
                "ambil_daftar_layanan",
                "get_daftar_layanan",
                "ambil_layanan",
                "get_layanan",
                "ambil_semua_layanan",
                "get_semua_layanan",
                "get_all_layanan",
            ],
            default=[],
            wajib=False,
        )
        return list(data) if data else []

    def ambil_daftar_transaksi(self) -> list:
        data = self._panggil_dao(
            [
                "ambil_daftar_transaksi",
                "get_daftar_transaksi",
                "ambil_transaksi",
                "get_transaksi",
                "ambil_semua_transaksi",
                "get_semua_transaksi",
                "get_all_transaksi",
            ],
            default=[],
            wajib=False,
        )
        return list(data) if data else []

    def tambah_pelanggan_baru(self, id_pelanggan: str, nama: str, no_hp: str, is_member: bool):
        if not id_pelanggan or not nama:
            self.view.tampilkan_error("ID Pelanggan dan Nama wajib diisi.")
            return False

        try:
            self._panggil_dao(
                [
                    "tambah_pelanggan_baru",
                    "tambah_pelanggan",
                    "insert_pelanggan",
                    "simpan_pelanggan",
                ],
                id_pelanggan,
                nama,
                no_hp,
                bool(is_member),
            )
            status_member = "Member (Diskon 10%)" if is_member else "Non-Member"
            self.view.tampilkan_pesan(
                f"Pelanggan '{nama}' ({id_pelanggan}) berhasil ditambahkan [{status_member}]."
            )
            return True
        except Exception as err:
            self.view.tampilkan_error(f"Gagal menambah pelanggan: {err}")
            return False

    def _hitung_item_dan_subtotal(self, item: tuple) -> tuple[float, dict]:
        mode = str(item[0]).upper()

        if mode == "KILOAN":
            # Format: ('KILOAN', id_lyn, nama, tarif, berat_kg, is_exp)
            _, id_lyn, nama, tarif, berat_kg, is_exp = item
            tarif = float(tarif)
            berat_kg = float(berat_kg)
            is_exp = bool(is_exp)
            biaya_express = (tarif * berat_kg * 0.5) if is_exp else 0.0
            subtotal = (tarif * berat_kg) + biaya_express
            detail = {
                "tipe": "KILOAN",
                "id_layanan": id_lyn,
                "nama_layanan": nama,
                "tarif": tarif,
                "berat_kg": berat_kg,
                "is_express": is_exp,
                "subtotal": subtotal,
            }
            return subtotal, detail

        if mode == "SATUAN":
            # Format: ('SATUAN', id_lyn, nama, tarif, jenis_item, biaya_rawat, qty)
            _, id_lyn, nama, tarif, jenis_item, biaya_rawat, qty = item
            tarif = float(tarif)
            biaya_rawat = float(biaya_rawat)
            qty = int(qty)
            subtotal = ((tarif + biaya_rawat) * qty)
            detail = {
                "tipe": "SATUAN",
                "id_layanan": id_lyn,
                "nama_layanan": nama,
                "tarif": tarif,
                "jenis_item": jenis_item,
                "biaya_perawatan": biaya_rawat,
                "qty": qty,
                "subtotal": subtotal,
            }
            return subtotal, detail

        raise ValueError(f"Tipe item tidak dikenal: {mode}")

    def _cek_status_member(self, id_pelanggan: str) -> bool:
        pelanggan = self._panggil_dao(
            [
                "ambil_pelanggan_by_id",
                "get_pelanggan_by_id",
                "cari_pelanggan",
                "get_pelanggan",
            ],
            id_pelanggan,
            default=None,
            wajib=False,
        )
        if isinstance(pelanggan, dict):
            return bool(pelanggan.get("is_member", False))
        if pelanggan is not None and hasattr(pelanggan, "is_member"):
            return bool(pelanggan.is_member)
        return False

    def buat_transaksi(self, no_nota: str, id_pelanggan: str, daftar_item_input: list):
        if not no_nota or not id_pelanggan:
            self.view.tampilkan_error("No. Nota dan ID Pelanggan wajib diisi.")
            return False
        if not daftar_item_input:
            self.view.tampilkan_error("Daftar item transaksi tidak boleh kosong.")
            return False

        try:
            total_kotor = 0.0
            detail_items = []
            for item in daftar_item_input:
                sub, detail = self._hitung_item_dan_subtotal(item)
                total_kotor += sub
                detail_items.append(detail)

            is_member = self._cek_status_member(id_pelanggan)
            diskon = total_kotor * 0.10 if is_member else 0.0
            total_bayar = total_kotor - diskon

            # Coba panggil method simpan transaksi di DAO dengan fleksibilitas parameter
            disimpan = False
            for nama_method in [
                "buat_transaksi",
                "simpan_transaksi",
                "insert_transaksi",
                "tambah_transaksi",
            ]:
                if hasattr(self.dao, nama_method) and callable(getattr(self.dao, nama_method)):
                    fn = getattr(self.dao, nama_method)
                    try:
                        fn(no_nota, id_pelanggan, daftar_item_input, total_bayar, "DITERIMA")
                    except TypeError:
                        try:
                            fn(no_nota, id_pelanggan, total_bayar, "DITERIMA", detail_items)
                        except TypeError:
                            fn(no_nota, id_pelanggan, total_bayar, "DITERIMA")
                    disimpan = True
                    break

            if not disimpan:
                raise AttributeError("Method simpan transaksi tidak ditemukan di DAO.")

            self.view.tampilkan_pesan(f"Transaksi {no_nota} berhasil dibuat (Status: DITERIMA).")
            if is_member:
                self.view.tampilkan_pesan(f"Diskon member 10% diterapkan: -Rp{diskon:,.0f}")
            self.view.tampilkan_total_bayar(no_nota, total_bayar)
            return True

        except Exception as err:
            self.view.tampilkan_error(f"Gagal membuat transaksi: {err}")
            return False

    def ubah_status_cucian(self, no_nota: str, status_baru: str):
        status_norm = str(status_baru).strip().upper()
        if status_norm not in self.URUTAN_STATUS:
            self.view.tampilkan_error(
                f"Status '{status_norm}' tidak valid. Gunakan: {' -> '.join(self.URUTAN_STATUS)}"
            )
            return False

        try:
            self._panggil_dao(
                [
                    "ubah_status_cucian",
                    "ubah_status",
                    "update_status_cucian",
                    "update_status",
                ],
                no_nota,
                status_norm,
            )
            self.view.tampilkan_pesan(f"Status nota {no_nota} diperbarui menjadi {status_norm}.")
            return True
        except Exception as err:
            self.view.tampilkan_error(f"Gagal mengubah status cucian: {err}")
            return False

    def _normalisasi_transaksi_obj(self, data_trx, no_nota_fallback: str):
        if hasattr(data_trx, "no_nota") and hasattr(data_trx, "pelanggan"):
            return data_trx

        if isinstance(data_trx, dict):
            no_nota = data_trx.get("no_nota", no_nota_fallback)
            nama_pel = (
                data_trx.get("nama_pelanggan")
                or (
                    data_trx.get("pelanggan", {}).get("nama")
                    if isinstance(data_trx.get("pelanggan"), dict)
                    else None
                )
                or data_trx.get("id_pelanggan", "-")
            )
            status = data_trx.get("status_cucian") or data_trx.get("status", "-")
            total = float(data_trx.get("total_bayar") or data_trx.get("total", 0))
            return SimpleNamespace(
                no_nota=no_nota,
                pelanggan=SimpleNamespace(nama=nama_pel),
                status_cucian=status,
                total_bayar=total,
            )

        raise ValueError("Format data transaksi tidak dikenali.")

    def lacak_status_cucian(self, no_nota: str):
        if not no_nota:
            self.view.tampilkan_error("No. Nota tidak boleh kosong.")
            return False

        try:
            data_trx = self._panggil_dao(
                [
                    "lacak_status_cucian",
                    "ambil_transaksi_by_nota",
                    "get_transaksi_by_nota",
                    "cari_transaksi",
                    "get_transaksi",
                ],
                no_nota,
                default=None,
                wajib=False,
            )

            if not data_trx:
                self.view.tampilkan_error(f"Transaksi dengan No. Nota '{no_nota}' tidak ditemukan.")
                return False

            trx_obj = self._normalisasi_transaksi_obj(data_trx, no_nota)
            riwayat = self._panggil_dao(
                [
                    "ambil_riwayat_status",
                    "get_riwayat_status",
                    "riwayat_status",
                ],
                no_nota,
                default=None,
                wajib=False,
            )

            self.view.tampilkan_detail_transaksi(trx_obj, riwayat=riwayat)
            return True

        except Exception as err:
            self.view.tampilkan_error(f"Gagal melacak status nota: {err}")
            return False