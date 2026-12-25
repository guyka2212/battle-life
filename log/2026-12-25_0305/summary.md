# Battle Life log - 2026-12-25 03:05

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

This run started about 4 minutes after the previous log, so little is new.

## What changed since the previous log (2026-12-25 03:01)
No new commits and no code or asset changes. New, committed by this log:
- **Ten in-game screenshots of the new shotgun work** in `log/dual_pistol_ingame/shotgun_check/` (03:04). The new shotgun now shows in first person in the Zombies scene: draw, idle, walk, fire, aim and reload. The ammo counter drops from 6 to 5 to 4 as it fires.

**Still to check on the shotgun:**
- The three skin shots (`fp_8_NeonPulse`, `fp_9_TigerStripe`, `fp_10_ArcticCamo`) show the Vanguard AR rifle, taken after the weapon switch. The shotgun's own skins have not been seen in the game yet.
- The pump moving is not confirmed. The check's own line in the Editor log recorded 0 shots and 0.0 mm of pump movement, although the screenshots show shots being fired, so that measurement does not settle it.

- **Third-person check in progress:** new shots were being saved at 03:06, while this log ran. In most of the seven looked at, a wall blocks the view or hides the gun, so they show little of the shotgun. They will probably need retaking in the open.

## Tests
**Not run on the new shotgun work.** The last EditMode result is still from 02:23 (288 passed), before the shotgun went in.

## Media
- Game: `game/live_1.jpg` and `game/live_2.jpg`, Zombies stage 2 with the rifle, taken from a Play Mode session that was already running. `live_1.jpg` is blurred by movement.
- `game/shotgun_2_idle.jpg`, `shotgun_4_fire.jpg` and `shotgun_5_ads.jpg` are copies of the 03:04 check above, not new captures.
- Clip: none. Play Mode was already in use, so this log only took screenshots and left it running.
- UI: the HUD is visible in the game shots. Other screens were not captured.
- Blender: connected, but the open view is empty, so there is no render.

Left out of this commit, still on the PC (the last two same as before):
- `log/dual_pistol_ingame/shotgun_check/tp_*.png` (the unfinished third-person check above)
- `log/2026-12-16_2100/` (old screenshots, over the 1 MB limit)
- `ProjectSettings/EditorSettings.asset` (async shader compilation turned off, may be a temporary setting)

## Code stats (C# files / lines)
| Folder | Files | Lines |
|---|---|---|
| backend/ | 6 | 941 |
| Scripts/Audio | 6 | 817 |
| Scripts/Backend | 2 | 275 |
| Scripts/BattleRoyale | 5 | 801 |
| Scripts/Characters | 5 | 1,470 |
| Scripts/Core | 15 | 1,522 |
| Scripts/Debug | 4 | 1,157 |
| Scripts/Editor | 8 | 1,604 |
| Scripts/Fx | 13 | 2,562 |
| Scripts/Lobby | 2 | 789 |
| Scripts/Network | 9 | 878 |
| Scripts/Player | 6 | 609 |
| Scripts/UI | 16 | 3,551 |
| Scripts/Weapons | 9 | 1,671 |
| Scripts/Zombies | 2 | 482 |
| Tests | 31 | 3,764 |
| **Total** | **139** | **22,893** |

Same as the previous log.

## Milestones still open
- `lobby` (8): play between two separate PCs is untested (carried over from earlier logs).
- `qa` (6): results of the Battle for Life memory spike comparison are pending (carried over).
- `release` (2): no GitHub release yet (checked in this run).

## Waiting on the owner (carried over, not rechecked unless noted)
- **Backend 504 error** (last seen 2026-12-24 at 12:02): the cause is not known. If it returns, please check the Cloud Code logs for the `StartMatch` call.
- **New soldier:** the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Recovery backup:** decide whether to keep or delete `Assets/_Recovery/`. It is still there (checked in this run).
