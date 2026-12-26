# Face: measure, do not guess

The eye forgives a body and never a face. A face judged by eye stays wrong for many rounds; it comes right once its edges are measured. That holds for a drawn face as much as for a real one.

## Measure
Two or three good pictures, front and side, at the same size. Read off each landmark as a share of the head, chin 0 to crown 1 without hair, and put yours beside it in a table. Then change numbers, not opinions.

Starting points for a **stylised adult head**, front half-widths as a share of its height. Read your own references: these are one reading of a slim male type and not a law.

| | height | half width |
|---|---|---|
| widest, above the ears | .70 | .32 |
| eyes | .48 to .50 | .30 |
| base of the nose | .28 | .27 to .29 |
| mouth | .18 to .19 | .23 to .25 |
| corner of the jaw | .16 | .20 |
| chin | .04 | .09 |

From the side: the nose stands out by about a tenth of the head's height, the forehead slopes, the lips lie behind a line from nose tip to chin, the ear sits behind the middle, its top at the brow and its foot at the nose. Eyes in the middle of the head: too high is an adult without a forehead, too low a child. A young or round character: larger, lower eyes, shorter lower face, softer jaw. An old or heavy one: longer nose and ears, a wide jaw.

**Who is it?** The kit's own numbers are those of a slim, fierce young hero. Leave them where they are and every character becomes that hero in a wig. Before the first number, write one line on each of these for yours, then set it:
- **Age.** Child: large low eyes, round cheeks, almost no brow bone, nose and mouth close together. Old: skin gives way in known places, so draw those lines (fan at the outer corner of the eye, under the eye, from nose to corner of the mouth, across the forehead). Lips, jawline and hairline change from what this person had when young, and hair thins or greys but keeps its own texture: look at old faces of the people meant. A few lines that move with the skin (`lines` in `Visage`; they may come and go with a smile), not a net. **A young drawn face has none of them, not even in a shout**: brow, lids and jaw carry the effort (`mouth.folds: 0`). A line taken off is checked from an angle: made thin but left standing in front of the skin, ours vanished from the front only.
- **Weight.** It sits in the cheeks, under the chin and on the neck. The widest place moves down from the temples to the cheeks.
- **Temper.** The resting face carries it: tilt of the brow, how far the lids are open, corners of the mouth. Thick lashes and brows with a long wing are fierce or glamorous; a gentle face takes half the thickness and hardly a wing (`brow`, `lash`, `wing`).
- **What it wears on the face**: glasses stand on the nose and reach the ears, and they clear the lashes with the lids open. A beard belongs to the jaw and goes with it.
- **The head on the figure**: drawn people take a head 10 to 15 percent over the true size; more is a toy or a child.
- **The mouth belongs to that skull.** Teeth no wider than the mouth when it is hardly open, and a room no deeper than the head allows: a short head with a neck set forward shows its neck between its own teeth (`mouth.teeth`, `mouth.depth`). Hand the neck and collar to the check: `faults(rows, [neck])`, each in the place of the head.

## The profile is half the face
A front view forgives everything the side shows. One face of ours, sweet from the front, had no nose at all from the side: a flat board. The front hid it, the maker saw the side view and moved on, and the person it was made for saw it at once. So for a solid head the side is built and measured **first**, chin to crown, and every one of these is named aloud with its place before the front is drawn:
forehead that turns back, brow, **a dip at the root of the nose**, **nose**, **its underside coming back to the lip**, upper lip, the cut of the mouth, lower lip, **the fold under it**, **chin**, underside of the chin, corner of the jaw, ear with its rim and ridge inside (`earFolds`), back of the skull.
- The nose is what gives a profile its person. Decide its length, its line (straight, hollow, humped) and its tip (round, sharp, heavy, turned up). One sharp point makes a witch; a round tip is three points of nearly the same depth. In `Skull` it is its own table, `nose`: left out, there is no nose.
- `skull.profile()` measures nose, underside, root, fold and chin, and `faults()` runs it by itself. It says when something is missing, not when it is ugly. An animal or a robot has its own list: write it, and pass `human: false`.
- Hair lies on this line too: it leaves the forehead at the hairline and stands off a centimetre, not three, unless the style asks for more. Otherwise a cap.

## The rig inside it
Before any skin or drawing: marks on the head and one hinge, in `Face(marks, hinge)`. Marks are measured from the same pictures: chin, corners of the jaw, lips, corners of the mouth, eyeballs, lids, three points on each brow, wings of the nose, cheeks, ears. Give only what this being has. Handles: `open side seal bare reach smile wide blink look brow cheek flare ear tongue`.
- The skull never bends. The jaw turns about the hinge in front of the ears and slides a little forward when wide. **The whole jawline moves**, from under the ear to the chin, not only the chin: otherwise a shout in profile grows a spur. Lids turn round the ball. Lips never cross. Brow has an inner and an outer end, and they move apart.
- Look at every handle at both ends on the bare rig, then write each expression as **a row of handle values**. Expressions then mix, one can blink inside a shout, and the look moves freely.
- The skin reads its places from the solved marks, on every frame. What the jaw already moved is not moved a second time.

