# Battle Life log - 2026-12-24 13:04

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

This log ran about 3 minutes after the previous one, so there is little new. Work on the Zombie Walker model continued. Another session was still working during this log, so this commit contains unfinished work.

## What changed since the previous log (2026-12-24 13:01)
No new commits. Uncommitted work in progress, included in this log's commit (described from the code changes, not checked in Blender):
- **Zombie Walker scripts:**
  - The low-detail models now retry until they fit their triangle budget.
  - Arm and hand skinning takes the legs into account.
  - The moss patches have smoother edges, and the fine weave on the shirt, tee and trousers is weaker.
  - The slime on the acid variant is less bright and more streaky.
- **Soldier rifle animations:** the clips file was exported again at 13:04. It is still only in the Blender scripts folder, not in the Unity assets.
- **Project settings:** the preloaded input asset entry is gone again. The previous log had committed it by accident; it appears to be a temporary entry from the player build that was running then.

## Tests
Not run by this log. The latest saved result, from 2026-12-24 at 12:29, is 225 of 225 passed.

## Unity
- The Editor was idle with nothing unsaved, so this log opened Zombies mode, played it, stopped, and reopened the Battle for Life scene that was open before.
- Zombies mode started normally: stage 1, 9 hostiles, health 100, M9 pistol. Nobody was controlling the player.
- **Very slow during this capture:** 157 frames in about a minute, roughly 2 to 3 per second. The other session's QA build was running on the same PC and the clip was being recorded, so this is not a fair performance measurement. The clip plays at normal speed and hides the slowness.
- **For the other session:** any QA build measurements taken between 13:05 and 13:07 may have been slowed by this log.
- One console error: a network port was already in use when Play Mode started, probably because the QA build was running. It comes from the Unity Pipeline tool, not the game code.

## Media
- Game: `game/shot_1.jpg`, `game/shot_2.jpg`, `game/shot_3.jpg`, `game/clip_130529.mp4` (10 s).
- UI: the HUD is visible in the game shots. No other screens were opened.
- Blender: connected, but the viewport was empty and there is no active camera. No render was saved.

Left out of this commit, still on the PC:
- `log/rifle_ingame/`: about 75 MB of rifle and skin shots plus a video. Most images are over the 1 MB limit.
- `log/2026-12-16_2100/`: old screenshots over the 1 MB limit.
- `Assets/_Recovery/`: a Unity backup, ignored by git on this PC.

## Code stats (C# files / lines)
| Folder | Files | Lines |
|---|---|---|
| backend/ | 6 | 941 |
| Scripts/Audio | 6 | 817 |
| Scripts/Backend | 2 | 275 |
| Scripts/BattleRoyale | 5 | 801 |
| Scripts/Characters | 5 | 1,081 |
| Scripts/Core | 15 | 1,522 |
| Scripts/Debug | 4 | 1,157 |
| Scripts/Editor | 8 | 1,541 |
| Scripts/Fx | 13 | 2,511 |
| Scripts/Lobby | 2 | 780 |
| Scripts/Network | 9 | 872 |
| Scripts/Player | 6 | 598 |
| Scripts/UI | 16 | 3,543 |
| Scripts/Weapons | 8 | 1,352 |
| Scripts/Zombies | 2 | 482 |
| Tests | 22 | 2,758 |
| **Total** | **129** | **21,031** |

No C# changes since the previous log.

## Milestones still open
- `lobby` (8): play between two separate PCs is untested (carried over from earlier logs).
- `qa` (6): results of the Battle for Life memory spike comparison are pending (carried over).
- `release` (2): no GitHub release yet (checked in this run).

## Waiting on the owner (carried over, not rechecked)
- **Backend 504 error** (last seen 2026-12-24 at 12:02): please check the Cloud Code logs for the `StartMatch` call. Match rewards are not saved when it happens.
- **New soldier:** the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Recovery backup:** decide whether to keep or delete `Assets/_Recovery/`. It is still there.
