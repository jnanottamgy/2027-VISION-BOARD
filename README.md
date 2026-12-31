# Jnanottam's 2027

A vision board laid out like race-day kit on a running track. Every object is a goal.

Open `index.html` in a browser. There is no build step, and it works offline.

- **Very disciplined**: everything sits exactly on its mark.
- **Very, very crazy**: everything jumps to the beat. The music is made live in `music.js`.
- Tap any object and it plays a sound. The 12 trip tickets are a scale, January low to December high.
- The race clock counts up from midnight on 1 January 2027, in your own time zone.

`wallpaper/` has the whole board in one frame, for your phone and your laptop.

`iphone-widget/` is the code of the 2027 Race Clock widget, which runs in the Claude app on iPhone.

## Changing it

| To change | Edit |
|---|---|
| The words | `index.html` |
| Sizes, spacing, colours | `style.css` (`--track` is the ground colour) |
| How things move | `board.js` |
| The track and the tap sounds | `music.js` |
| An object itself | `studio/models/`, and its printed artwork in `studio/tex/` |

## Re-rendering an object

The objects are modelled in Python and rendered with Blender's Cycles. You need Python 3.11 and Node with Playwright.

```bash
cd studio
pip install "bpy==4.5.*" numpy scipy pillow
```

```bash
./artwork.sh
```

```bash
echo "laptop 27 48" > my-queue.txt && python batch.py my-queue.txt && python post.py .. out
```

Each queue line is the object, pixels per centimetre, then samples. `queue.txt` lists all of them.
To re-export the wallpapers, serve the repo folder and screenshot `studio/wallpaper.html#phone` at 430×932 (3x) and `#desktop` at 1440×900 (2x).

Fonts are Special Gothic and JetBrains Mono, under the SIL Open Font License.
