from model.transaksi import TransaksiLaundry


class LaundryView:
    def tampilkan_pesan(self, pesan: str):
        print(f"[INFO] {pesan}")

    def tampilkan_error(self, pesan_error: str):
        print(f"[ERROR] {pesan_error}")

    def tampilkan_total_bayar(self, no_nota: str, total: float):
        print(f"Total Bayar ({no_nota}) : Rp{total:,.0f}")

    def tampilkan_detail_transaksi(self, trx: TransaksiLaundry):
        print("=== DETAIL PELACAKAN LAUNDRY ===")
        print(f"No. Nota   : {trx.no_nota}")
        print(f"Pelanggan  : {trx.pelanggan.nama}")
        print(f"Status     : {trx.status_cucian}")
        print(f"Total Bayar: Rp{trx.total_bayar:,.0f}")
        print("================================")