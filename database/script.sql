
CREATE DATABASE IF NOT EXISTS demo;
USE demo;

CREATE TABLE roles (
    id_role INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(50) NOT NULL UNIQUE
);
CREATE TABLE users (
    id_user INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(150) NOT NULL,
    login VARCHAR(100) NOT NULL UNIQUE,
    password VARCHAR(100) NOT NULL,
    role_id INT NOT NULL,
    FOREIGN KEY (role_id) REFERENCES roles(id_role)
);
INSERT INTO roles (name) VALUES ('Клиент'), ('Менеджер'), ('Администратор');
INSERT INTO users (full_name, login, password, role_id) VALUES
('Иванов Иван Иванович',    'client',  '123', 1),
('Петрова Мария Сергеевна', 'manager', '123', 2),
('Сидоров Алексей Петрович','admin',   '123', 3);

CREATE TABLE categories(
id_cat INT AUTO_INCREMENT PRIMARY KEY,
name VARCHAR(255) NOT NULL UNIQUE
);

INSERT INTO categories (name) VALUES
('Кроссовки'), ('Ботинки'), ('Туфли'), ('Сапоги'), ('Сандалии');

CREATE TABLE suppliers (
    id_supl INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(150) NOT NULL UNIQUE
);

INSERT INTO suppliers (name) VALUES
('ООО СпортТрейд'), ('ИП Краснов'), ('ООО ЕвроОбувь');

CREATE TABLE manufacturers(
id_man INT AUTO_INCREMENT PRIMARY KEY,
name VARCHAR(150) NOT NULL UNIQUE
);

INSERT INTO manufacturers(name) VALUES
('Nike'),
('Adidas'),
('Ecco'),
('Respect'),
('Zara Shoes');

CREATE TABLE products (
    id_pr INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(200) NOT NULL,
    description VARCHAR(255),
    category_id INT NOT NULL,
    supplier_id INT NOT NULL,
    manufacturer_id INT NOT NULL,
    price DECIMAL(10,2) NOT NULL,
    quantity INT NOT NULL DEFAULT 0,
    discount INT NOT NULL DEFAULT 0,
    img VARCHAR(300) DEFAULT NULL,
    FOREIGN KEY (category_id) REFERENCES categories(id_cat),
    FOREIGN KEY (supplier_id) REFERENCES suppliers(id_supl),
    FOREIGN KEY (manufacturer_id) REFERENCES manufacturers(id_man)
);

INSERT INTO products(name, description, category_id, supplier_id, manufacturer_id, price, quantity, discount, img) VALUES
('Nike Air Max 90', 'Для бега',   1, 1, 1, 8990.00,  15, 0,  'nikeair.png'),
('Adidas Ultraboost', 'Для ходьбы',  1, 1, 1, 12500.00, 8,  20, 'adidasultra.png'),
('Ecco Track 25',  'Зимние ботинки',  2, 3, 3,  9800.00,  5,  10, 'ecco.png'),
('Ralf Ringer Classic', 'Праздничные туфли',  3, 2, 4,  6500.00,  0,  0,  'ralf.png'),
('Rieker Ankle Boot', 'Весенние ботинки', 2, 3, 5, 7200.00,  12, 5,  'rieker.png'),
('Nike Tanjun', 'Ультратонкие',  1, 1, 1, 5490.00,  20, 25, 'niketan.png'),
('Adidas Gazelle', 'Редкие', 1, 1, 2, 7800.00,  3,  0,  'gazelle.png');

INSERT INTO products (name, description, category_id, supplier_id, manufacturer_id, price, quantity, discount, img)
VALUES
('Кроссовки 1', 'Тестик 1', 1, 1, 1, 8990.00, 15, 0, 'test1.png'),
('Кроссовки 2', 'Тестик 2', 1, 1, 1, 12500.00, 20, 20, 'test2.png');

CREATE TABLE pickup_points(
id_pick INT AUTO_INCREMENT PRIMARY KEY,
address VARCHAR(255) NOT NULL
);

INSERT INTO pickup_points(address)
VALUES
('ул. Сосновая 1'),
('ул. Березовая 2'),
('ул. Лесная 3');

CREATE TABLE statuses(
id_stat INT AUTO_INCREMENT PRIMARY KEY,
name VARCHAR(255)
);

INSERT INTO statuses(name) VALUES
('Новый'),
('Отменен'),
('В обработке'),
('Отправлен'),
('В доставке'),
('Доставлен');


CREATE TABLE orders(
    id_ord INT AUTO_INCREMENT PRIMARY KEY,
    client_id INT,
    article INT NOT NULL,
    status_id INT,
    address_pick INT NOT NULL,
    order_date DATETIME NOT NULL DEFAULT NOW(),
    delivery_date DATETIME NOT NULL,
    overall_price DECIMAL(10, 2),
    FOREIGN KEY (client_id) REFERENCES users(id_user),
    FOREIGN KEY (address_pick) REFERENCES pickup_points(id_pick),
    FOREIGN KEY (status_id) REFERENCES statuses(id_stat)
    );

INSERT INTO orders (client_id, article, status_id, address_pick, order_date, delivery_date) VALUES
(1, 1001, 1, 1, '2025-03-01 10:00:00', '2025-03-05 12:00:00'),
(1, 1002, 1, 1, '2025-03-10 09:00:00', '2025-03-15 12:00:00'),
(2, 1003, 2, 2, '2025-03-18 14:00:00', '2025-03-25 12:00:00'),
(3, 1004, 4, 3, '2025-03-20 11:00:00', '2025-03-26 12:00:00'),
(2, 1005, 5, 2, '2025-03-22 16:00:00', '2025-03-30 12:00:00');

CREATE TABLE order_items(
  id_order_item INT AUTO_INCREMENT PRIMARY KEY,
  order_id INT NOT NULL,
  product_id INT NOT NULL,
  quantity INT,
  FOREIGN KEY (order_id) REFERENCES orders(id_ord),
  FOREIGN KEY (product_id) REFERENCES products(id_pr)
);

INSERT INTO order_items(order_id, product_id, quantity) VALUES
(1, 1, 1),
(1, 3, 1),
(2, 6, 2),
(3, 3, 1),
(4, 1, 1),
(5, 6, 3);
