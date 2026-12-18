# Katami: Steam store assets

Everything for the Katami Steam page. All images were captured in-engine (Unity URP) with no cursor or debug UI.
The game name and studio name are tentative: no banner or capsule has the name typed into it, only the logo image (`logos/katami.png` at the repo root). To rename, swap the logo and re-export the capsules.

## Where each file goes in Steamworks

Steamworks → your app → **Edit Store Page**.

### Graphical Assets tab → Store assets

On Steam now: only the page background below. The capsules and library art in this folder are proposals; the team's own capsules and library art are still live. `compare_current_vs_new.jpg` shows each slot side by side.

| File | Size | Steam slot |
|---|---|---|
| `capsules/katami_header_capsule_920x430.png` | 920×430 | Header Capsule |
| `capsules/katami_small_capsule_462x174.png` | 462×174 | Small Capsule |
| `capsules/katami_main_capsule_1232x706.png` | 1232×706 | Main Capsule |
| `capsules/katami_vertical_capsule_748x896.png` | 748×896 | Vertical Capsule |
| `background/katami_page_background_1438x810.png` | 1438×810 | Page Background (optional) |

### Graphical Assets tab → Screenshots

Upload all twelve from `screenshots/` (1920×1080, the game's normal camera, no zoom, captured 2026-12-18 from `main` after the 3D level map merged). The game's own cursor is left in where it shows what the player is doing.

1. `katami_01_rocket_fold.png`: Slash, a corner mid-fold
2. `katami_02_heart_cut_line.png`: Heart, lining up the cut through three folds
3. `katami_03_heart_solved.png`: Heart, the finished crayon drawing
4. `katami_04_level_map.png`: the level map, the first room with every level done
5. `katami_05_rocket_pieces.png`: Slash, carrying the cut piece to the sketch
6. `katami_06_crown_solved.png`: Crown, the finished drawing
7. `katami_07_tangram_boat.png`: tangram boat, the last cut piece going in
8. `katami_08_map_box_spin.png`: the map's box on the desk, turning to the next room
9. `katami_09_map_locked_room.png`: a locked room under its flower shadows
10. `katami_10_flower_menu.png`: the flower menu, opened mid-level
11. `katami_11_rocket_solved.png`: Slash, the finished rocket
12. `katami_12_map_two_folds.png`: the second room of the map, every level done

Mark each one "suitable for all ages", then click Save Changes.

`screenshots/source/` holds 4K masters (3840×2160) for the trailer, press kit and pitch deck. They don't go on Steam.

### Graphical Assets tab → Library assets

| File | Size | Steam slot |
|---|---|---|
| `library/katami_library_capsule_600x900.png` | 600×900 | Library Capsule |
| `library/katami_library_header_920x430.png` | 920×430 | Library Header |
| `library/katami_library_hero_3840x1240.png` | 3840×1240 | Library Hero (no text, by Steam's rules) |
| `library/katami_library_logo_1280x720.png` | 1280×720, transparent | Library Logo |

### Description tab

- `store_text/` holds the first drafts. The live About text on Steam was edited further (team intro and feature list kept, banners and MP4 loops added); copy the current text from Steamworks if you need it.
- **Short description:** paste `store_text/short_description.txt` (185 of 300 characters).
- **About this game:** paste `store_text/about_this_game.bbcode.txt`. First upload the four banners and three GIFs with the editor's image upload button. Steam gives each one a tag like `[img]{STEAM_APP_IMAGE}/extras/katami_banner_fold.png[/img]`: replace each `[img]BANNER: …[/img]` / `[img]GIF: …[/img]` placeholder with that tag. The screenshot placeholder can use the same upload.
- Fill in the team line at the end.

| File | Goes under |
|---|---|
| `banners/katami_banner_fold.png` + `video/katami_fold.mp4` | FOLD |
| `banners/katami_banner_cut.png` + `video/katami_cut.mp4` | CUT |
| `banners/katami_banner_solve.png` + `video/katami_solve.mp4` | SOLVE |
| `banners/katami_banner_collect.png` + `video/katami_collect.mp4` | COLLECT, followed by the team's feature list |

Banners are 1232×264 (2× a 616 px design); Steam shows them at its 780 px description width. Steam accepts MP4/WebM up to 12 s in the description, so the page uses the MP4 loops (1280×720, 30 fps, 9 to 12 s each). The GIFs are kept for places that only take GIFs. On Steam the loops are uploaded as `katami_fold_v3`, `katami_cut_v3`, `katami_solve_v3` and `katami_collect_v3` (2026-12-18, saved, not published). Encode loops as limited-range `yuv420p`: a first upload (`_v2`) built from JPEG frames came out full-range (`yuvj420p`) and Steam's converted copies would not play. The `_v2` assets and the older `katami_fold`, `katami_cut_loop`, `katami_tutorial_house` and `katami_collect_loop` are still in the store's asset list, unused.

- `katami_fold`: Heart, three folds in a row
- `katami_cut`: Crown, the cut, the unfold and the piece placed
- `katami_solve`: Slash, the piece placed and the rocket drawing itself
- `katami_collect`: the finished rocket goes up on the map wall and the next room opens (1.5× speed)
- `katami_map`: a tour of the map rooms, props reacting to clicks (1.5× speed). Spare, not on the page.

### Tags (suggested, most important first)

Puzzle, Cozy, Relaxing, Hand-drawn, Cute, Logic, Family Friendly, Singleplayer.

## Not on Steam

- `video/katami_gameplay_1080p.mp4`: 84 s of silent gameplay at 1080p60 (map, a level start to finish, the unlock, Heart, the tangram boat, the map tour). Raw material for the trailer edit, social posts and the press kit.
- `video/*.webm`: WebM copies of every loop.

## Palette and fonts

| Name | Hex | Use |
|---|---|---|
| Night Mat | `#16362B` | page ground |
| Deep Mat | `#1E4A3B` | panels |
| Cutting Mat | `#2E7D5B` | capsule ground |
| Desk Wood | `#5A3424` | frames, edges |
| Sketch Cream | `#F5E3B3` | paper, light text |
| Paper Orange | `#F2914A` | hero, FOLD |
| Mint | `#8EE3A8` | CUT |
| Sun Yellow | `#F8D86A` | SOLVE, notes |
| Scrap Pink | `#F3B8E6` | COLLECT |
| Lilac | `#B08BDA` | spare accent |
| Ribbon Red | `#D93B5C` | logo ribbon only |

Fonts (all free on Google Fonts): **Lilita One** for banner words, **Patrick Hand** for crayon-style notes, **Nunito** for the pitch deck and press kit.

## Still to make

- A trailer (Steam shows it before the screenshots).
- The capsules are built from screenshots and the logo. Proper key art would make them stronger.
