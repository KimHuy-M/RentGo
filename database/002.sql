BEGIN;
CREATE TABLE rentgo.session_token(
 digest text PRIMARY KEY, person uuid NOT NULL REFERENCES rentgo.account ON DELETE CASCADE,
 expires timestamptz NOT NULL DEFAULT now()+interval '12 hours');
CREATE INDEX session_person ON rentgo.session_token(person);
COMMIT;