/*
SQLyog Community
MySQL - 8.4.3 : Database - uas_pbo
*********************************************************************
*/

/*!40101 SET NAMES utf8 */;

/*!40101 SET SQL_MODE=''*/;

/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;
CREATE DATABASE /*!32312 IF NOT EXISTS*/`uas_pbo` /*!40100 DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci */ /*!80016 DEFAULT ENCRYPTION='N' */;

USE `uas_pbo`;

/* Hapus seluruh tabel uas_pbo dalam urutan anak -> induk */
DROP TABLE IF EXISTS `detail_transaksi`;
DROP TABLE IF EXISTS `transaksi`;
DROP TABLE IF EXISTS `menu`;
DROP TABLE IF EXISTS `kategori`;
DROP TABLE IF EXISTS `pelanggan`;
DROP TABLE IF EXISTS `admin`;
DROP TABLE IF EXISTS `user`;

/*Table structure for table `admin` */

CREATE TABLE `admin` (
  `id_admin` int NOT NULL AUTO_INCREMENT,
  `nama` varchar(100) NOT NULL,
  `username` varchar(30) NOT NULL,
  `password` varchar(255) NOT NULL,
  PRIMARY KEY (`id_admin`),
  UNIQUE KEY `username` (`username`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

/*Data for the table `admin` */

insert into `admin`(`id_admin`,`nama`,`username`,`password`) values
(1,'Pemilik Sari Kacang Hijau','admin','240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9'),
(2,'Kasir Bendo','kasir','f02b7c1e519e4fa436147f7e1399974f9510aa9c8e0cb8be29151eb540f9d214');

/*Table structure for table `pelanggan` */

CREATE TABLE `pelanggan` (
  `id_pelanggan` int NOT NULL AUTO_INCREMENT,
  `nama` varchar(100) NOT NULL,
  `no_hp` varchar(20) DEFAULT NULL,
  `alamat` text,
  PRIMARY KEY (`id_pelanggan`)
) ENGINE=InnoDB AUTO_INCREMENT=8 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

/*Data for the table `pelanggan` */

insert into `pelanggan`(`id_pelanggan`,`nama`,`no_hp`,`alamat`) values
(1,'Pembeli Langsung',NULL,NULL),
(2,'Budi Santoso','081234567890','Jl. Merdeka No. 10, Kota Blitar'),
(3,'Siti Aminah','085678901234','Jl. Anjasmoro No. 12, Kota Blitar'),
(4,'Agus Pratama','081345678901','Jl. Ahmad Yani No. 45, Kota Blitar'),
(5,'Dewi Lestari','082198765432','Jl. Raya Bendo No. 8, Kab. Blitar'),
(6,'Rudi Hartono','087811223344','Jl. Sudirman No. 23, Kab. Blitar'),
(7,'Ratna Sari','085233445566','Jl. Veteran No. 17, Kota Blitar');

/*Table structure for table `kategori` */

CREATE TABLE `kategori` (
  `id_kategori` int NOT NULL AUTO_INCREMENT,
  `nama_kategori` varchar(50) NOT NULL,
  PRIMARY KEY (`id_kategori`),
  UNIQUE KEY `nama_kategori` (`nama_kategori`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

/*Data for the table `kategori` */

insert into `kategori`(`id_kategori`,`nama_kategori`) values
(2,'Bubur'),
(1,'Minuman');

/*Table structure for table `menu` */

CREATE TABLE `menu` (
  `id_menu` int NOT NULL AUTO_INCREMENT,
  `nama_menu` varchar(100) NOT NULL,
  `harga` decimal(10,2) NOT NULL,
  `keterangan` enum('Tersedia','Habis') NOT NULL DEFAULT 'Tersedia',
  `ukuran_ml` int DEFAULT NULL,
  `id_kategori` int NOT NULL,
  PRIMARY KEY (`id_menu`),
  KEY `id_kategori` (`id_kategori`),
  CONSTRAINT `menu_ibfk_1` FOREIGN KEY (`id_kategori`) REFERENCES `kategori` (`id_kategori`) ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

/*Data for the table `menu` */

insert into `menu`(`id_menu`,`nama_menu`,`harga`,`keterangan`,`ukuran_ml`,`id_kategori`) values
(1,'Sari Kacang Ijo Original',10000.00,'Tersedia',350,1),
(2,'Sari Kacang Ijo Sea Salt Caramel',14000.00,'Tersedia',350,1),
(3,'Sari Kacang Ijo Cream Cheese',14000.00,'Tersedia',350,1),
(4,'Sari Kacang Ijo Milk Coffee',12000.00,'Tersedia',350,1),
(5,'Bubur Sumsum Sari Kacang Ijo Original',10000.00,'Tersedia',450,2);

/*Table structure for table `transaksi` */

CREATE TABLE `transaksi` (
  `id_transaksi` int NOT NULL AUTO_INCREMENT,
  `id_pelanggan` int NOT NULL,
  `tanggal` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `metode_pengambilan` varchar(30) NOT NULL,
  `metode_pembayaran` varchar(30) NOT NULL,
  `alamat` text,
  `wilayah` enum('Kota Blitar','Kabupaten Blitar') DEFAULT NULL,
  `ongkir` decimal(10,2) NOT NULL DEFAULT '0.00',
  `total_harga` decimal(10,2) NOT NULL DEFAULT '0.00',
  `status_transaksi` enum('Diproses','Siap Diambil','Siap Diantar','Selesai') NOT NULL DEFAULT 'Diproses',
  PRIMARY KEY (`id_transaksi`),
  KEY `id_pelanggan` (`id_pelanggan`),
  CONSTRAINT `transaksi_ibfk_1` FOREIGN KEY (`id_pelanggan`) REFERENCES `pelanggan` (`id_pelanggan`) ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=8 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

/*Data for the table `transaksi` (total_harga dihitung otomatis di bawah) */

insert into `transaksi`(`id_transaksi`,`id_pelanggan`,`tanggal`,`metode_pengambilan`,`metode_pembayaran`,`alamat`,`wilayah`,`ongkir`,`total_harga`,`status_transaksi`) values
(1,2,'2026-12-01 10:15:00','Diantar','Transfer Bank','Jl. Merdeka No. 10, Kota Blitar','Kota Blitar',0.00,0.00,'Selesai'),
(2,3,'2026-12-02 14:30:00','Pick Up','Tunai',NULL,NULL,0.00,0.00,'Selesai'),
(3,4,'2026-12-03 09:45:00','Diantar','QRIS','Jl. Ahmad Yani No. 45, Kota Blitar','Kota Blitar',0.00,0.00,'Siap Diantar'),
(4,5,'2026-12-04 16:20:00','Pick Up','QRIS',NULL,NULL,0.00,0.00,'Siap Diambil'),
(5,1,'2026-12-05 11:10:00','Pick Up','Tunai',NULL,NULL,0.00,0.00,'Diproses'),
(6,6,'2026-12-06 13:05:00','Diantar','Transfer Bank','Jl. Sudirman No. 23, Kab. Blitar','Kabupaten Blitar',20000.00,0.00,'Diproses'),
(7,7,'2026-12-07 10:40:00','Pick Up','Tunai',NULL,NULL,0.00,0.00,'Selesai');

/*Table structure for table `detail_transaksi` */

CREATE TABLE `detail_transaksi` (
  `id_detail` int NOT NULL AUTO_INCREMENT,
  `id_transaksi` int NOT NULL,
  `id_menu` int NOT NULL,
  `jumlah` int NOT NULL,
  `harga` decimal(10,2) NOT NULL,
  `subtotal` decimal(10,2) NOT NULL,
  PRIMARY KEY (`id_detail`),
  KEY `id_transaksi` (`id_transaksi`),
  KEY `id_menu` (`id_menu`),
  CONSTRAINT `detail_transaksi_ibfk_1` FOREIGN KEY (`id_transaksi`) REFERENCES `transaksi` (`id_transaksi`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `detail_transaksi_ibfk_2` FOREIGN KEY (`id_menu`) REFERENCES `menu` (`id_menu`) ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=14 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

/*Data for the table `detail_transaksi` */

insert into `detail_transaksi`(`id_detail`,`id_transaksi`,`id_menu`,`jumlah`,`harga`,`subtotal`) values
(1,1,1,2,10000.00,20000.00),
(2,4,1,3,10000.00,30000.00),
(3,7,1,1,10000.00,10000.00),
(4,3,2,2,14000.00,28000.00),
(5,6,2,1,14000.00,14000.00),
(6,2,3,1,14000.00,14000.00),
(7,4,3,1,14000.00,14000.00),
(8,3,4,1,12000.00,12000.00),
(9,5,4,2,12000.00,24000.00),
(10,7,4,1,12000.00,12000.00),
(11,1,5,1,10000.00,10000.00),
(12,5,5,2,10000.00,20000.00),
(13,6,5,1,10000.00,10000.00);

/* Hitung total_harga tiap transaksi = SUM(subtotal detail) + ongkir */
update `transaksi` t
join (
  select `id_transaksi`, sum(`subtotal`) as `subtotal_menu`
  from `detail_transaksi`
  group by `id_transaksi`
) d on d.`id_transaksi` = t.`id_transaksi`
set t.`total_harga` = d.`subtotal_menu` + t.`ongkir`;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;
