# The still

`cam.hero(objs, lens, az, el, fill, fstop, at)`. az 0 is straight on, positive moves to the right; el is height.

| Subject | Lens | az / el | f | fill | Why |
| --- | --- | --- | --- | --- | --- |
| Bottle, jar, can | 85-100 | -6..10 / 6-9 | 9-11 | .60 studio, .46 in a set | eye level with the product makes it monumental |
| Watch, jewellery, flat things | 100 | 0..10 / 42-50 | 11-13 | .40-.56 | from above, turned 20-30 deg on the surface |
| Mug, food | 65 | 8 / 15 | 3.5 | .50 | the height of someone sitting at the table |
| Speaker, appliance | 60-90 | 0..6 / 5-13 | 3-11 | .46-.60 | turn the product, not the camera, to show two faces |
| Room | 24-35 | square to a wall / 1.2 m high | 8 | - | upright lines stay upright |

- **Turn the product** 10-30 degrees (`props.place(objs, turn=...)`) so the label still faces the lens and a second
  side shows form.
- **Fill** in a set is under a half. Leave the light somewhere to fall.
- **Off centre by a little**: `at=(.47, .44)`. It uses lens shift, so uprights stay upright.
- **Depth of field** is a number: `cam.blur_mm(c, metres)`. Under .03 is sharp, .2-.6 a soft background you can still
  read, over 1.5 a wash. f/2.8 on a small product makes a miniature.
- **Something in front, something behind.** A leaf, a stone or a table edge cut by the frame makes a place; whole
  objects lined up inside the frame make a catalogue.
- Odd groups, no equal gaps, no parallel lines, supports 40-70% of the hero's height, nothing brighter than the hero.
