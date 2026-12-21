# Battle Life log - 2026-12-21 23:00

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`; `audio_vfx` flipped to done this run, was 81.5%)

**Last 25 minutes: no new work found.** The newest source changes are from 2026-12-16 (about 20:36-21:00). They were never committed and are committed with this log.

## What changed since the previous log (2026-12-16 20:31)
Commits:
- `16fb1ec` md: VFX art final pass - muzzle flashes, 8x8 flipbooks, HDRP decals, casings, teleport ring v2, loot beam
- `19cd1ea` backend: Cloud Code module reference for the editor Deployment window
- `f74305e` backend: publish profile for the Cloud Code module

Uncommitted work included here (15 tracked files under Assets, +353 / -34 lines, plus new files):
- md's VFX art is wired into the game through a new builder (`FxArtBuilder.cs`) and `Resources/Fx/FxArt`: muzzle flash cards (`MuzzleCards.cs`), spark/dust/blood flipbooks, decal variations, real casing meshes, loot beam, teleport ring.
- Audio: mixer and sound bank assets, volume set again after start-up, fixed trim on the SFX and UI buses.
- `AudioVfxShowcase.cs` (scripted demo), better clip recording, new `AudioVfxTests.cs` (17 tests).
- XR settings asset gained a Standalone entry with no XR loaders.

In plain words: guns, hits, crates and teleports now use the finished effect art instead of placeholders, and the sound mix is set up.

## Why `audio_vfx` is now done
- The last EditMode run on disk (2026-12-16 21:01, after the last code change) shows 122 passed, 0 failed, including the 17 audio/VFX tests. Tests were not re-run today.
- The Play Mode showcase from 2026-12-16 shows muzzle flash, blood, reload and combat, and has a non-silent sound track.

For QA: in one showcase frame a yellow flash nearly fills the screen at close range, and the health number overlaps its maximum at the showcase's 100,000 health.

## Media
- Game: **no new captures** - the Unity Editor was not running. `game/*_dec16.*` are compressed copies of captures made on 2026-12-16, 20:57-21:01 (the 21:00 log run stopped before writing a summary).
- UI: **not captured** (Editor closed). The HUD is visible in the Dec 16 shots.
- Blender: **no renders** - Blender was not reachable (localhost:9876) and its MCP add-on is reported outdated.
- Left out of git for size, still on the PC: the original 35 MB showcase video, its 3 MB tile sheet, and the three 21:00 PNGs. Compressed copies are in `game/`.

## Code stats (C# files / lines)
| Folder | Files | Lines |
|---|---|---|
| Scripts/Audio | 6 | 781 |
| Scripts/Backend | 2 | 239 |
| Scripts/BattleRoyale | 5 | 796 |
| Scripts/Characters | 5 | 1,003 |
| Scripts/Core | 15 | 1,466 |
| Scripts/Debug | 3 | 971 |
| Scripts/Editor | 8 | 1,497 |
| Scripts/Fx | 11 | 2,115 |
| Scripts/Lobby | 2 | 755 |
| Scripts/Network | 8 | 664 |
| Scripts/Player | 6 | 567 |
| Scripts/UI | 12 | 2,328 |
| Scripts/Weapons | 6 | 905 |
| Scripts/Zombies | 2 | 352 |
| Tests (EditMode) | 11 | 1,527 |
| backend/ | 6 | 941 |
| **Total** | **108** | **16,907** |

Not directly comparable with the previous log: tests are now counted, and generated `obj/` files in backend/ no longer are.

## Milestones still open
- `lobby` (8), `qa` (6), `release` (2).

## Blocked / waiting
- Lobby: online play over Relay is unproven. The Dec 16 F3 overlay shows `BACKEND online`, meaning Unity Services sign-in worked, so the Unity Cloud link may now be in place. Relay still needs a test.
- Backend live use: no evidence yet that the owner steps are done (schema.sql and seed.sql in Turso, Cloud Code secrets, module deployed).
- Blender MCP add-on needs updating (`uvx mcp-for-blender install-addon`, then re-enable it in Blender).
