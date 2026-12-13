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

Upload all seven from `screenshots/` (1920×1080, the game's normal camera, no zoom, no cursor). Each one is a different puzzle:

1. `katami_01_butterfly_fold.png`: Butterfly, a corner mid-fold
2. `katami_02_rocket_cut_line.png`: Slash, lining up the cut through the folded paper
3. `katami_03_house_solved.png`: Tutorial, the finished crayon house
4. `katami_04_tangram_boat.png`: tangram boat, two of three cut pieces placed
5. `katami_05_negative_window.png`: negative puzzle Window, the hole-maker piece over the paper
6. `katami_06_crown_fold.png`: Crown, a fold in progress
7. `katami_07_petal_menu.png`: the flower menu, opened over Heart

Mark each one "suitable for all ages" and set its category to Gameplay, then click Save Changes.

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
| `banners/katami_banner_cut.png` + `video/katami_fold_cut.mp4` (uploaded as `katami_cut_loop`) | CUT |
| `banners/katami_banner_solve.png` + `video/katami_tutorial_house.mp4` | SOLVE |
| `banners/katami_banner_collect.png` (uploaded as `katami_title_collect`) + `video/katami_collect.mp4` (uploaded as `katami_collect_loop`) | COLLECT, followed by the team's feature list |

Banners are 1232×264 (2× a 616 px design); Steam shows them at its 780 px description width. Steam accepts MP4/WebM up to 12 s in the description, so the live page uses the MP4 loops, which are sharper and smaller than the GIFs. The GIFs are kept for places that only take GIFs. `katami_collect` (10 s) shows the cut piece laid on the sketch and the rocket drawing itself.

What is set up in Steamworks (saved but not published, 2026-12-13): the 7 screenshots above (the team's older ones were removed), these banners and loops woven into the team's existing About text, and the page background. The team's capsules, short description and library art were kept.

### Tags (suggested, most important first)

Puzzle, Cozy, Relaxing, Hand-drawn, Cute, Logic, Family Friendly, Singleplayer.

## Not on Steam

- `video/`: MP4 and WebM versions of every GIF loop, plus `katami_tutorial_full_1080p.mp4` (the whole tutorial, 23 s). Use them for the trailer edit, social posts and the press kit.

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

- A rocket-solve GIF.
- Map screenshots and a map GIF once the 3D level map is merged.
- A trailer (Steam shows it before the screenshots).
- The capsules are built from screenshots and the logo. Proper key art would make them stronger.
