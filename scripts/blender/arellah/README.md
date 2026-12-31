# Arellah

Clothes and motion for the Arellah figure, made in Blender 5.2.

The model, the Mixamo clips and every `.blend` stay out of this repository: they are licensed for personal use.
They live in `~/Documents/Arellah/`:

- `Arellah.blend`: the finished scene (tee, jeans, shoes, five motions on one NLA track, timeline markers)
- `kaynak/`: the original downloads
- `yapim/`: working copies the scripts read and write (`work.blend` -> `stage1.blend` -> `stage2.blend`), with a copy of these scripts

## arellah/ (clothes)
- `real1.py`: drapes the cloth; it edits and runs `dress.py` (cut from her own body) and `sim.py`. `work.blend` -> `stage1.blend`
- `detail.py`: seams, pockets, stitches, denim and cotton. `stage1.blend` -> `stage2.blend`
- `finish.py`: the older, simpler finish without the drape
- `go.sh <tag> [sim] <views>`: runs the steps and renders; `view.py`, `shoot.py`, `pose.py` are its helpers

## motion/
- `retarget.py`: `retarget(scene, armature, clip, action_name, inplace, lean)` moves a Mixamo clip onto her skeleton. `lean` is degrees of forward lean: walk 8, idle 3, talk, sit and type 0
- `slim.py`, `feet.py`: keep the shoe inside the hem and hide the skin inside the shoe

After editing a script here, copy it to `yapim/`.
