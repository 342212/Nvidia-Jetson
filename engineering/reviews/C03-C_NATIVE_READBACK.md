# C03-C · J3 native readback

Private C8 geometry only. Read the two files independently with the repository
S-expression reader, then reopen the library and board through pcbnew 10.0.9.
Use local positions in the files. For the placed API object subtract the
known (100, 75) mm inspection translation. Every pad is front SMD, angle
zero, unmirrored, has three layers and no drill or connected net. No
recentring of the C03-B H frame. The bounding center is (0, +0.200) mm.

The four reads and the second clean instance agree for 699 IDs. Maximum
absolute X and Y, maximum radial and RMS errors are all 0 nm. Both files
store explicit mask margins and zeros for both paste overrides. The native
and raw readers check the effective openings by ID. The private readback
CSV records all differences. Parsed footprint properties, geometry and
graphics are identical across generations after excluding native UUIDs.

The archive-verified C02-C.1 symbol has 699 unique pin numbers, no missing
or additional IDs. The read-only set comparison conveys no wiring permission.
All 38 restricted commercial sites remain separate. The 16 empty slots have
no pads. Twelve independently registered landmarks, including both ends of
A, C, J and L, agree. The seven other quarter-turn/reflection cases match
zero landmarks. The isolated all-pairs check on native reload tested
243,951 pairs. Minima in mm are center 0.900, copper 0.400, mask 0.300
and paste 0.400. These are nominal gaps only.
