CREATE DATABASE IF NOT EXISTS sistema_veterinaria;
CREATE USER IF NOT EXISTS 'vete_user'@'%' IDENTIFIED BY 'humita_123';
GRANT ALL PRIVILEGES ON sistema_veterinaria.* TO 'vete_user'@'%';
FLUSH PRIVILEGES;