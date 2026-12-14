import mysql.connector
from typing import Optional
from model.layanan import LaundryKiloan
from model.pelanggan import Pelanggan
from model.transaksi import TransaksiLaundry


class KoneksiDB:
    def __init__(self):
        self.__host = "localhost"
        self.__port = 3306
        self.__database = "db_laundry"
        self.__user = "root"
        self.__password = ""

    def get_connection(self):
        return mysql.connector.connect(
            host=self.__host,
            port=self.__port,
            database=self.__database,
            user=self.__user,
            password=self.__password
        )


class TransaksiDAO:
    def __init__(self):
        self.__db = KoneksiDB()

    def simpan_transaksi(self, trx: TransaksiLaundry):
        trx.hitung_total_akhir()
        conn = self.__db.get_connection()
        cursor = conn.cursor()
        try:
            conn.start_transaction()

            sql_trx = """
                INSERT INTO transaksi
                (no_nota, id_pelanggan, tanggal_masuk, status_cucian, total_bayar)
                VALUES (%s, %s, %s, %s, %s)
            """
            cursor.execute(sql_trx, (
                trx.no_nota,
                trx.pelanggan.id_pelanggan,
                trx.tanggal_masuk,
                trx.status_cucian,
                trx.total_bayar
            ))

            sql_detail = """
                INSERT INTO detail_transaksi
                (no_nota, id_layanan, qty, is_express, subtotal)
                VALUES (%s, %s, %s, %s, %s)
            """
            batch_data = []
            for i, layanan in enumerate(trx.daftar_layanan):
                is_exp = isinstance(layanan, LaundryKiloan) and layanan.is_express
                batch_data.append((
                    trx.no_nota,
                    layanan.id_layanan,
                    trx.daftar_qty[i],
                    is_exp,
                    trx.daftar_subtotal[i]
                ))
            cursor.executemany(sql_detail, batch_data)

            self._catat_riwayat(cursor, trx.no_nota, trx.status_cucian)
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            cursor.close()
            conn.close()

    def cari_by_no_nota(self, no_nota: str) -> Optional[TransaksiLaundry]:
        conn = self.__db.get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            sql = """
                SELECT t.*, p.nama, p.no_hp, p.is_member
                FROM transaksi t
                JOIN pelanggan p ON p.id_pelanggan = t.id_pelanggan
                WHERE t.no_nota = %s
            """
            cursor.execute(sql, (no_nota,))
            row = cursor.fetchone()
            if not row:
                return None

            pel = Pelanggan(
                row["id_pelanggan"],
                row["nama"],
                row["no_hp"],
                bool(row["is_member"])
            )
            trx = TransaksiLaundry(row["no_nota"], pel)
            trx.tanggal_masuk = row["tanggal_masuk"]
            trx.status_cucian = row["status_cucian"]
            trx.total_bayar = float(row["total_bayar"])
            return trx
        finally:
            cursor.close()
            conn.close()

    def update_status(self, no_nota: str, status_baru: str):
        conn = self.__db.get_connection()
        cursor = conn.cursor()
        try:
            conn.start_transaction()
            cursor.execute(
                "UPDATE transaksi SET status_cucian = %s WHERE no_nota = %s",
                (status_baru, no_nota)
            )
            self._catat_riwayat(cursor, no_nota, status_baru)
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            cursor.close()
            conn.close()

    def _catat_riwayat(self, cursor, no_nota: str, status: str):
        cursor.execute(
            "INSERT INTO riwayat_status (no_nota, status) VALUES (%s, %s)",
            (no_nota, status)
        )