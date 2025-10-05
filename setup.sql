-- 1. Membuat database baru
CREATE DATABASE bisindo_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- 2. Menggunakan database yang baru dibuat
USE bisindo_db;

-- 3. Membuat tabel untuk menyimpan data pengguna
CREATE TABLE user (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(20) NOT NULL UNIQUE,
    password VARCHAR(60) NOT NULL
);