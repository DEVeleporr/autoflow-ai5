CREATE TABLE reservations (po TEXT PRIMARY KEY, invoice TEXT UNIQUE NOT NULL REFERENCES invoices(id));
INSERT INTO reservations SELECT po,invoice FROM ledger;
ALTER TABLE jobs ADD COLUMN dispatch_mode TEXT NOT NULL DEFAULT 'unknown';
