from model.database import TransaksiDAO
from model.transaksi import TransaksiLaundry
from view.laundry_view import LaundryView


class TransaksiController:
    def __init__(self, dao: TransaksiDAO, view: LaundryView):
        self.__dao = dao
        self.__view = view

    def proses_transaksi_baru(self, trx: TransaksiLaundry):
        try:
            self.__dao.simpan_transaksi(trx)
            self.__view.tampilkan_pesan(f"Transaksi {trx.no_nota} berhasil disimpan.")
            self.__view.tampilkan_total_bayar(trx.no_nota, trx.total_bayar)
        except Exception as e:
            self.__view.tampilkan_error(f"Gagal menyimpan transaksi: {e}")

    def ubah_status_cucian(self, no_nota: str, status_baru: str):
        try:
            trx = self.__dao.cari_by_no_nota(no_nota)
            if trx is None:
                self.__view.tampilkan_error(f"Nomor nota {no_nota} tidak ditemukan.")
                return

            trx.ubah_status(status_baru)
            self.__dao.update_status(no_nota, status_baru)
            self.__view.tampilkan_pesan(
                f"Status nota {no_nota} diperbarui menjadi: {status_baru}"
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
            else:
                self.__view.tampilkan_detail_transaksi(trx)
        except Exception as e:
            self.__view.tampilkan_error(f"Gagal mengambil data: {e}")