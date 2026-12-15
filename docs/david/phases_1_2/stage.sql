-- New schema only. No grants to application roles. No shared table references.
CREATE SCHEMA david_plan_b_20261215;
REVOKE ALL ON SCHEMA david_plan_b_20261215 FROM PUBLIC;
SET LOCAL search_path TO david_plan_b_20261215, pg_catalog;
CREATE TABLE data_sources (
 source_id text PRIMARY KEY, url text NOT NULL, scope text NOT NULL,
 external_clearance boolean NOT NULL DEFAULT false CHECK (NOT external_clearance)
);
INSERT INTO data_sources VALUES
 ('hf','https://huggingface.co/datasets/feregrino/yugioh-decks/tree/fec4b99af4353978c2efd5320c9c52c3c75f479b','Internal Plan B evaluation only. Attribution to feregrino, labelled CC BY-SA 3.0. No player fields.',false),
 ('history','https://github.com/DawnbrandBots/yaml-yugi-limit-regulation','Internal reconstruction. Delayed changes and October 2025 correction documented in research register.',false),
 ('catalog','https://ygoprodeck.com/api-guide/','Existing project ID, release and section fields for matching only.',false);
CREATE TABLE ingestion_runs (
 run_id integer PRIMARY KEY, source_id text NOT NULL REFERENCES data_sources,
 imported_at timestamptz NOT NULL DEFAULT current_timestamp, payload_sha256 char(64) NOT NULL,
 unit text NOT NULL, fetched int NOT NULL, loaded int NOT NULL, rejected int NOT NULL, reserve int NOT NULL,
 CHECK (fetched=loaded+rejected+reserve)
);
CREATE TABLE cards (
 card_id int PRIMARY KEY, is_extra_deck boolean NOT NULL, tcg_release_date date, run_id int NOT NULL REFERENCES ingestion_runs
);
CREATE TABLE banlists (
 banlist_id date PRIMARY KEY, format text NOT NULL DEFAULT 'tcg' CHECK(format='tcg'),
 effective_date date GENERATED ALWAYS AS (banlist_id) STORED, run_id int NOT NULL REFERENCES ingestion_runs
);
CREATE TABLE banlist_entries (
 banlist_id date REFERENCES banlists, card_id int REFERENCES cards,
 status text NOT NULL CHECK(status IN ('limited','semi_limited','forbidden')),
 max_copies int GENERATED ALWAYS AS (CASE status WHEN 'forbidden' THEN 0 WHEN 'limited' THEN 1 ELSE 2 END) STORED,
 PRIMARY KEY(banlist_id,card_id)
);
CREATE TABLE tournaments (
 name text PRIMARY KEY, start_date date NOT NULL, banlist_id date NOT NULL REFERENCES banlists,
 calendar text NOT NULL, publication text NOT NULL, run_id int NOT NULL REFERENCES ingestion_runs,
 CHECK(banlist_id<=start_date), UNIQUE(name,start_date,banlist_id)
);
CREATE TABLE decks (
 deck_id text PRIMARY KEY, event_name text NOT NULL, event_date date NOT NULL,
 banlist_id date NOT NULL, placement text NOT NULL, content_hash char(64) NOT NULL UNIQUE,
 near_duplicate_group int NOT NULL, shard int NOT NULL, source_record int NOT NULL,
 run_id int NOT NULL REFERENCES ingestion_runs,
 role text NOT NULL DEFAULT 'test_only' CHECK(role='test_only'),
 results_verified boolean NOT NULL DEFAULT false CHECK(NOT results_verified),
 UNIQUE(shard,source_record), FOREIGN KEY(event_name,event_date,banlist_id) REFERENCES tournaments(name,start_date,banlist_id)
);
CREATE TABLE deck_cards (
 deck_id text REFERENCES decks, card_id int REFERENCES cards,
 section text CHECK(section IN ('main','extra','side')), quantity int NOT NULL CHECK(quantity BETWEEN 1 AND 3),
 PRIMARY KEY(deck_id,card_id,section)
);
CREATE TABLE data_quality_issues (
 run_id int REFERENCES ingestion_runs, event_name text NOT NULL REFERENCES tournaments(name),
 shard int, source_record int, reasons jsonb NOT NULL CHECK(jsonb_array_length(reasons)>0),
 PRIMARY KEY(run_id,shard,source_record)
);
INSERT INTO ingestion_runs(run_id,source_id,payload_sha256,unit,fetched,loaded,rejected,reserve)
VALUES (1,'catalog',$1,'referenced IDs',780,780,0,0),(2,'history',$1,'restriction rows',2230,2230,0,0),
 (3,'hf',$1,'structurally screened YCS decks',127,100,18,9);
INSERT INTO cards SELECT id,extra,released,1 FROM jsonb_to_recordset($1::jsonb) x(id int,extra boolean,released date);
INSERT INTO banlists(banlist_id,run_id) SELECT value::date,2 FROM jsonb_array_elements_text($1::jsonb);
INSERT INTO banlist_entries(banlist_id,card_id,status) SELECT day,cid,status FROM jsonb_to_recordset($1::jsonb) x(day date,cid int,status text);
INSERT INTO tournaments SELECT event,event_date,banlist_date,calendar,publication,3 FROM jsonb_to_recordset($1::jsonb) x(event text,event_date date,banlist_date date,calendar text,publication text);
INSERT INTO decks(deck_id,event_name,event_date,banlist_id,placement,content_hash,near_duplicate_group,shard,source_record,run_id)
 SELECT x.id,x.event,t.start_date,t.banlist_id,x.placement,x.digest,x.grp,x.shard,x.record,3
 FROM jsonb_to_recordset($1::jsonb) x(id text,event text,placement text,digest text,grp int,shard int,record int)
 JOIN tournaments t ON t.name=x.event;
INSERT INTO deck_cards SELECT id,cid,section,qty FROM jsonb_to_recordset($1::jsonb) x(id text,cid int,section text,qty int);
INSERT INTO data_quality_issues SELECT 3,event,shard,record,reasons FROM jsonb_to_recordset($1::jsonb) x(event text,shard int,record int,reasons jsonb);
REVOKE ALL ON ALL TABLES IN SCHEMA david_plan_b_20261215 FROM PUBLIC;
