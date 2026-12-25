# New Year's Eve countdown

A burgundy and white party page for the TV: a live clock and countdown beside a shuffled carousel of framed photos. In the last 30 minutes the clock takes over the screen, counts 10 to 1, then throws confetti with a thank-you message.

## Run it

```
python3 -m http.server 8000
```

Open http://localhost:8000. There is nothing to build or install.

## Keys

| Key | What it does |
| --- | --- |
| F | Full screen |
| L | Preview the last 30 minutes |
| M | Preview midnight |
| Esc | Leave the preview |

## Change it

Everything is in `index.html`.

- **Photos:** put the file in `photos/` with a number as its name, then add a line to `PHOTOS`.
- **Photos kept apart:** edit the number groups in `TOGETHER`.
- **Countdown date:** change `MIDNIGHT`. It uses each viewer's own time zone.
- **A new frame shape:** `python3 tools/frame.py WIDTH HEIGHT frame-x.webp` (even numbers; needs `numpy` and `opencv-python-headless`), then set `frame` and `size` on the photo. The border is 230 px on each side.

## GitHub Pages

The site works as is from the `main` branch, root folder: **Settings > Pages > Deploy from a branch > main > / (root)**. Every path is relative, and `.nojekyll` makes GitHub serve the files unchanged.

## Privacy

The photos show family and friends, including children. While this repository is public or Pages is on, anyone can see and download them. The page asks search engines not to list it, but that does not make it private. After the party, consider making the repository private again and turning Pages off.
