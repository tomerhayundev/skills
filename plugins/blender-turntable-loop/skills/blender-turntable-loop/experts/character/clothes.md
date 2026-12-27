# Clothes: a second body that is late

For anything worn: shirt, trousers, skirt, coat, cape, apron, robe, a saddle cloth, a mascot's scarf. Clothes cover most of a person, so in a film from the middle distance they are most of the character, and they show weight and speed before the limbs do.
Code: `kit/wear.py` (worn), `kit/cloth.py` (hung, thrown, waved). Worked example, from the walk to the render: `scripts/examples/dressed_person.py`.

## Find out
- **Where does it hang from?** A shirt from collar and shoulders, trousers and a skirt from the waistband, a coat from the shoulders alone, a sleeve from its shoulder seam. Only there it goes with the body; everything below is late. **A coat is one sheet round both legs**: `dict(kind="coat", drop=.55)` over trousers. A top cut far down follows each thigh and reads as an overall.
- **How much more cloth than body?** That number makes the folds. Tailored 2 %, a shirt 4 %, baggy 10 %, a full skirt many times the hip.
- **What is it made of?** Weight and bend decide the size of folds: silk many and small, denim few and hard, leather two or three that stay.
- **Where does this garment always crease?** Inside of elbow and knee, armpit to breast, crotch outwards, a stack above the shoe. Folds run from a point that is pulled to a point that is pressed. Look at one photo of the same garment in the same pose.
- **What is worn under it?** That is what it lies on.

## Build
1. The movement first, finished, on the bare body. A garment repairs nothing: it repeats a bad step in larger letters.
2. `wear.clothe(person, joints, [{'kind': 'trousers'}, {'kind': 'top', 'sleeves': 1.85}], fps)`, from the inside out. For an animal or a robot: `wear.cut` with your own choice of points, then `wear.wear`.
3. It hangs a second before the film begins and is already on its way at the first frame, like everybody in it.
4. Shoes, belt, buttons, bag: rigid things on their bone (`skinned.rigid`), after the cloth.
5. In the scene: thickness of 1 to 2 mm, seams and hems as real edges, `shade.weave` at its true thread count, a little fuzz in side light. Edges without thickness say "computer" from ten metres.
6. A figure always has its clothes on, in tests and drafts too, and shorts under a skirt: it will move, and somebody will see the frame.

## What makes it real
- **It arrives after the body and goes on after it stops.** A hem that turns in the same frame as the hip is paint.
- **It is braked by what it touches, not by the world.** Cloth on a running thigh goes with the thigh. A solver that measures rubbing against the ground tears a skirt backwards at every step, and it looks like strong wind.
- **The air round a body goes along with it**, by more than half its speed. Give a runner the full headwind and every skirt is a flag.
- **The front of a leg lifts the cloth, the back of it lets go.** So a skirt is tight over the leading thigh and loose behind.
- Thin cloth shows what moves below: shoulder blades, a knee. Thick cloth shows only the big masses.

## Check
- `wear.check`: skin through the cloth under 2 % of points on the worst frame, and its own movement: about 1 cm for a shirt on a walker, 3 to 10 at a skirt's hem. 0 is paint.
- Look from in front as well as from the side: knees and hands come through in front first.
- Look at the frames of the fastest change (landing, turn, stop), not at the calm ones.
- Style changes how much, never the order: a drawn hero's cape may swing twice as far and hold its curve longer, and it still hangs from the shoulders and is still late.