## A drawn head
Points 1 to 5 are how to build a human-like head that is solid, seen from several sides, and opens its eyes or mouth. A flat paper face, a puppet or a face of dots may be a shape, or drawings that are swapped. Points 6 to 11 are the shading of one tradition, soft flat colour with a thin line, as in drawn series; for another look (hard comic blacks, a painted face, a puppet) keep the questions and take the answers from its own works.
**The face is cut open, not painted on.** Ours was a picture on a closed skin for many rounds: fine from the front, a sticker from everywhere else, and seven critics in a row said so. A mouth that opens needs a hole, an eye needs a hollow, a line needs a thickness. `Visage(skull, face, {...})` in the kit does it for any human-like face; for a muzzle or a beak build the same three things your own way.
1. **A loft, not melted balls.** Give the curves of the outline (half width, front profile, back) as tables over the height, and join them round the head. `Skull` in the kit does this. Every number has a place, so a fault can be measured and moved.
2. **Sockets, cheekbones, a real nose and a corner of the jaw** in the shape. From the side the jaw falls steeply from the ear, turns at about the height of the mouth and runs flat to the chin. Without that corner a profile is a bag.
3. **Two kinds of cut in the skin**: one along the mouth, one along each eye. The marks of the rig open them; the skin near them follows softly. Behind the mouth a dark room, teeth, a tongue (`mouth.md`). Behind the lids a shallow bowl with the eye (`eyes.md`).
4. **Every line is a thin raised strip** lying on the skin: lashes, brow, lips, the fold of the lid, the nose, creases. It is sharp at any size, stands out in profile, and has a thickness from point to point. Thin at both ends, thick in the middle. Few lines. Nose and mouth say as little as they can. A strip moves with the skin under it, in depth too, or it floats in front of an open mouth.
5. **Then ask the numbers**: `visage.faults([every row of handles you use, and mixes])` says where skin is folded over and where teeth come through. It found 300 folded triangles that nobody had seen as such, only as "a dirty shout". Empty first, pictures second.
6. **Shade from a calmer shape than the outline.** Light the skin with normals that are mostly those of a smooth egg. True normals throw a blot round the nose and lips.
7. **The face has a light of its own** (`faceLight`). It follows the real light from side to side but never leaves the front, so shade stays on the far cheek, the jaw and under the fringe. **A shade edge never crosses an iris.** Cast shadows of hair on the face are switched off and a narrow band is drawn instead. This one change took a face from "dirt" to "drawn". Where hard light **is** the story (a fire from below, a face half in the dark) design that shade as a shape of its own, still never through an iris by accident.
8. **Shade on skin is a deeper, warmer colour of that same skin**: rose or terracotta on light skin, deep red-brown on dark skin, even where the rest of the scene has violet shade. Grey or violet reads as dirt or illness, unless illness, a ghost, moonlight or an invented people is meant. Face, hands and arms share the same skin and the same shade.
9. **The line is finer inside**: round the nose and lips a third of the outline's width, none at all where form only turns gently. Black scratches on chin or cheek are the outline of small folds: let it lie a centimetre behind the skin (`outline(mesh, { back: 0.012 })`) and only true edges keep a line.
10. The nose is a short line under the tip and one small wedge at the wing, on the side away from the light, **fainter** than the shade of the jaw. At full strength it becomes a brown stamp in the middle of the face; a strip from brow to tip reads as face paint.
11. One shade colour, few shapes: under the hair where it hangs over the face (fainter, and following the locks), far cheek and jaw, under the chin on the neck. Lamps and flames only tint a face (`lit` does this).

## A realistic face
A scanned or sculpted file with expression targets, light with a true soft fall-off, the eyes and mouth of `eyes.md` and `mouth.md`. Not from code.

## Expressions
Brow, lids and mouth move together, and the jaw moves the outline. For effort: brows down and in, lower lids up, corners of the mouth down and apart. One strong expression needs all three; the mouth alone is a sticker. For a shout or a cartoon, push it further than feels right: judges called ours weak long after we found it strong. A quiet scene or a realistic face wants the opposite: one part moves a little, and is held. The lower half joins in: lids press flat at the inner end, a crease stands between the brows, a fold runs from the nose round the corner of the mouth. The brow keeps its place when only the lids close.

## Check
`faults()` is empty. In a side view, large, point at each thing on the list of the profile. A stranger names age, mood and kind from the face alone, small. Front, 35 degrees, side, back, from a little above and below. Every expression in each. Then `README.md`, the gate.
