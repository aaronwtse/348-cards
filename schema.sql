CREATE TABLE IF NOT EXISTS sets (
    set_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    name         TEXT    NOT NULL,
    game         TEXT    NOT NULL,
    release_year INTEGER
);

CREATE TABLE IF NOT EXISTS card_types (
    type_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    type_name TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS rarities (
    rarity_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    rarity_name TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS cards (
    card_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    name      TEXT    NOT NULL,
    cost      INTEGER NOT NULL CHECK(cost >= 0),
    power     INTEGER,
    price     REAL    NOT NULL CHECK(price >= 0),
    set_id    INTEGER,
    type_id   INTEGER,
    rarity_id INTEGER,
    FOREIGN KEY (set_id)    REFERENCES sets(set_id),
    FOREIGN KEY (type_id)   REFERENCES card_types(type_id),
    FOREIGN KEY (rarity_id) REFERENCES rarities(rarity_id)
);

CREATE INDEX IF NOT EXISTS idx_cards_set    ON cards(set_id);
CREATE INDEX IF NOT EXISTS idx_cards_type   ON cards(type_id);
CREATE INDEX IF NOT EXISTS idx_cards_rarity ON cards(rarity_id);
CREATE INDEX IF NOT EXISTS idx_cards_cost   ON cards(cost);
CREATE INDEX IF NOT EXISTS idx_cards_price  ON cards(price);

INSERT INTO sets (name, game, release_year) VALUES
    ('Base Set',                       'Pokemon',            1999),
    ('Obsidian Flames',                'Pokemon',            2023),
    ('Descent of the King of Knights', 'Cardfight Vanguard', 2011),
    ('Genesis of the Five Greats',     'Cardfight Vanguard', 2018);

INSERT INTO card_types (type_name) VALUES
    ('Creature'),
    ('Spell'),
    ('Item'),
    ('Resource');

INSERT INTO rarities (rarity_name) VALUES
    ('Common'),
    ('Uncommon'),
    ('Rare'),
    ('Ultra Rare');

-- cost: energy cost for Pokemon, grade for Cardfight Vanguard units
INSERT INTO cards (name, cost, power, price, set_id, type_id, rarity_id) VALUES
    ('Charizard',                     4,  100, 350.00, 1, 1, 3),
    ('Blastoise',                     4,  100, 120.00, 1, 1, 3),
    ('Pikachu',                       1,   40,  15.00, 1, 1, 1),
    ('Professor Oak',                 0, NULL,   5.00, 1, 2, 2),
    ('Potion',                        0, NULL,   1.00, 1, 3, 1),
    ('Fire Energy',                   0, NULL,   0.25, 1, 4, 1),
    ('Charizard ex',                  3,  180,  25.00, 2, 1, 3),
    ('Blaster Blade',                 2, 9000,   8.00, 3, 1, 3),
    ('Dragonic Overlord',             3, 11000, 12.00, 3, 1, 4),
    ('Majesty Lord Blaster',          3, 11000,  6.00, 3, 1, 3),
    ('Dragonic Overlord "The End"',   3, 11000, 20.00, 4, 1, 4);