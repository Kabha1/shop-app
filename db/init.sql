-- Runs once, the first time the database starts with an empty volume.
CREATE TABLE IF NOT EXISTS products (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(100) NOT NULL,
  price DECIMAL(8, 2) NOT NULL
);
INSERT INTO products (name, price) VALUES
  ('Coffee mug', 35.00),
  ('Notebook', 22.50),
  ('Backpack', 110.00);
