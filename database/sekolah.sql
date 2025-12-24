-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1
-- Waktu pembuatan: 24 Des 2025 pada 13.50
-- Versi server: 10.4.32-MariaDB
-- Versi PHP: 8.2.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `sekolah`
--

-- --------------------------------------------------------

--
-- Struktur dari tabel `absensi`
--

CREATE TABLE `absensi` (
  `id` int(11) NOT NULL,
  `nisn` varchar(20) DEFAULT NULL,
  `tanggal` date DEFAULT NULL,
  `status` varchar(20) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data untuk tabel `absensi`
--

INSERT INTO `absensi` (`id`, `nisn`, `tanggal`, `status`) VALUES
(1, '2150', '2025-12-23', 'Hadir'),
(2, '2151', '2025-12-23', 'Hadir'),
(3, '2152', '2025-12-23', 'Hadir'),
(4, '2150', '2025-12-22', 'Sakit'),
(5, '2151', '2025-12-22', 'Tidak Hadir'),
(6, '2152', '2025-12-22', 'Izin');

-- --------------------------------------------------------

--
-- Struktur dari tabel `hasil_rapot`
--

CREATE TABLE `hasil_rapot` (
  `id` int(11) NOT NULL,
  `nisn` varchar(20) DEFAULT NULL,
  `total_nilai` decimal(10,2) DEFAULT NULL,
  `rata_rata` decimal(5,2) DEFAULT NULL,
  `ranking` int(11) DEFAULT NULL,
  `mapel_tidak_lulus` int(11) DEFAULT NULL,
  `status` enum('LULUS','TIDAK LULUS') DEFAULT NULL,
  `tanggal` datetime DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data untuk tabel `hasil_rapot`
--

INSERT INTO `hasil_rapot` (`id`, `nisn`, `total_nilai`, `rata_rata`, `ranking`, `mapel_tidak_lulus`, `status`, `tanggal`) VALUES
(10, '2150', 933.00, 82.65, 1, 0, 'LULUS', '2025-12-24 19:49:21'),
(11, '2151', 1482.00, 74.10, 2, 0, 'LULUS', '2025-12-24 19:49:21'),
(12, '2152', 0.00, 0.00, 3, 0, 'TIDAK LULUS', '2025-12-24 19:49:21');

-- --------------------------------------------------------

--
-- Struktur dari tabel `nilai`
--

CREATE TABLE `nilai` (
  `id_nilai` int(11) NOT NULL,
  `nisn` varchar(20) DEFAULT NULL,
  `id_pelajaran` int(11) DEFAULT NULL,
  `tugas1` int(11) DEFAULT NULL,
  `tugas2` int(11) DEFAULT NULL,
  `tugas3` int(11) DEFAULT NULL,
  `quis1` int(11) DEFAULT NULL,
  `tugas4` int(11) DEFAULT NULL,
  `tugas5` int(11) DEFAULT NULL,
  `tugas6` int(11) DEFAULT NULL,
  `quis2` int(11) DEFAULT NULL,
  `uts` int(11) DEFAULT NULL,
  `uas` int(11) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data untuk tabel `nilai`
--

INSERT INTO `nilai` (`id_nilai`, `nisn`, `id_pelajaran`, `tugas1`, `tugas2`, `tugas3`, `quis1`, `tugas4`, `tugas5`, `tugas6`, `quis2`, `uts`, `uas`) VALUES
(1, '2150', 4, 79, 81, 83, 80, 85, 86, 89, 90, 88, 92),
(2, '2151', 2, 71, 75, 78, 76, 79, 80, 79, 80, 81, 80),
(3, '2151', 4, 70, 71, 69, 70, 70, 69, 71, 70, 70, 73),
(4, '2150', 2, 80, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL);

-- --------------------------------------------------------

--
-- Struktur dari tabel `pelajaran`
--

CREATE TABLE `pelajaran` (
  `id_pelajaran` int(11) NOT NULL,
  `nama_pelajaran` varchar(50) NOT NULL,
  `kkm` int(11) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data untuk tabel `pelajaran`
--

INSERT INTO `pelajaran` (`id_pelajaran`, `nama_pelajaran`, `kkm`) VALUES
(1, 'Bahasa Inggris', 75),
(2, 'PPKN', 70),
(3, 'Penjaskes', 75),
(4, 'Bahasa Jawa', 70),
(5, 'Bahasa Indonesia', 75),
(6, 'Matematika', 75),
(7, 'Seni Budaya', 78);

-- --------------------------------------------------------

--
-- Struktur dari tabel `siswa`
--

CREATE TABLE `siswa` (
  `nisn` varchar(20) NOT NULL,
  `nama` varchar(100) NOT NULL,
  `email_ortu` varchar(100) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data untuk tabel `siswa`
--

INSERT INTO `siswa` (`nisn`, `nama`, `email_ortu`) VALUES
('2150', 'Raflan Putri', 'aleonorakimberly@gmail.com'),
('2151', 'rainita renjana', 'ifebi5702@gmail.com'),
('2152', 'Ciara Rahmadani', NULL);

--
-- Indexes for dumped tables
--

--
-- Indeks untuk tabel `absensi`
--
ALTER TABLE `absensi`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `nisn` (`nisn`,`tanggal`);

--
-- Indeks untuk tabel `hasil_rapot`
--
ALTER TABLE `hasil_rapot`
  ADD PRIMARY KEY (`id`);

--
-- Indeks untuk tabel `nilai`
--
ALTER TABLE `nilai`
  ADD PRIMARY KEY (`id_nilai`),
  ADD KEY `nisn` (`nisn`),
  ADD KEY `id_pelajaran` (`id_pelajaran`);

--
-- Indeks untuk tabel `pelajaran`
--
ALTER TABLE `pelajaran`
  ADD PRIMARY KEY (`id_pelajaran`);

--
-- Indeks untuk tabel `siswa`
--
ALTER TABLE `siswa`
  ADD PRIMARY KEY (`nisn`);

--
-- AUTO_INCREMENT untuk tabel yang dibuang
--

--
-- AUTO_INCREMENT untuk tabel `absensi`
--
ALTER TABLE `absensi`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=7;

--
-- AUTO_INCREMENT untuk tabel `hasil_rapot`
--
ALTER TABLE `hasil_rapot`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=13;

--
-- AUTO_INCREMENT untuk tabel `nilai`
--
ALTER TABLE `nilai`
  MODIFY `id_nilai` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=5;

--
-- AUTO_INCREMENT untuk tabel `pelajaran`
--
ALTER TABLE `pelajaran`
  MODIFY `id_pelajaran` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=8;

--
-- Ketidakleluasaan untuk tabel pelimpahan (Dumped Tables)
--

--
-- Ketidakleluasaan untuk tabel `nilai`
--
ALTER TABLE `nilai`
  ADD CONSTRAINT `nilai_ibfk_1` FOREIGN KEY (`nisn`) REFERENCES `siswa` (`nisn`) ON DELETE CASCADE ON UPDATE CASCADE,
  ADD CONSTRAINT `nilai_ibfk_2` FOREIGN KEY (`id_pelajaran`) REFERENCES `pelajaran` (`id_pelajaran`) ON DELETE CASCADE ON UPDATE CASCADE;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
