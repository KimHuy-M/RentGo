-- Initial reservation tables only. Apply in a fresh development database.
BEGIN;
CREATE EXTENSION IF NOT EXISTS btree_gist;
CREATE TABLE vehicle(id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,name text NOT NULL,rate bigint NOT NULL CHECK(rate>0),published boolean NOT NULL DEFAULT false);
CREATE TABLE rental(ref uuid PRIMARY KEY,vehicle bigint NOT NULL REFERENCES vehicle,start_at timestamptz NOT NULL,finish_at timestamptz NOT NULL,total bigint NOT NULL CHECK(total>0),paid bigint NOT NULL DEFAULT 0 CHECK(paid>=0),status text NOT NULL CHECK(status IN ('ST-01','ST-02','ST-03','ST-04','ST-05','ST-06')),CHECK(finish_at>start_at),
EXCLUDE USING gist(vehicle WITH =,tstzrange(start_at,finish_at,'[)') WITH &&) WHERE(status IN ('ST-01','ST-02','ST-03')));
COMMIT;
