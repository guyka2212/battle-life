-- Battle Life - Turso (libSQL) schema. Apply with: turso db shell battel-life < backend/turso/schema.sql
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS players (
  id              INTEGER PRIMARY KEY AUTOINCREMENT,
  unity_player_id TEXT NOT NULL UNIQUE,
  name            TEXT NOT NULL DEFAULT 'Player',
  money           INTEGER NOT NULL DEFAULT 0 CHECK (money >= 0),
  fightpass_xp    INTEGER NOT NULL DEFAULT 0 CHECK (fightpass_xp >= 0),
  equipped_skin   TEXT NOT NULL DEFAULT 'skin_char_recruit', -- character skin worn in matches
  created_at      TEXT NOT NULL DEFAULT (datetime('now'))
);

-- kind: character_skin | weapon_skin | weapon | emote | banner | teleport_effect
CREATE TABLE IF NOT EXISTS items (
  id        TEXT PRIMARY KEY,               -- e.g. 'wpn_ar_vanguard'
  kind      TEXT NOT NULL,
  name      TEXT NOT NULL,
  rarity    TEXT NOT NULL DEFAULT 'common', -- common|rare|epic|legendary|mythic
  price     INTEGER,                        -- NULL when not purchasable
  in_shop   INTEGER NOT NULL DEFAULT 1,     -- 0 for Fight Pass exclusives (never sold)
  weapon_id TEXT                            -- for weapon_skin: which weapon it fits
);

CREATE TABLE IF NOT EXISTS player_items (
  player_id   INTEGER NOT NULL REFERENCES players(id) ON DELETE CASCADE,
  item_id     TEXT NOT NULL REFERENCES items(id),
  source      TEXT NOT NULL,                -- shop | fightpass | default
  acquired_at TEXT NOT NULL DEFAULT (datetime('now')),
  PRIMARY KEY (player_id, item_id)
);

CREATE TABLE IF NOT EXISTS fightpass_seasons (
  id      INTEGER PRIMARY KEY,
  name    TEXT NOT NULL,
  starts  TEXT NOT NULL,
  ends    TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS fightpass_tiers (
  season_id   INTEGER NOT NULL REFERENCES fightpass_seasons(id),
  tier        INTEGER NOT NULL,
  xp_required INTEGER NOT NULL,
  item_id     TEXT NOT NULL REFERENCES items(id),
  PRIMARY KEY (season_id, tier)
);

CREATE TABLE IF NOT EXISTS fightpass_claims (
  player_id  INTEGER NOT NULL REFERENCES players(id) ON DELETE CASCADE,
  season_id  INTEGER NOT NULL,
  tier       INTEGER NOT NULL,
  claimed_at TEXT NOT NULL DEFAULT (datetime('now')),
  PRIMARY KEY (player_id, season_id, tier)
);

-- mode: zombies | battle_for_life
CREATE TABLE IF NOT EXISTS match_results (
  id             INTEGER PRIMARY KEY AUTOINCREMENT,
  player_id      INTEGER NOT NULL REFERENCES players(id) ON DELETE CASCADE,
  mode           TEXT NOT NULL,
  stage_reached  INTEGER,          -- zombies
  placement      INTEGER,          -- battle for life (1 = winner)
  players_left   INTEGER,          -- players still alive when this player died/left
  total_players  INTEGER,
  kills          INTEGER NOT NULL DEFAULT 0,
  xp_awarded     INTEGER NOT NULL DEFAULT 0,
  money_awarded  INTEGER NOT NULL DEFAULT 0,
  played_at      TEXT NOT NULL DEFAULT (datetime('now'))
);

-- One row per match the server handed out. Rewards are only paid against an open run,
-- once, and are capped by how long the run actually lasted (anti-farming).
-- Starting a new run closes any run the player left open, so only one can be live at a time.
CREATE TABLE IF NOT EXISTS match_runs (
  id         TEXT PRIMARY KEY,                 -- random token returned to the client
  player_id  INTEGER NOT NULL REFERENCES players(id) ON DELETE CASCADE,
  mode       TEXT NOT NULL,                    -- zombies | battle_for_life
  started_at INTEGER NOT NULL,                 -- unix seconds (server clock)
  ended_at   INTEGER,                          -- NULL while open
  voided     INTEGER NOT NULL DEFAULT 0        -- 1 = closed without reward
);

CREATE INDEX IF NOT EXISTS idx_match_results_player ON match_results(player_id, played_at);
CREATE INDEX IF NOT EXISTS idx_match_runs_open ON match_runs(player_id, ended_at);
CREATE INDEX IF NOT EXISTS idx_items_shop ON items(in_shop, kind);
