from datetime import datetime
from typing import List
from model.pelanggan import Pelanggan
from model.layanan import LayananLaundry


class TransaksiLaundry:
    URUTAN_STATUS = [
        "DITERIMA", "DICUCI", "DIKERINGKAN",
        "DISETRIKA", "SIAP_DIAMBIL", "SELESAI"
    ]

    def __init__(self, no_nota: str, pelanggan: Pelanggan):
        self.__no_nota = no_nota
        self.__pelanggan = pelanggan
        self.__tanggal_masuk = datetime.now()
        self.__status_cucian = "DITERIMA"
        self.__total_bayar = 0.0
        self.__daftar_layanan: List[LayananLaundry] = []
        self.__daftar_qty: List[float] = []
        self.__daftar_subtotal: List[float] = []

    def tambah_layanan(self, layanan: LayananLaundry, qty: float):
        self.__daftar_layanan.append(layanan)
        self.__daftar_qty.append(qty)
        self.__daftar_subtotal.append(layanan.hitung_biaya(qty))

    def ubah_status(self, status_baru: str):
        if status_baru not in self.URUTAN_STATUS:
            raise ValueError(f"Status '{status_baru}' tidak valid.")

        indeks_lama = self.URUTAN_STATUS.index(self.__status_cucian)
        indeks_baru = self.URUTAN_STATUS.index(status_baru)

        if indeks_baru != indeks_lama + 1:
            raise ValueError(
                f"Status harus berurutan setelah {self.__status_cucian}"
            )
        self.__status_cucian = status_baru

    def hitung_total_akhir(self) -> float:
        total = sum(self.__daftar_subtotal)
        diskon = total * self.__pelanggan.cek_diskon_member()
        self.__total_bayar = total - diskon
        return self.__total_bayar

    @property
    def no_nota(self) -> str:
        return self.__no_nota

    @property
    def pelanggan(self) -> Pelanggan:
        return self.__pelanggan

    @property
    def tanggal_masuk(self) -> datetime:
        return self.__tanggal_masuk

    @tanggal_masuk.setter
    def tanggal_masuk(self, value: datetime):
        self.__tanggal_masuk = value

    @property
    def status_cucian(self) -> str:
        return self.__status_cucian

    @status_cucian.setter
    def status_cucian(self, value: str):
        self.__status_cucian = value

    @property
    def total_bayar(self) -> float:
        return self.__total_bayar

    @total_bayar.setter
    def total_bayar(self, value: float):
        self.__total_bayar = value

    @property
    def daftar_layanan(self) -> List[LayananLaundry]:
        return self.__daftar_layanan

    @property
    def daftar_qty(self) -> List[float]:
        return self.__daftar_qty

    @property
    def daftar_subtotal(self) -> List[float]:
        return self.__daftar_subtotal