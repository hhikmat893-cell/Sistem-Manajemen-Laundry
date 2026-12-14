class Pelanggan:
    def __init__(self, id_pelanggan: str, nama: str, no_hp: str, is_member: bool):
        self.__id_pelanggan = id_pelanggan
        self.__nama = nama
        self.__no_hp = no_hp
        self.__is_member = is_member

    def cek_diskon_member(self) -> float:
        return 0.10 if self.__is_member else 0.0

    @property
    def id_pelanggan(self) -> str:
        return self.__id_pelanggan

    @property
    def nama(self) -> str:
        return self.__nama

    @nama.setter
    def nama(self, value: str):
        self.__nama = value

    @property
    def no_hp(self) -> str:
        return self.__no_hp

    @no_hp.setter
    def no_hp(self, value: str):
        self.__no_hp = value

    @property
    def is_member(self) -> bool:
        return self.__is_member

    @is_member.setter
    def is_member(self, value: bool):
        self.__is_member = value