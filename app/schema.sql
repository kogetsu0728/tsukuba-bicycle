DROP TABLE IF EXISTS post_cautions;
DROP TABLE IF EXISTS post_photos;
DROP TABLE IF EXISTS caution_types;
DROP TABLE IF EXISTS posts;

CREATE TABLE posts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    body TEXT NOT NULL,
    posted_at TEXT NOT NULL,
    latitude REAL NOT NULL,
    longitude REAL NOT NULL
);

CREATE TABLE post_photos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    post_id INTEGER NOT NULL,
    image_path TEXT NOT NULL,
    display_order INTEGER NOT NULL DEFAULT 0,
    FOREIGN KEY (post_id) REFERENCES posts(id) ON DELETE CASCADE
);

CREATE TABLE caution_types (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE post_cautions (
    post_id INTEGER NOT NULL,
    caution_type_id INTEGER NOT NULL,
    PRIMARY KEY (post_id, caution_type_id),
    FOREIGN KEY (post_id) REFERENCES posts(id) ON DELETE CASCADE,
    FOREIGN KEY (caution_type_id) REFERENCES caution_types(id)
);

INSERT INTO caution_types (name)
VALUES
    ('水たまり'),
    ('通行止め'),
    ('工事中'),
    ('段差'),
    ('滑りやすい');
