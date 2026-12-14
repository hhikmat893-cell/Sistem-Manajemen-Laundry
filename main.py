from model.pelanggan import Pelanggan
from model.layanan import LaundryKiloan, LaundrySatuan
from model.transaksi import TransaksiLaundry
from model.database import TransaksiDAO
from view.laundry_view import LaundryView
from controller.transaksi_controller import TransaksiController


def main():
    dao = TransaksiDAO()
    view = LaundryView()
    controller = TransaksiController(dao, view)

    pel = Pelanggan("P001", "Budi", "08123456789", True)
    trx = TransaksiLaundry("NOTA-001", pel)

    trx.tambah_layanan(LaundryKiloan("LYN01", "Cuci Kiloan", 7000, 3, False), 3)
    trx.tambah_layanan(LaundrySatuan("LYN03", "Cuci Jas", 15000, "Jas", 5000), 2)

    controller.proses_transaksi_baru(trx)
    controller.ubah_status_cucian("NOTA-001", "DICUCI")
    controller.lacak_status_cucian("NOTA-001")

    # Uji validasi lompat status (akan ditolak)
    controller.ubah_status_cucian("NOTA-001", "SELESAI")


if __name__ == "__main__":
    main()