# Photo-based PC panel V2

The owner screenshot of a9f8b85 confirms original callout suppression,
new image upload, original live garage/title/Done preservation. The
Classic asset's inherited transform produces roughly -45 degrees of
rotation and anisotropic scale. The original source itself is diagonal.
The new owner-local asset generator prewarps an upright layout for that
transform, without any native C++ or FNG changes. Its affine estimate
was obtained by SIFT and affine RANSAC matching the previous PS4 art
against the 1920x1080 screenshot (343 inliers in the refinement).
All four design rectangle corners fit inside the inverse transformed
source, checked numerically. A forward projection of both generated
panels with local placeholder controller illustrations stayed inside
the intended window bounds. Synthetic background removal and byte
counts also checked. This is simulation, not Windows visual validation.

Run from the branch's research/wiicompiled_undercover directory with
Python 3 and Pillow installed:
    python make_pc_photo_panels.py --output /c/UC-private

Default downloads are Evan-Amos public-domain studio photographs:
https://commons.wikimedia.org/wiki/File:DualShock_4.jpg
https://commons.wikimedia.org/wiki/File:Microsoft-Xbox-One-controller.jpg
Network access in the development container failed, so default photo
retrieval, actual cutout quality and the final photo panels have NOT
been tested. The owner can instead pass --ps4 and --xbox local image
paths; transparent PNG preferred. The script writes the same two
2097152-byte RGBA files and upright PNG previews, plus source credits.
Back up prior files first if desired. Neither game's data nor photos
are committed. Keep existing launcher flags, no rebuild. The compact
upright rectangle fits the existing rotated texture quad, so its
width is limited to about 528 pixels at the reference 1920x1080
output; for a larger panel, a future scoped geometry or renderer
change is needed. Different aspect/HUD configurations are untested.
No unimplemented actions advertised and no changes to input mappings.
