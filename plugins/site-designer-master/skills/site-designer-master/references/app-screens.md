# App screens

For the inside of a product: a workspace home, a list, an editor, a flow of steps, settings, and each of them on a
phone. A page has to win a stranger; a screen is used every day by somebody who came to do one thing, so the measure
is how fast they find it and how sure they are that it worked. The mode is Operate ([page jobs](page-jobs.md)).

## What changes in the steps

- **The product's look is the pick.** Use its tokens, type and components. The picker is for a product that has no look
  yet, or when the user asks for a new one.
- **List what exists first.** Before drawing, write down every action, link, state and shortcut the current screen has,
  the small ones too. After the build, find each one again in the new screen. A
  redesign loses functions quietly: nobody misses them on the picture, only at work.
- **Order before colour.** Write the screen's one job in a sentence, then set what comes first, then the look. New
  colours or fewer boxes over the same order is a repaint, and people feel the same noise. Draw two or three
  structures that differ in order and layout, with real content, and let the user choose by sight before any code.
- **Test the owner's idea, do not just apply it.** Draw it beside the best alternative, recommend one and say why. An
  owner's idea names a real problem, and is not always its best answer.
- **The scripts read a built static site.** Options drawn as static pages go through them. Screens in the product's own
  code get the walk below, in the running product.

## Structure

| Rule | Why | Check |
| --- | --- | --- |
| **One place to start.** One primary action on the screen. In a flow, the step's field or choice is in focus and the rest is quieter; a step that needs input shows where to put it. | Two equal starts make people read everything before doing anything. | squint: one thing stands out |
| **Kinds are not mixed in one list.** What the thing says, how it looks and what it is for are three areas, not siblings in one menu. | Mixed, the settings read as part of the content. | name the kind of every item in each list |
| **Separate areas are separate panels; a list that needs the width gets it.** All screens share one content width and one place for the title. | A long list in a narrow column hides what people compare, and content that shifts between tabs feels like another product. | switch between the tabs |
| **The work stays large and in view beside its controls.** Changes are reviewed one at a time, and the view moves to each one. | When the panel crowds out the work, people approve what they cannot see. | the step at 1440 and at laptop height |
| **Order can be changed in plain sight.** A visible grip, and Move up and Move down for keyboard and touch. | A handle that appears on hover is not found. | reorder with the keyboard |

## Controls

| Rule | Why | Check |
| --- | --- | --- |
| **Three roles, three looks.** A field to type in, a selected tab or row, and a button never share one grey: for example an outline and a sunken ground, a lighter fill, a flat fill. | In one grey, people press fields, type at buttons and miss which row they are on. | cover the words: can you still tell them apart? |
| **Defaults instead of questions.** The usual choice is on, the variants sit beside it, one button runs it ([decisions](decisions.md)). Never fold a control people look for away behind the result. | Folding looks calmer and fails: they do not know it exists. | ask somebody to find it |
| **One button, one ink.** Label, icon and cost share one colour on one fill. | A button in three colours reads as three things. | the critic |
| **Editing in place ends in place.** Done and Cancel sit right under the field; the button that opened the edit does not close it. | A phone keyboard covers a bottom bar, and a button that changes its meaning is pressed by mistake. | edit at 375 with the keyboard open |
| **Same act, same part.** Every yes or no setting is the same switch; the whole row opens the item, not a small link at its end. | A second pattern for the same act has to be learned again. | the settings and list screens |

## Noise, and what stays

Remove, then look again and remove more: labels that repeat the thing, helper text under a clear field, version
numbers, a badge on every row (keep the exception), clouds of pills, a second link to the same place, a notice for a
change people can already see.

Keep what trust stands on:
- **Saved is visible**: a clear state that changes while saving and when it fails.
- **Balance and cost look the same everywhere**: one icon, one number format, in the header of every screen and on every
  button that spends it. People should know the price before pressing, not after.

**Marks mean something.** Empty circles beside suggestions look like checkboxes waiting for a click; use
plain rows, and a tick only when the thing is done.

**Previews are true.** A thumbnail draws the user's own content, not a drawing of a page: they choose by how their thing
will look.

## Results and promises

- **A poor result starts with what does match**, then says the gaps plainly with the next step for each. Leave out a
  number that only crushes; never hide the gaps or raise the score.
- **Do not promise what a control cannot guarantee.** A button that may fail says "Try to", and when it did
  not work the screen says so, and that nothing changed.

## Every state

An undesigned state falls back to the old look, and the product becomes two. Beside the list in [states](states.md),
draw: very long content and several pages, a conflict (changed in another tab), a zero balance, waiting on slow work,
and a reply that failed halfway. An unfinished feature is marked "coming soon", never left half open.

## The phone

Designed before the build, and built together with the wide screen: added later, it becomes the wide screen squeezed.

- Main areas as bottom tabs: an icon with its word, and the current one clearly lit.
- One header per screen, and one link to each place.
- A panel opens as a bottom sheet over the content, so the work stays behind it. Back returns to where they were.
- The buttons of one decision share one row. The bottom bar leaves when the keyboard opens.

## The walk

Use the running product, not the drawings: real content, the longest you have, in every language it serves (two in one
line too). Do the screen's one job from start to end at 375 and 1440, then with the keyboard alone. Bring up each
state. Go down the list of existing functions and mark each ✓ or ✗. A fresh reader who sees only the pictures should
be able to say, in five seconds, what the screen is for and where to start.
