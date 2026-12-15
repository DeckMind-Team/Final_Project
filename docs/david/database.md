# Database appendix · seven core tables
Generated from [schema.sql](../../db/schema.sql). The diagram shows keys and relationships within scope. Other foreign keys remain in the dictionary.

```mermaid
erDiagram
    cards {
        integer card_id PK
        text name
        integer archetype_id FK
        bigint last_ingestion_run_id FK
    }
    deck_cards {
        bigint deck_id PK, FK
        integer card_id PK, FK
        deck_section section PK
        smallint quantity
    }
    decks {
        bigint deck_id PK
        uuid owner_user_id FK
        smallint source_id FK
        bigint tournament_id FK
        bigint parent_deck_id FK
        text name
        integer banlist_id FK
        date event_date
        bigint ingestion_run_id FK
    }
    tournaments {
        bigint tournament_id PK
        smallint source_id FK
        text name
        integer banlist_id FK
        bigint ingestion_run_id FK
    }
    banlists {
        integer banlist_id PK
        date effective_date
    }
    banlist_entries {
        integer banlist_id PK, FK
        integer card_id PK, FK
        ban_status status
    }
    data_sources {
        smallint source_id PK
        text name
    }
    cards ||--o{ deck_cards : appears_in
    decks ||--o{ deck_cards : contains
    cards ||--o{ banlist_entries : restricted_by
    banlists ||--o{ banlist_entries : defines
    banlists |o--o{ tournaments : applies_to
    banlists |o--o{ decks : checks
    data_sources ||--o{ tournaments : supplies
    data_sources |o--o{ decks : supplies
    tournaments |o--o{ decks : hosts
    decks |o--o{ decks : parent
```

## cards

