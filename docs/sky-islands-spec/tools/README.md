# Tools that produced this spec

These are the scripts that read the v4 world and wrote SPEC.md, spec.json and data/. They are kept as a record of exactly how each number was made. They expect the generator workspace (/tmp/sky, /tmp/wb, the unpacked world db), so they won't run on their own.

Order: scan.py (2 m world scan) → lands2.py (land labels) → rasters.py (maps) → mkreg.py + vox.py (voxel boxes) → actors.py (entities) → plan.py, overview.py (images) → assets.py (material classes) → gen1.py (facts) → gen2.py (spec.json) → gen3.py (SPEC.md).
