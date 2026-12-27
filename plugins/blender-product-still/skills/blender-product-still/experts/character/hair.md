# Hair and fur

## Find out
Direction on every part of the body, length, density, how many coats, where it parts, where it is worn, where bare skin begins and how.

## Build
- **Real strands**, not a texture. Two coats for fur: a dense short soft one (about 80 percent) and longer, thicker, straighter guard hairs (about 20), with about 1 percent strays. For a head of hair: locks inside locks, and flyaways.
- **Locks at two sizes**: strands are drawn to a leader's tip. Even spacing looks airbrushed.
- **Colour by strand**: darker roots, lighter tips, tone varying by lock and by hair.
- Order of size: some 5 strands a square millimetre on a cat-sized body; 800,000 in all still renders on a 10 GB card.
- **Bare skin to hair has no border.** Down covers the bare part and grows longer over a zone. Make one smooth number, "how far into the coat", and let length, density, lean, hair colour, root colour and skin colour all ride on it. A threshold on any one reads as a wig.
- **The skin under a coat is a shadow, never flesh.** Where a limb lifts (armpit, groin, the fold of the neck) the hairs part and the skin shows. Give it a dark, nearly grey tone taken from the hairs that grow there, without light passing through it; the pink of the face, or even the warm tone of the roots, shines out as a wound. Look at the pose with the arms highest.
- **Two colours meet** by mixing hair by hair over a wide band, many of them two-toned. A soft change on every hair at once reads as spray paint.
- **Light**: a small sun from the side or behind and a weak sky, so hairs shadow hairs. Light from everywhere wipes the strands out.

- **Short hair that all lies flat one way mirrors the sun as one sheet**, and a furry crown reads as bald although the hairs are all there (800 a square centimetre in the case that taught this). Count the hairs before you add any; then make them a quarter longer, lift the tips 1 to 3 mm off the skin and let each lean its own way.
- **Look at the coat from every side the film will show**, at the widest turn of the head. A grey test shows no bald crown and no gap behind an ear; a coat grown for the front has both.
- **Skin under a coat is dark**: give it a deep tone of the hair that grows on it, never the bare skin's own colour. Wherever hair parts (a bent knee, an armpit, a stretched throat) one should look into depth; a pale patch reads as a bald spot.

**Wet** is another coat, not a glossy one: hairs join into pointed locks with skin showing between them (`clump` far up, count of free strands far down), they lie flat along the body, the colour goes darker and deeper, each lock has one sharp highlight, the outline shrinks to the body underneath, and drops hang from the lowest tips.
Half wet is patches of both. Shaken, `move.shake` gives the roll and `waves.flung` the water: drops leave the tips along the way they were moving, most of them in the first swings; afterwards the coat stands in spikes, still damp.

## In motion
`flesh.Coat` does what this part asks: each strand is rooted in a square of the skin and laid anew on every frame from the skin's own direction and curve; `kit/skinned.py` gives it to Blender with its speeds.
Each strand is carried by the bones at its root, and on a face by the face's own movement.
A coat is combed on a straight limb and seen on a bent one. **Over a sharp bend the hair lies along the skin, over the cap and down the next bone.** Turned with the bones alone it stands up at the knee or elbow and opens like a parting. So near a bend work out the lie of the hair anew on every frame (from the skin's own direction there and the two bones), and look at the most bent pose from close before any long render. Long hair lags and settles; short fur only follows. Fur is pushed aside where something touches.
**A coat has a will of its own.** Feathers, hackles, a crest, fur in the cold or in fear rise from the root, and never all at once: it runs over the body in .3 to 1 s, each piece a little in its own time, up fast (.15 s), down slowly (about 1 s). Raised, they show their dark undersides and the gaps between them: the coat changes its tone, not only its outline. `move.wave(c, roots, begin, start, speed)` gives one number for each piece; turn it about its root by that.
**Feathers**: each is a shaft with single barbs, bent, some of them split; laid like roof tiles from the tail end forward so that each covers the next one's root; tiny and scale-like at the face, long at the neck; pattern belongs to the feather (its edge, its tip), not to a picture laid over all of them.

## Check
A straight line in the coat is geometry (a seam, an open edge), not hair. 1:1 windows on a border, a shoulder, the outline against a bright ground. Two neighbouring frames of a turn: no strand jumps.
