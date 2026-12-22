-- Lab 40, migration 002: EXPAND. Only adds; nothing that version 3.0 uses is changed or removed.
ALTER TABLE products ADD COLUMN stock INT NOT NULL DEFAULT 10;
UPDATE products SET stock = 3 WHERE name = 'Backpack';
