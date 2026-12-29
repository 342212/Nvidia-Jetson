# C03-B · Private reference geometry interface

Only this contract and schemas belong in Git. The populated directory of
the same name is created under the private output root. Use the original
C03-A2 alias tree, the two frozen private ZIPs and DG v1.81. See
[recovery](../../../project-management/C03B_RECOVERY.md) for paths.
A mathematically valid record conveys no electrical or manufacturing permissions.

- The single source of pad identity is the NVIDIA position. Row order
  is A–H, J, K, L, then numeric column within a row. One record per
  occupied position, including all commercial reserved positions.
- Store integer nm, derive six-decimal mm text, never convert through
  floats. Positions in the proposed H frame increase right and down.
  Rotation zero is a convention for circles. A radial margin is half the
  diameter change. Mask and paste are positive aperture geometries.
- A/B are discrete indices. Lookup by identity bridges to physical
  coordinates. C is a part-drawing view registered by its A3 center.
  D/E, F local/board, G and H are physical. U denotes the array bounding
  center. Every physical frame pair has an exact inverse. The pair key
  gives the forward direction. Multiplication uses column vectors.
- Keep board artwork separate from pad_geometry.csv and pad_layers.csv.
  Reference regions, traces, net names, drills and copied CAD objects
  cannot be part of the isolated mathematical lands.
