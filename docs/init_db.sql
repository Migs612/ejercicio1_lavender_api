-- =====================================================
-- Base de datos: LavenderTunes
-- Tabla: cancion
-- =====================================================

-- 1) Crear base de datos
DROP DATABASE IF EXISTS lavendertunes;
CREATE DATABASE IF NOT EXISTS lavendertunes
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

-- 2) Usar la base de datos
USE lavendertunes;

-- 3) Crear tabla cancion
CREATE TABLE cancion (
  id_cancion INT UNSIGNED AUTO_INCREMENT,
  titulo VARCHAR(200) NOT NULL,
  artista VARCHAR(200) NOT NULL,
  album VARCHAR(200) NULL,
  genero VARCHAR(100) NOT NULL,
  duracion INT NOT NULL COMMENT 'Duración en segundos',

  CONSTRAINT pk_cancion PRIMARY KEY (id_cancion)
);

-- =====================================================
-- 4) Datos de ejemplo (seed data)
-- =====================================================

INSERT INTO cancion (titulo, artista, album, genero, duracion)
VALUES
('Anti-Hero', 'Taylor Swift', 'Midnights', 'Pop', 200),
('drivers license', 'Olivia Rodrigo', 'SOUR', 'Pop-Rock', 242),
('Make You Mine', 'Madison Beer', 'Make You Mine', 'Dance-Pop', 185),
('Greedy', 'Tate McRae', 'SO CLOSE TO WHAT???', 'Pop', 212),
('Espresso', 'Sabrina Carpenter', 'Short n'' Sweet', 'Pop', 175),
('Thriller', 'Michael Jackson', 'Thriller', 'Pop', 357),
('Billie Jean', 'Michael Jackson', 'Thriller', 'Pop', 294),
('Creep', 'Radiohead', 'Pablo Honey', 'Alt Rock', 239),
('BIRDS OF A FEATHER', 'Billie Eilish', 'HIT ME HARD AND SOFT', 'Art Pop', 210),
('Last Nite', 'The Strokes', 'Is This It', 'Indie Rock', 203),
('Decode', 'Paramore', 'Riot!', 'Pop-Punk', 258),
('From Zero', 'Linkin Park', 'From Zero', 'Nu Metal', 195),
('Amor Completo', 'Mon Laferte', 'Mon Laferte Vol. 1', 'Latin Pop', 230),
('Blinding Lights', 'The Weeknd', 'After Hours', 'Synth-Pop', 200),
('Bohemian Rhapsody', 'Queen', 'A Night at the Opera', 'Rock', 354);

-- =====================================================
-- Usuario de base de datos para la aplicación LavenderTunes
-- =====================================================

-- Crear usuario (si no existe)
CREATE USER IF NOT EXISTS
'lavender'@'localhost'
IDENTIFIED BY 'lavender123';

-- Otorgar todos los permisos SOLO sobre la base lavendertunes
GRANT ALL PRIVILEGES ON lavendertunes.* TO 'lavender'@'localhost';

-- Aplicar cambios de privilegios
FLUSH PRIVILEGES;

-- SELECT * FROM cancion;