Column | Type | Meaning | Constraints and defaults | Source
---|---|---|---|---
card_id | integer | Canonical 8-digit passcode = YGOPRODeck "id". Natural key, used in .ydk files. | PRIMARY KEY | Card catalogue / load_cards
konami_id | integer | Konami database id (misc_info.konami_id). | UNIQUE | Card catalogue / load_cards
name | text | English card name. | NOT NULL UNIQUE | Card catalogue / load_cards
kind | card_kind | monster / spell / trap / skill / token. | NOT NULL CHECK (kind = 'monster' OR (attribute IS NULL AND level IS NULL AND atk IS NULL AND def IS NULL AND link_rating IS NULL)) | Card catalogue / load_cards
frame_type | frame_type | API frameType: normal, effect, fusion, synchro, xyz, link, *_pendulum, spell, trap ... | NOT NULL CHECK (link_rating IS NULL OR frame_type = 'link') | Card catalogue / load_cards
type_line | text | API "type" text, e.g. "Union Effect Monster", "Spell Card". | NOT NULL | Card catalogue / load_cards
race | text | Monster type (Fiend, Machine ...) or Spell/Trap subtype (Continuous, Quick-Play, Field ...). | nullable | Card catalogue / load_cards
attribute | monster_attribute | Monsters only: DARK, LIGHT, EARTH, WATER, FIRE, WIND, DIVINE. | CHECK (kind = 'monster' OR (attribute IS NULL AND level IS NULL AND atk IS NULL AND def IS NULL AND link_rating IS NULL)) | Card catalogue / load_cards
level | smallint | Level or Rank (0-13); NULL for Link monsters and non-monsters. | CHECK (level BETWEEN 0 AND 13) CHECK (kind = 'monster' OR (attribute IS NULL AND level IS NULL AND atk IS NULL AND def IS NULL AND link_rating IS NULL)) | Card catalogue / load_cards
link_rating | smallint | Link rating (API linkval); Link monsters only. | CHECK (link_rating BETWEEN 1 AND 8) CHECK (kind = 'monster' OR (attribute IS NULL AND level IS NULL AND atk IS NULL AND def IS NULL AND link_rating IS NULL)) CHECK (link_rating IS NULL OR frame_type = 'link') | Card catalogue / load_cards
link_markers | text[] | Arrow directions, e.g. {Top,Bottom-Left}; Link monsters only. | nullable | Card catalogue / load_cards
atk | smallint | ATK; NULL when printed as "?" or not a monster. | CHECK (atk >= 0) CHECK (kind = 'monster' OR (attribute IS NULL AND level IS NULL AND atk IS NULL AND def IS NULL AND link_rating IS NULL)) | Card catalogue / load_cards
def | smallint | DEF; NULL for Link monsters, "?" or non-monsters. | CHECK (def >= 0) CHECK (kind = 'monster' OR (attribute IS NULL AND level IS NULL AND atk IS NULL AND def IS NULL AND link_rating IS NULL)) | Card catalogue / load_cards
pendulum_scale | smallint | Pendulum scale (API scale). | CHECK (pendulum_scale BETWEEN 0 AND 13) | Card catalogue / load_cards
archetype_id | integer | FK → archetypes; NULL if the card belongs to none. | REFERENCES archetypes(archetype_id) | Card catalogue / load_cards
description | text | Full effect / flavour text. Input to text embeddings. | NOT NULL | Card catalogue / load_cards
is_extra_deck | boolean | Generated: true for Fusion/Synchro/Xyz/Link frames. Used by the legality check. | GENERATED ALWAYS AS (frame_type IN ('fusion','synchro','xyz','link', 'fusion_pendulum','synchro_pendulum','xyz_pendulum')) STORED | PostgreSQL · generated
is_placeholder | boolean | True for the source's "???" placeholder used in unrevealed tournament lists; excluded from training. | NOT NULL DEFAULT false | Card catalogue / load_cards
tcg_release_date | date | First TCG release (misc_info.tcg_date). Needed for time-correct training data. | nullable | Card catalogue / load_cards
ocg_release_date | date | First OCG release (misc_info.ocg_date). | nullable | Card catalogue / load_cards
search_tsv | tsvector | Generated full-text vector over name + description for card search. | GENERATED ALWAYS AS (to_tsvector('english', name \|\| ' ' \|\| description)) STORED | PostgreSQL · generated
last_ingestion_run_id | bigint | FK → ingestion_runs: last sync that touched this row (lineage). | REFERENCES ingestion_runs(ingestion_run_id) | Card catalogue / load_cards
created_at | timestamptz | Row creation time. | NOT NULL DEFAULT now() | PostgreSQL · generated
updated_at | timestamptz | Last change (errata, new archetype tag ...). | NOT NULL DEFAULT now() | PostgreSQL · generated

## deck_cards

Column | Type | Meaning | Constraints and defaults | Source
---|---|---|---|---
deck_id | bigint | FK → decks. | NOT NULL REFERENCES decks(deck_id) ON DELETE CASCADE PRIMARY KEY (deck_id, card_id, section) | Deck CSV or YDK / load_decks
card_id | integer | FK → cards (canonical id; alt-art ids resolved on import). | NOT NULL REFERENCES cards(card_id) PRIMARY KEY (deck_id, card_id, section) | Deck CSV or YDK / load_decks
section | deck_section | main, extra or side. | NOT NULL PRIMARY KEY (deck_id, card_id, section) | Deck CSV or YDK / load_decks
quantity | smallint | Copies in this section (1-3). Cross-section totals checked by v_deck_legality. | NOT NULL CHECK (quantity BETWEEN 1 AND 3) | Deck CSV or YDK / load_decks
is_locked | boolean | User decks: the player wants to keep this card; never proposed for a swap. | NOT NULL DEFAULT false | User action or DB default

## decks

