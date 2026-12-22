CREATE TABLE IF NOT EXISTS tasks (id SERIAL PRIMARY KEY, title TEXT, description TEXT, done BOOLEAN);
INSERT INTO tasks(title, description, done)
SELECT seed.title, seed.description, seed.done
FROM (VALUES
    ('Task1', 'Buy Milk', FALSE),
    ('Task2', 'Buy Eggs', FALSE),
    ('Task3', 'Buy Flour', FALSE)
) AS seed(title, description, done)
WHERE NOT EXISTS (SELECT 1 FROM tasks);