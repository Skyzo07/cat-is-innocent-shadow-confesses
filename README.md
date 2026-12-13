# The Shadow Confesses

![Python](https://img.shields.io/badge/python-3-stdlib-blue)
![Output](https://img.shields.io/badge/output-1024x1024_PNG-orange)
![License](https://img.shields.io/badge/license-MIT-green)

One image for the make.fun bounty **One Image: The Cat Is Innocent**.

A front-facing orange cat sits primly on a rug: halo floating a little too
perfectly, eyes closed in saintly calm, front paws folded together, tiny
blameless smile. On the wall behind it, its enormous shadow tells the
truth — mid-pounce, one guilty eye glancing sideways, a whole fish clamped
crosswise in its jaws.

The gag is a single visual clue (the shadow) set against a perfect alibi
(the pose), readable at thumbnail size with no caption: big flat shapes,
one light cat against one dark silhouette, and the fish as the only
incriminating object.

## Run

```sh
python3 -P -s main.py   # writes /output/entry.png (1024x1024, < 1 MiB)
```

Pure Python standard library: a small supersampled rasterizer (ellipses,
polygons, thick lines, arcs) downscaled for anti-aliasing, with a
hand-rolled PNG encoder (`zlib` + `struct`). Deterministic, no
dependencies, no network, no assets.
