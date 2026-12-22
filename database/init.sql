-- TaskFlow schema (also created by the backend on startup if missing)
CREATE TABLE IF NOT EXISTS tasks (
    id         SERIAL PRIMARY KEY,
    title      VARCHAR(200) NOT NULL,
    course     VARCHAR(100) NOT NULL DEFAULT '',
    priority   VARCHAR(10)  NOT NULL DEFAULT 'Medium',
    due_date   VARCHAR(20)  NOT NULL DEFAULT '',
    completed  BOOLEAN      NOT NULL DEFAULT FALSE,
    created_at TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP
);
