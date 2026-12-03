CREATE TABLE IF NOT EXISTS rooms (
    id      INTEGER PRIMARY KEY,
    name    TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS students (
    id          INTEGER PRIMARY KEY,
    name        TEXT NOT NULL,
    birthday    DATE NOT NULL,
    sex         CHAR(1) NOT NULL
                CHECK (sex IN ('M', 'F')),
    room_id      INTEGER NOT NULL
                REFERENCES rooms (id)

);

DO $$
BEGIN
    IF EXISTS (
        SELECT 1
        FROM information_schema.columns
        WHERE table_schema = current_schema()
          AND table_name = 'students'
          AND column_name = 'room'
    ) THEN
        ALTER TABLE students RENAME COLUMN room TO room_id;
    END IF;
END $$;
