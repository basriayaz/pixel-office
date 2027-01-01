# Arellah

Decisions, current state and what comes next (in Turkish): [docs/ARELLAH.md](../../../docs/ARELLAH.md).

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

## Colours, browser and faces

- `look/colour.py`: `colour(hair, eye)` re-tints her hair, brows and irises in Blender; `colour("platin","asil")` restores the originals.
- `web/export.py`: `Arellah.blend` -> `~/Documents/Arellah/tarayici/arellah.glb` (about 9.4 MB, 78k triangles, five clips). Clothes are lightened and their detail baked to textures.
- `web/index.html`, `web/faces.js`: the test page, separate from the office. `faces.js` makes different women from the one model by bending the head in space, face shapes included.

The page is served from `~/Documents/Arellah/tarayici`, which also holds the model and a copy of three.js 0.188 (`three/build`, `three/examples/jsm`). Copy the two web files there after editing, then:

    cd ~/Documents/Arellah/tarayici && python3 -m http.server 4810 --bind 127.0.0.1

The model, the Mixamo clips and the exported `.glb` stay out of the repository.

## In the office (a copy)

`office/setup.sh` builds `~/Documents/Arellah/ofis`, a copy of the office with one Arellah woman (`office/arellah.js`); the office in the repository is only read. The office still computes its own unseen body and her 101 bones follow it, hands and feet to the same places. Start it with its own data folder:

    cd ~/Documents/Arellah/ofis && PIXEL_OFFICE_HOME=~/Documents/Arellah/ofis-veri node bin/pixel-office.js --global --no-open --port 4799

She is kept typing for the trial; `window.AR_FREE = 1` in the console lets her live her office life.

"Ofise gir" walks as her. Walking and waiting are the Mixamo recordings, fitted to the office's steps; sitting, typing, running, ducking and jumping are the office's own. M switches the recordings off and on to compare.

"Yüz ve konuşma" (`office/talk.js`) opens a close-up: eight looks, and a sentence she says with the mouth of each letter, timed by the word events of this computer's own Turkish voice. `web/export.py` keeps 27 more face shapes for this (glb 10.9 MB).

## The Unreal game

The current line of work; decisions and state are in `docs/ARELLAH.md`. Working files live in `~/Documents/Arellah/unreal`, `unreal/arac` and `unreal/oyun` here are copies.

- `terzi/`: garments, heels and boots cut and draped on her body (`kalip*.py`, `kumas.py`, `dolap*.py`), strand hair (`sac*.py`, `tel*.sh`)
- `motion/mixamo_al.py` -> `isle.py` (calmed office clips), `kollar.py` (arms of the walks), `elle.py` (made by hand). `elle.sh "name name" "name"` builds groups in parallel with a contact sheet
- `ofis3/`: `mobilya.py`, `bina.py` (also writes the seats), `esya.py` (things she holds)
- `unreal/parcala.py`, `export*.py`: body, clothes and hair as separate pieces
- `unreal/arac/`: `ac.sh`, `kapat.sh` (save first), `derle.sh`, `hareket_al.py`, `ofis_kur.py`, and `tur.sh TRIAL W H`, which runs the game through a trial and leaves pictures in `Saved/Deneme`
- `unreal/oyun/`: C++ sources. `Calisan` is the employee (looks, actions, face), `OfisModu` the office, `OlusturModu` and `SOlusturEkrani` the creation screen