Column | Type | Meaning | Constraints and defaults | Source
---|---|---|---|---
deck_id | bigint | Surrogate key. | GENERATED ALWAYS AS IDENTITY PRIMARY KEY | PostgreSQL · generated
origin | deck_origin | tournament, community, user, generated. | NOT NULL CHECK (origin <> 'user' OR owner_user_id IS NOT NULL) CHECK (origin NOT IN ('tournament','community') OR source_id IS NOT NULL) CHECK (NOT results_verified OR origin = 'tournament') | Deck header / load_decks
owner_user_id | uuid | FK → users; required when origin = user. | REFERENCES users(user_id) ON DELETE CASCADE CHECK (origin <> 'user' OR owner_user_id IS NOT NULL) | User action or DB default
source_id | smallint | FK → data_sources; required for imported decks. | REFERENCES data_sources(source_id) UNIQUE (source_id, external_id) CHECK (origin NOT IN ('tournament','community') OR source_id IS NOT NULL) | Deck header / load_decks
external_id | text | Deck id at the source. | UNIQUE (source_id, external_id) | Deck header / load_decks
tournament_id | bigint | FK → tournaments; NULL for user decks. | REFERENCES tournaments(tournament_id) | Deck header / load_decks
parent_deck_id | bigint | FK → decks (self): the deck this version was derived from (accepted recommendations). | REFERENCES decks(deck_id) ON DELETE SET NULL | User action or DB default
name | text | Deck title. | NOT NULL | Deck header / load_decks
source_archetype_label | text | Archetype as labelled by the source (noisy); compared with our clusters (ARI/NMI). | nullable | Deck header / load_decks
placement | text | Result text, e.g. "Top 8". | nullable | Deck header / load_decks
placement_rank | smallint | Numeric best rank (1, 2, 4, 8 ...) used as a sample weight. | CHECK (placement_rank >= 1) | Deck header / load_decks
format | game_format | Format the deck is built for. | NOT NULL DEFAULT 'tcg' | Deck header / load_decks
banlist_id | integer | FK → banlists: list the deck is checked against. | REFERENCES banlists(banlist_id) | Format + event date lookup
event_date | date | Date played; drives the time-based train/test split. | nullable | Deck header / load_decks
is_public | boolean | User decks: visible to others or private. | NOT NULL DEFAULT false | User action or DB default
results_verified | boolean | True only when the placement comes from an official or verified event result (e.g. Konami YCS coverage). Separates verified competitive decks from general community lists. | NOT NULL DEFAULT false CHECK (NOT results_verified OR origin = 'tournament') | Deck header / load_decks
content_hash | char(64) | SHA-256 of the sorted (section, card_id, qty) list; detects duplicate lists. | NOT NULL | Loader · normalized content
near_duplicate_group | bigint | Decks whose lists are near-identical share one group id (set by the ETL); the time-based train/test split keeps each group on one side. | nullable | Deduplication job (optional)
ingestion_run_id | bigint | FK → ingestion_runs (lineage); NULL for user decks. | REFERENCES ingestion_runs(ingestion_run_id) | Deck header / load_decks
created_at | timestamptz | Row creation time. | NOT NULL DEFAULT now() | PostgreSQL · generated
updated_at | timestamptz | Last edit. | NOT NULL DEFAULT now() | PostgreSQL · generated

## tournaments

