from abc import ABC, abstractmethod


class LayananLaundry(ABC):
    def __init__(self, id_layanan: str, nama_layanan: str, tarif_dasar: float):
        self._id_layanan = id_layanan
        self._nama_layanan = nama_layanan
        self._tarif_dasar = tarif_dasar

    @abstractmethod
    def hitung_biaya(self, qty: float) -> float:
        pass

    @abstractmethod
    def estimasi_selesai(self) -> str:
        pass

    @property
    def id_layanan(self) -> str:
        return self._id_layanan

    @property
    def nama_layanan(self) -> str:
        return self._nama_layanan

    @property
    def tarif_dasar(self) -> float:
        return self._tarif_dasar


class LaundryKiloan(LayananLaundry):
    def __init__(self, id_layanan: str, nama_layanan: str, tarif_dasar: float,
                 berat_kg: float, is_express: bool):
        super().__init__(id_layanan, nama_layanan, tarif_dasar)
        self.__berat_kg = berat_kg
        self.__is_express = is_express

    def hitung_biaya(self, qty: float) -> float:
        biaya = qty * self._tarif_dasar
        return biaya * 1.5 if self.__is_express else biaya

    def estimasi_selesai(self) -> str:
        return "6 jam" if self.__is_express else "2 hari"

    @property
    def berat_kg(self) -> float:
        return self.__berat_kg

    @property
    def is_express(self) -> bool:
        return self.__is_express


class LaundrySatuan(LayananLaundry):
    def __init__(self, id_layanan: str, nama_layanan: str, tarif_dasar: float,
                 jenis_item: str, biaya_perawatan: float):
        super().__init__(id_layanan, nama_layanan, tarif_dasar)
        self.__jenis_item = jenis_item
        self.__biaya_perawatan = biaya_perawatan

    def hitung_biaya(self, qty: float) -> float:
        return qty * (self._tarif_dasar + self.__biaya_perawatan)

    def estimasi_selesai(self) -> str:
        return "3 hari"

    @property
    def jenis_item(self) -> str:
        return self.__jenis_item

    @property
    def biaya_perawatan(self) -> float:
        return self.__biaya_perawatan