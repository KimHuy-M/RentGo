BEGIN;
SET LOCAL search_path=rentgo,public;
CREATE TABLE recovery(person uuid PRIMARY KEY REFERENCES account,digest text UNIQUE NOT NULL,expires timestamptz NOT NULL);
CREATE TABLE throttle(key text PRIMARY KEY,started timestamptz NOT NULL,hits integer NOT NULL);
CREATE TABLE private_file(document_id uuid PRIMARY KEY REFERENCES document,body bytea NOT NULL);
CREATE TABLE reminder(booking_id uuid REFERENCES booking,kind text,pickup timestamptz,PRIMARY KEY(booking_id,kind,pickup));
CREATE INDEX due_booking ON booking(pickup) WHERE status IN ('ST-01','ST-02');
COMMIT;