CREATE DATABASE IF NOT EXISTS db_laundry;
USE db_laundry;

CREATE TABLE pelanggan (
    id_pelanggan VARCHAR(10)  PRIMARY KEY,
    nama         VARCHAR(100) NOT NULL,
    no_hp        VARCHAR(15),
    is_member    BOOLEAN      NOT NULL DEFAULT FALSE
);

CREATE TABLE layanan (
    id_layanan      VARCHAR(10)  PRIMARY KEY,
    nama_layanan    VARCHAR(100) NOT NULL,
    tipe            ENUM('KILOAN','SATUAN') NOT NULL,
    tarif_dasar     DECIMAL(10,2) NOT NULL,
    jenis_item      VARCHAR(50)  NULL,
    biaya_perawatan DECIMAL(10,2) NOT NULL DEFAULT 0
);

CREATE TABLE transaksi (
    no_nota       VARCHAR(20)   PRIMARY KEY,
    id_pelanggan  VARCHAR(10)   NOT NULL,
    tanggal_masuk DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
    status_cucian VARCHAR(20)   NOT NULL DEFAULT 'DITERIMA',
    total_bayar   DECIMAL(12,2) NOT NULL DEFAULT 0,
    FOREIGN KEY (id_pelanggan) REFERENCES pelanggan(id_pelanggan)
);

CREATE TABLE detail_transaksi (
    id_detail  INT AUTO_INCREMENT PRIMARY KEY,
    no_nota    VARCHAR(20)   NOT NULL,
    id_layanan VARCHAR(10)   NOT NULL,
    qty        DECIMAL(8,2)  NOT NULL,
    is_express BOOLEAN       NOT NULL DEFAULT FALSE,
    subtotal   DECIMAL(12,2) NOT NULL,
    FOREIGN KEY (no_nota)    REFERENCES transaksi(no_nota),
    FOREIGN KEY (id_layanan) REFERENCES layanan(id_layanan)
);

CREATE TABLE riwayat_status (
    id_riwayat INT AUTO_INCREMENT PRIMARY KEY,
    no_nota    VARCHAR(20) NOT NULL,
    status     VARCHAR(20) NOT NULL,
    waktu      DATETIME    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (no_nota) REFERENCES transaksi(no_nota)
);

-- Data awal pelanggan & layanan
INSERT INTO pelanggan VALUES
 ('P001', 'Budi', '08123456789', TRUE);

INSERT INTO layanan VALUES
 ('LYN01', 'Cuci Kiloan Reguler', 'KILOAN', 7000, NULL, 0),
 ('LYN02', 'Cuci Kiloan Express', 'KILOAN', 7000, NULL, 0),
 ('LYN03', 'Cuci Jas', 'SATUAN', 15000, 'Jas', 5000),
 ('LYN04', 'Cuci Selimut', 'SATUAN', 20000, 'Selimut', 5000);