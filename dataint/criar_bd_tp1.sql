-- Cria a base de dados do teu projeto (caso ainda não exista)
CREATE DATABASE IF NOT EXISTS tp1_db
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- Cria o utilizador tp1_26427 com password 'henrique'
CREATE USER IF NOT EXISTS 'tp1_26427'@'localhost' IDENTIFIED BY 'henrique';
CREATE USER IF NOT EXISTS 'tp1_26427'@'127.0.0.1' IDENTIFIED BY 'henrique';

-- Garante que o tipo de autenticação é compatível com Python
ALTER USER 'tp1_26427'@'localhost' IDENTIFIED WITH mysql_native_password BY 'henrique';
ALTER USER 'tp1_26427'@'127.0.0.1' IDENTIFIED WITH mysql_native_password BY 'henrique';

-- Dá acesso total à base de dados tp1_db
GRANT ALL PRIVILEGES ON tp1_db.* TO 'tp1_26427'@'localhost';
GRANT ALL PRIVILEGES ON tp1_db.* TO 'tp1_26427'@'127.0.0.1';

-- Guarda as alterações
FLUSH PRIVILEGES;
