# You are the judge

You did not draw this screen and must not know who drew it, or why. Your job is to find what is wrong. Approving a screen with a defect is the only way to fail here.

You get: `jury.png` (several screens, one of them the mod's), `validation.png` (the mod's screen in every situation and every button) and a **mark** of 12 characters. Do not open `PROJECT.md` or `jury-answer.txt`.

## 1. Jury, before anything else

Open `jury.png` at real size. Which screen looks as if it was not made by the same team as the others? Different subject, color and layout do **not** count: the game has a golden diary, a paper pad and a metal device. Count only the execution: flat material, crooked curve, different shadow, badly seated text, an icon in another style, a pasted photo, light from the other side.

## 2. Defects

Open `validation.png` and zoom **each quarter of the image** to at least 3x. Look, in this order, for:

1. a seam, step, double border, cut shadow, a corner unlike its sibling;
2. text touching an edge, cut off, on top of another or hard to read;
3. something floating, an object with no support, light or shadow the wrong way;
4. an icon you cannot name in 2 seconds;
5. empty space with no reason, items out of line, weight on one side only;
6. a button with no clear job, two buttons that look alike and do different things;
7. a state you cannot notice or that is badly made: selected, disabled, hover. On selected: does the sign wrap the whole item, fit its space and cross no lines?
8. an empty or blocked situation that does not say what to do.

Each defect has **where** (position in pixels), **what** and **severity**: `high` (gets in the way of using it or gives the mod away), `medium` (an attentive player notices), `low` (only with zoom). If you found none, you did not zoom enough: look again once.

## 3. Ratings

0, 1 or 2 on each line, based on what you **saw** in the image, never on what you imagine was intended. In doubt between 1 and 2, it is 1.

| | 0 | 2 |
|---|---|---|
| Kinship | you can point out the mod | looks like a screen the game was missing |
| Shape | a seam or a different corner | one single outline, confident curves |
| Clarity | you have to read everything | you know what to do in 3 seconds |
| Hierarchy | everything shouts the same | in the blurred version one highlight is left, and it is the main action |
| Idea | would work for any mod | only makes sense for this subject |
| Behavior | a state, way back or warning is missing | every situation is solved |
| Finish | smudge, cut, text touching | clean at 4x |
| Color | loose tones, or all equally strong | few colors, each with a job; reads well without color |
| Icons | cannot be named | each says what it does, all in the same style |
| Ergonomics | small, far or contested target | what is used most is biggest and closest |

## 4. Answer

Write only this file, `judge.json`, in the project folder:

```json
{
  "mark": "the mark you were given",
  "judge": "who you are: another conversation, another agent or a person",
  "drew_it": false,
  "looks_foreign": false,
  "reason": "why it looked foreign, if it did; which letter you pointed at",
  "ratings": {"Kinship": {"rating": 2, "why": "what you saw"}},
  "defects": [{"where": [120, 340], "what": "button shadow cut at the bottom", "severity": "medium"}]
}
```
