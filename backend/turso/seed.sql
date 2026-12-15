-- Battle Life starter content. Apply after schema.sql.
INSERT OR IGNORE INTO items (id, kind, name, rarity, price, in_shop, weapon_id) VALUES
 ('wpn_pistol_m9',      'weapon', 'M9 Sidearm',        'common',    0,    0, NULL),
 ('wpn_smg_wasp',       'weapon', 'Wasp SMG',          'common',    1200, 1, NULL),
 ('wpn_ar_vanguard',    'weapon', 'Vanguard AR',       'rare',      2500, 1, NULL),
 ('wpn_shotgun_breach', 'weapon', 'Breach Shotgun',    'rare',      2200, 1, NULL),
 ('wpn_sniper_longbow', 'weapon', 'Longbow Sniper',    'epic',      4000, 1, NULL),
 ('wpn_lmg_bulwark',    'weapon', 'Bulwark LMG',       'epic',      4500, 1, NULL),
 ('wpn_energy_arc',     'weapon', 'Arc Energy Rifle',  'legendary', 7000, 1, NULL),
 ('skin_char_spartan_blue', 'character_skin', 'Cobalt Vanguard',  'rare',      1500, 1, NULL),
 ('skin_char_scavenger',    'character_skin', 'Wasteland Scav',   'common',    800,  1, NULL),
 ('skin_char_nightfall',    'character_skin', 'Nightfall',        'epic',      3000, 1, NULL),
 ('wskin_ar_carbon',     'weapon_skin', 'Carbon Weave',  'rare', 900,  1, 'wpn_ar_vanguard'),
 ('wskin_ar_tiger',      'weapon_skin', 'Tiger Stripe',  'epic', 1600, 1, 'wpn_ar_vanguard'),
 ('wskin_smg_neon',      'weapon_skin', 'Neon Pulse',    'rare', 900,  1, 'wpn_smg_wasp'),
 ('wskin_sniper_arctic', 'weapon_skin', 'Arctic Camo',   'rare', 900,  1, 'wpn_sniper_longbow'),
 -- Fight Pass exclusives (in_shop = 0, price NULL: never sold)
 ('fp_s1_char_bluephase',  'character_skin',  'Bluephase Operative', 'legendary', NULL, 0, NULL),
 ('fp_s1_ar_riftline',     'weapon_skin',     'Riftline',            'epic',      NULL, 0, 'wpn_ar_vanguard'),
 ('fp_s1_tp_azure',        'teleport_effect', 'Azure Ripple',        'rare',      NULL, 0, NULL),
 ('fp_s1_banner_survivor', 'banner',          'Survivor Banner',     'common',    NULL, 0, NULL),
 ('fp_s1_smg_ember',       'weapon_skin',     'Ember Wasp',          'epic',      NULL, 0, 'wpn_smg_wasp'),
 ('fp_s1_char_revenant',   'character_skin',  'Revenant',            'mythic',    NULL, 0, NULL);

INSERT OR IGNORE INTO fightpass_seasons (id, name, starts, ends) VALUES
 (1, 'Season 1: Blue Shift', '2026-12-15', '2027-03-15');

INSERT OR IGNORE INTO fightpass_tiers (season_id, tier, xp_required, item_id) VALUES
 (1, 1,   500, 'fp_s1_banner_survivor'),
 (1, 2,  1500, 'fp_s1_tp_azure'),
 (1, 3,  3500, 'fp_s1_smg_ember'),
 (1, 4,  6500, 'fp_s1_ar_riftline'),
 (1, 5, 10500, 'fp_s1_char_bluephase'),
 (1, 6, 16000, 'fp_s1_char_revenant');
