# Battle Life log - 2026-12-23 21:32

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

Three code changes landed since the 21:05 log: a clearer message when the host crashes, a fix for the Battle for Life memory spikes, and code that prepares the game for the new soldier and assault rifle. The new models themselves are still being worked on and are not in the game.

## What changed since the previous log (2026-12-23 21:05)
- `6bb31e8` (21:11): when the host crashes, players see a plain lost-connection notice instead of an internal network message.
- `ad58408` (21:28): hit effects and HUD letters are now prepared when a match loads. The commit says building them mid-fight caused memory spikes of about 1.6 MB (first bullet hole) and 3.5 MB (first kill). This log did not measure the result.
- `0f40add` (21:35): support for a live ammo counter on guns that have a display, skin patterns that use the new models' second texture layout, and the new soldier's part names. Today's guns have no display, so the counter is not visible yet.
- Uncommitted work included in this log's commit: Blender scripts for the soldier and rifle remake (`tools/blender_scripts/remake/`). They reshape armour plates, cut clearance where plates collide in animations, and add a display to the rifle. This is work in progress; the draft model files have not been rebuilt from it.

## Tests
The latest EditMode run in the Editor log: 213 passed, 0 failed. It was run by the gp session after the last script compile, not by this log. The backend tests were not run.

## Unity
- Zombies mode ran in Play Mode for the capture. Nobody was playing: the character was killed on stage 1 with 0 kills, and the results screen appeared.
- **Rewards worked in this run:** the end of the clip shows the live server paying +$60 and +6 Fight Pass XP (total money $430). Preview mode never pays rewards, so this came from the real backend.
- No exceptions or 504 errors were logged during the Zombies run. One "Deleting invalid font reference" warning appeared, as in earlier logs.
- BattleForLife_Graybox was open with no unsaved changes before the run. It was reopened afterwards.

## Media
- Game: `game/zombies_1.jpg` to `zombies_3.jpg`, and `game/clip_213653.mp4` (10 seconds, with an audio track). `game/battle_for_life_1.jpg` and `_2.jpg` were taken while the gp session had Battle for Life running.
- UI: no separate screen captures. The HUD is visible in the game shots and the results screen in the clip.
- Blender: `blender/soldier_v2_draft.jpg` and `blender/assault_rifle_v2_draft.jpg`. These show the committed drafts from 11:44 today, not the newer script changes. They were rendered in a separate background Blender with simple lighting; the files were not changed.

Left out of this commit, still on the PC:
- `log/2026-12-16_2100/`: old screenshots over the 1 MB limit.
- `Assets/_Recovery/`: a Unity backup, ignored by git on this PC.

## Code stats (C# files / lines)
| Folder | Files | Lines |
|---|---|---|
| backend/ | 6 | 941 |
| Scripts/Audio | 6 | 817 |
| Scripts/Backend | 2 | 275 |
| Scripts/BattleRoyale | 5 | 801 |
| Scripts/Characters | 5 | 1,021 |
| Scripts/Core | 15 | 1,521 |
| Scripts/Debug | 4 | 1,157 |
| Scripts/Editor | 8 | 1,497 |
| Scripts/Fx | 13 | 2,499 |
| Scripts/Lobby | 2 | 768 |
| Scripts/Network | 9 | 872 |
| Scripts/Player | 6 | 594 |
| Scripts/UI | 16 | 3,543 |
| Scripts/Weapons | 8 | 1,231 |
| Scripts/Zombies | 2 | 482 |
| Tests | 21 | 2,546 |
| **Total** | **128** | **20,565** |

Up from 126 files and 20,088 lines.

## Milestones still open
- `lobby` (8): the disconnect message fix is now in the code. Play between two separate PCs is untested (carried over from earlier logs).
- `qa` (6): a fix for the Battle for Life memory spikes is committed, but this log has not confirmed it.
- `release` (2): no GitHub release yet (checked in this run).

## Waiting on the owner
- **Backend 504 error** (last seen at 20:02): it did not happen in this run, but the cause is still unknown. The Cloud Code logs for the `StartMatch` call around 19:02 and 20:02 may show it. `log/progress.json` still lists the backend setup steps as pending; the reward paid in this run suggests they are done.
- **Recovery backup:** decide whether to keep or delete `Assets/_Recovery/`.
- **New soldier and assault rifle:** drafts need approval before export into the game (carried over from the 14:01 log).
