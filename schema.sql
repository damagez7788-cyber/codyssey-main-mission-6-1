-- SQLite 전용. 모든 연결에서 외래 키 검사를 켠다.
PRAGMA foreign_keys = ON;
CREATE TABLE clients (
 id INTEGER PRIMARY KEY,
 code TEXT NOT NULL UNIQUE,
 label TEXT NOT NULL
);
CREATE TABLE technicians (
 id INTEGER PRIMARY KEY,
 code TEXT NOT NULL UNIQUE,
 label TEXT NOT NULL
);
CREATE TABLE work_orders (
 id INTEGER PRIMARY KEY,
 client_id INTEGER NOT NULL REFERENCES clients(id) ON DELETE RESTRICT,
 technician_id INTEGER NOT NULL REFERENCES technicians(id) ON DELETE RESTRICT,
 title TEXT NOT NULL,
 status TEXT NOT NULL CHECK(status IN ('scheduled','in_progress','done')),
 estimated_minutes INTEGER NOT NULL CHECK(estimated_minutes>0)
);
CREATE TABLE work_logs (
 id INTEGER PRIMARY KEY,
 order_id INTEGER NOT NULL REFERENCES work_orders(id) ON DELETE CASCADE,
 note TEXT NOT NULL,
 minutes INTEGER NOT NULL CHECK(minutes>0)
);
