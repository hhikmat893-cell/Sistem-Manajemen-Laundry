from model.database import TransaksiDAO
from model.pelanggan import Pelanggan
from model.layanan import LaundryKiloan, LaundrySatuan
from model.transaksi import TransaksiLaundry
from view.laundry_view import LaundryView


class TransaksiController:
    def __init__(self, dao: TransaksiDAO, view: LaundryView):
        self.__dao = dao
        self.__view = view

    # --- HELPER & DATA MASTER ---
    def generate_no_nota(self) -> str:
        urutan = self.__dao.hitung_jumlah_transaksi() + 1
        return f"NOTA-{urutan:03d}"

    def ambil_daftar_layanan(self) -> list:
        try:
            return self.__dao.ambil_semua_layanan()
        except Exception as e:
            self.__view.tampilkan_error(f"Gagal memuat daftar layanan: {e}")
            return []

    def ambil_daftar_transaksi(self) -> list:
        try:
            return self.__dao.ambil_semua_transaksi()
        except Exception as e:
            self.__view.tampilkan_error(f"Gagal memuat daftar transaksi: {e}")
            return []

    # --- KELOLA PELANGGAN ---
    def tambah_pelanggan_baru(self, id_pelanggan: str, nama: str, no_hp: str, is_member: bool):
        try:
            if not id_pelanggan.strip() or not nama.strip():
                self.__view.tampilkan_error("ID Pelanggan dan Nama tidak boleh kosong.")
                return

            if self.__dao.cari_pelanggan(id_pelanggan) is not None:
                self.__view.tampilkan_error(f"ID Pelanggan {id_pelanggan} sudah terdaftar.")
                return

            pel = Pelanggan(id_pelanggan, nama, no_hp, is_member)
            self.__dao.simpan_pelanggan(pel)
            status_str = "Member (Diskon 10%)" if is_member else "Reguler"
            self.__view.tampilkan_pesan(f"Pelanggan {nama} ({status_str}) berhasil ditambahkan.")
        except Exception as e:
            self.__view.tampilkan_error(f"Gagal menambah pelanggan: {e}")

    # --- TRANSAKSI LAUNDRY ---
    def buat_transaksi(self, no_nota: str, id_pelanggan: str, daftar_item_input: list):
        try:
            pel = self.__dao.cari_pelanggan(id_pelanggan)
            if pel is None:
                self.__view.tampilkan_error(f"Pelanggan {id_pelanggan} tidak ditemukan. Daftarkan dulu.")
                return

            if not daftar_item_input:
                self.__view.tampilkan_error("Transaksi minimal harus memiliki 1 layanan.")
                return

            trx = TransaksiLaundry(no_nota, pel)
            estimasi_list = []

            for item in daftar_item_input:
                tipe = item[0].upper()
                if tipe == "KILOAN":
                    _, id_lyn, nama_lyn, tarif, berat_kg, is_exp = item
                    layanan = LaundryKiloan(id_lyn, nama_lyn, tarif, berat_kg, is_exp)
                    trx.tambah_layanan(layanan, berat_kg)
                    estimasi_list.append(f"{nama_lyn}: {layanan.estimasi_selesai()}")
                elif tipe == "SATUAN":
                    _, id_lyn, nama_lyn, tarif, jenis_item, biaya_rawat, qty = item
                    layanan = LaundrySatuan(id_lyn, nama_lyn, tarif, jenis_item, biaya_rawat)
                    trx.tambah_layanan(layanan, qty)
                    estimasi_list.append(f"{nama_lyn}: {layanan.estimasi_selesai()}")

            self.__dao.simpan_transaksi(trx)
            self.__view.tampilkan_pesan(f"Transaksi {no_nota} berhasil disimpan.")
            self.__view.tampilkan_total_bayar(no_nota, trx.total_bayar)
            self.__view.tampilkan_pesan("Estimasi selesai -> " + " | ".join(estimasi_list))
        except Exception as e:
            self.__view.tampilkan_error(f"Gagal memproses transaksi: {e}")

    def proses_transaksi_baru(self, trx: TransaksiLaundry):
        try:
            self.__dao.simpan_transaksi(trx)
            self.__view.tampilkan_pesan(f"Transaksi {trx.no_nota} berhasil disimpan.")
            self.__view.tampilkan_total_bayar(trx.no_nota, trx.total_bayar)
        except Exception as e:
            self.__view.tampilkan_error(f"Gagal menyimpan transaksi: {e}")

    # --- UPDATE & LACAK STATUS ---
    def ubah_status_cucian(self, no_nota: str, status_baru: str):
        try:
            trx = self.__dao.cari_by_no_nota(no_nota)
            if trx is None:
                self.__view.tampilkan_error(f"Nomor nota {no_nota} tidak ditemukan.")
                return

            trx.ubah_status(status_baru.upper())
            self.__dao.update_status(no_nota, status_baru.upper())
            self.__view.tampilkan_pesan(
                f"Status nota {no_nota} diperbarui menjadi: {status_baru.upper()}"
            )
        except ValueError as e:
            self.__view.tampilkan_error(f"Validasi gagal: {e}")
        except Exception as e:
            self.__view.tampilkan_error(f"Kesalahan database: {e}")

    def lacak_status_cucian(self, no_nota: str):
        try:
            trx = self.__dao.cari_by_no_nota(no_nota)
            if trx is None:
                self.__view.tampilkan_error(f"Data nota {no_nota} tidak ditemukan.")
                return

            riwayat = self.__dao.ambil_riwayat_status(no_nota)
            self.__view.tampilkan_detail_transaksi(trx, riwayat)
        except Exception as e:
            self.__view.tampilkan_error(f"Gagal mengambil data: {e}")