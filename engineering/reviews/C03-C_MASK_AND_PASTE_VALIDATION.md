# C03-C · Native layer evidence

Under KiCad 10.0.9, export three separate private inspection layers from
the saved board with absolute 4.6 metric X2 coordinates. Decode D-code
selection, the circle definitions and each D03 event. Reverse Gerber Y
and subtract the fixture offset in integer nm. Require unique coordinates,
exact diameter by site, original origin, dark drawing polarity and the
expected file function and file polarity. Check copper pin attributes.
Reject extra primitives or missing positions in the reference run.

| Layer | Definitions | Physical flashes | Diameter in mm | File polarity |
| --- | ---: | ---: | --- | --- |
| F.Cu | 1 | 699 | 0.500 | Positive |
| F.Mask | 2 | 699 | 456 × 0.600 and 243 × 0.550 | Negative |
| F.Paste | 1 | 699 | 0.500 | Positive |

Both builds agree exactly in all 2,097 plotted positions. Maximum and
RMS error are zero at 1 nm export resolution. F.Mask flashes describe
openings. No merging or compensation detected in the reference setup.
The two mask groups use 50 and 25 µm radial expansion. The latter is at
the lower Molex A7 drawing limit. No routing or surrounding copper is
copied. The 235 fully copper-covered edges on P3737 remain a separate
process concern. [C03-B analysis](C03-B_MASK_AND_COPPER_ANALYSIS.md).

Paste is verified against C03-B's Allegro and ODB++ data.
GERBER_PASTE_ARTWORK_UNAVAILABLE applies to NVIDIA's supplied archive.
Private KiCad plots are fresh tests. Retain hashes and the derived flash
ledger in the inspection package. Raw Gerbers and job files stay outside it.