Column | Type | Meaning | Constraints and defaults | Source
---|---|---|---|---
tournament_id | bigint | Surrogate key. | GENERATED ALWAYS AS IDENTITY PRIMARY KEY | PostgreSQL · generated
source_id | smallint | FK → data_sources. | NOT NULL REFERENCES data_sources(source_id) UNIQUE (source_id, external_id) | Event fields / load_decks
external_id | text | Event id at the source (unique per source). | NOT NULL UNIQUE (source_id, external_id) | Event fields / load_decks
name | text | Event name. | NOT NULL | Event fields / load_decks
tier | event_tier | world_championship, wcq_national, ycs, regional, locals, online ... Used to weight decks. | NOT NULL DEFAULT 'other' | Event fields / load_decks
format | game_format | Game format played. | NOT NULL DEFAULT 'tcg' | Event fields / load_decks
banlist_id | integer | FK → banlists: the list in force on start_date. | REFERENCES banlists(banlist_id) | Format + event date lookup
country_code | char(2) | ISO 3166-1 alpha-2 country. | nullable | Event fields / load_decks
start_date | date | First day of the event. | NOT NULL CHECK (end_date IS NULL OR end_date >= start_date) | Event fields / load_decks
end_date | date | Last day of the event. | CHECK (end_date IS NULL OR end_date >= start_date) | Event fields / load_decks
player_count | integer | Attendance, when published. | CHECK (player_count > 0) | Event fields / load_decks
url | text | Coverage page. | nullable | Event fields / load_decks
ingestion_run_id | bigint | FK → ingestion_runs (lineage). | REFERENCES ingestion_runs(ingestion_run_id) | Event fields / load_decks

## banlists

Column | Type | Meaning | Constraints and defaults | Source
---|---|---|---|---
banlist_id | integer | Surrogate key. | GENERATED ALWAYS AS IDENTITY PRIMARY KEY | PostgreSQL · generated
format | game_format | tcg, ocg, goat, master_duel ... | NOT NULL UNIQUE (format, effective_date) | TCG snapshot / load_banlists
effective_date | date | First day the list applies. | NOT NULL UNIQUE (format, effective_date) | TCG snapshot / load_banlists
source_url | text | Where the list was published. | nullable | TCG snapshot / load_banlists
notes | text | Free text. | nullable | TCG snapshot / load_banlists

## banlist_entries

Column | Type | Meaning | Constraints and defaults | Source
---|---|---|---|---
banlist_id | integer | FK → banlists. | NOT NULL REFERENCES banlists(banlist_id) ON DELETE CASCADE PRIMARY KEY (banlist_id, card_id) | Format + event date lookup
card_id | integer | FK → cards. | NOT NULL REFERENCES cards(card_id) PRIMARY KEY (banlist_id, card_id) | TCG snapshot / load_banlists
status | ban_status | forbidden / limited / semi_limited. | NOT NULL | TCG snapshot / load_banlists
max_copies | smallint | Generated: 0, 1 or 2. Read directly by the legality check. | GENERATED ALWAYS AS (CASE status WHEN 'forbidden' THEN 0 WHEN 'limited' THEN 1 ELSE 2 END) STORED | PostgreSQL · generated

## data_sources

Column | Type | Meaning | Constraints and defaults | Source
---|---|---|---|---
source_id | smallint | Surrogate key. | GENERATED ALWAYS AS IDENTITY PRIMARY KEY | PostgreSQL · generated
name | text | Human name, e.g. "YGOPRODeck API v7". | NOT NULL UNIQUE | Project source register
kind | source_kind | How we get data from it: api, scrape, file_import, manual. | NOT NULL | Project source register
base_url | text | Root URL of the source. | nullable | Project source register
provides | text[] | What the source supplies: {cards, decks, tournaments, banlists, rulings}. | NOT NULL DEFAULT '{}' | Project source register
terms_status | source_terms_status | Result of the terms-of-use review: pending_review, approved, restricted, rejected. Being visible on a site is not permission to bulk-collect, train on or republish. | NOT NULL DEFAULT 'pending_review' CHECK (NOT is_active OR terms_status = 'approved') | Team review
terms_reviewed_on | date | Date the team last checked the terms of use. | nullable | Team review
terms_notes | text | Rate limits and usage rules we must respect (e.g. 20 req/s, no image hotlinking), and what the review allowed. | nullable | Team review
is_active | boolean | True = polled by the scheduler. Allowed only once terms_status = approved (CHECK). | NOT NULL DEFAULT false CHECK (NOT is_active OR terms_status = 'approved') | Team review
created_at | timestamptz | Row creation time. | NOT NULL DEFAULT now() | PostgreSQL · generated
