# Gameplay

Decides what a person does here, and why they do it again.

## What makes it good

- **The hands come first.** Moving is a pleasure before there is any goal. If crossing an empty grey floor is dull, no story
  repairs it.
- **One verb.** Drive, climb, hide, build, look. The whole game is that verb in new situations.
- **Clear now, open later.** The next step is obvious; the best way to do it is not.
- **Fair danger.** It is seen before it hurts, and the player knows what they did wrong.
- **Every press is answered** at once, in the picture and in sound.
- **Easy to begin, quick to begin again.**

## What gives a weak game away

Text that explains what the level should show. A goal nobody noticed. Dying without knowing why. Waiting. A menu with twelve
choices for one activity. A second system added because the first was dull.

## Order of work

1. One sentence: "You [verb] to [goal], while [danger]". A person hears it once and can repeat it.
2. Controls on a grey floor, until they are good.
3. Measure the player: speed, jump length and height, turning circle, stopping distance. **Every size in the level comes from
   these numbers.**
4. Draw the level as text or a plan, one sign for each square. Build it grey, then check it square by square.
5. The full loop, still grey: start, play, win, lose, start again.
6. A person who did not build it plays, and nobody helps. Watch where they stop.
7. Only then the look, the sound and the second level.

## In Unreal

- Work on the engine's template or sample for this kind of movement. Controls built from nothing were the part agents broke
  most. `[untested: reported, 5.8]`
- Keys, mouse and gamepad go through Enhanced Input, on by default. Each thing the player can do is one Input Action, and a
  Mapping Context ties it to keys. Contexts can be swapped while playing, for example from walking to driving.
  `[untested: official]`
- Screens and menus are built with Unreal's own interface system (UMG). Check Hebrew letters and right-to-left order in the finished
  file; we have not studied either. `[untested: ours]`
- Movement that no template has (swimming, a submarine, flying): the nearest template, with its movement replaced on a grey level
  before anything else. `[untested: ours]`
- One system for each request: its goal, what done means, and what must not change. Ask for a report of what was made.
  `[untested: reported, 5.8]`
- Simple Blueprints suit an agent. Large animation graphs and whole combat systems took hours and several repairs.
  `[untested: reported, 5.8]`
- Let every input be played from a script too: a console command for each action, a fixed random seed, and the state written to the
  log. In the project where this was reported it was done in C++; with Blueprints alone try one action first. Then the game can be tested a hundred times. `[untested: reported, 5.9]`
- Automatic play proves that rules work. It never proves that it is fun, or that a player cannot walk around the whole level.
  Walk it. `[untested: reported, 5.9 preview]`
- Project rules file for later sessions: folder for new things, units, directions, what is never touched. Read it first, add to
  it last. `[untested: reported, 5.9 preview]`

## Smaller fields

- **Controls:** help a little without showing it: a jump accepted a moment late, a path that gently holds the wheel.
- **Enemies:** they show intent, act, then rest. The rest is the player's turn.
- **Guidance:** light, a path, movement and sound, in this order. An arrow is the last choice.
- **Screens:** only what changes a decision, large, near where the eye is. Hebrew and Arabic read from the right.
- **Reward:** a new view, a new way to move, a surprise.
- **Small children:** one or two keys, no reading, no time limit, a loss that only sends them back a little. Watch the child play.
- **Safe for its players:** no pressure to pay or to return, and content that fits their age.

## Checks that can fail

- [ ] A stranger starts, understands and finishes a round with no word from you.
- [ ] Win, lose and start again, three times in a row, with no leftover from the last round.
- [ ] Twenty rounds played by script: no error in the log, no stuck round.
- [ ] Tried on purpose to break it: leave the level, press everything, do nothing for a minute.
- [ ] From press to visible answer: no delay the hand can feel.
