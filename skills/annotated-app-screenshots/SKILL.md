---
name: annotated-app-screenshots
description: Use when writing a user guide, help article or onboarding doc for a web or mobile app that needs phone screenshots with numbered callouts. Maps features from the code, captures real phone-size screens with a test account and fake data, places numbered badges that never cover text, and runs a visual QA pass before publishing.
version: 1.0.0
license: MIT (code) and CC BY 4.0 (text)
---

# Annotated App Screenshots

A good guide shows the exact button on the exact screen the reader sees, with a number
that matches the step. Bad guides have callouts covering the label they point at, menus
that the reader's role cannot open, and real customer names in the background. This
skill produces phone-size annotated screenshots that are accurate, readable and safe.

## When to use

- Writing "how to" guides per user role (admin, teacher, member, customer).
- Help-center articles or onboarding docs that need screenshots.
- Refreshing screenshots after a UI change.

## Procedure

### 1. Map features from the code, not from the marketing page

- Read the navigation config and the permission map: which menu items each role sees
  and which permission each route checks.
- A visible menu item is not proof that the page opens. Crawl every URL per test
  account and record 200, 403 and redirects. Guides that send readers to a 403 page are
  worse than no guide.
- Write the guide per role from that crawl.

### 2. Use an isolated environment and fake data

- Run the app from a separate worktree and a local database copy; never point the
  capture script at production data.
- Create test accounts per role. Fake names end in "Example" and emails use the reserved
  domain `example.com`, never a real-looking domain.
- If the login form has a bot check, create a session row directly in the local
  database and set the session cookie, instead of weakening the form.
- If the guide must use a real account, confirm the account really holds that role in
  the membership table first, and blur personal data (avatars, emails, phone numbers,
  names) during capture, not afterwards.

### 3. Capture at phone size

- Viewport 390x844, device scale factor 2, mobile mode, light theme unless the guide
  is about dark mode.
- Save each shot twice: plain and annotated.
- Annotations are drawn as an overlay from each target's bounding box: a red rectangle,
  a numbered badge and a short arrow.

### 4. Place badges so they never cover text

- Collect the text rectangles on screen (every text node's client rects).
- Try candidate badge positions around the target (right, left, above, below, and
  diagonals) and pick the one with the least overlap with text, whose arrow does not
  cross text and which stays inside the safe area (below a sticky header of about 63 px,
  above a bottom bar of about 80 px).
- `scripts/badge_placer.py` implements this choice; feed it boxes from your capture tool.
- For full-width targets give a manual position.
- Multiple targets: scroll so their union sits in the safe area; if it does not fit,
  split into two screenshots.

### 5. Visual QA

- Build a contact sheet of 8 annotated shots and review it (a vision model works well):
  one line per image, flag `PROBLEM:` for a badge covering text, a box on the wrong
  element, unblurred personal data, or a cut-off target.
- Ambiguous selectors (a "Print" text that also matches a truncated tab) must be scoped
  to the right card or container. Redo the flagged shots.

### 6. Write and hand over

- One numbered step per badge, using the exact on-screen label.
- Stop at markdown plus images and ask where it should be published; publishing
  pipelines for blog posts usually have rules that do not fit product guides.

## Script: badge placement

```bash
python3 scripts/badge_placer.py layout.json --svg overlay.svg
python3 scripts/badge_placer.py --self-test
```

`layout.json` comes from your capture tool (`boundingBox()` of the targets, client rects
of the text):

```json
{"viewport": [390, 844], "safe_top": 63, "safe_bottom": 80, "badge": 28,
 "targets": [{"n": 1, "box": [16, 120, 160, 44]}, {"n": 2, "box": [300, 700, 74, 40]}],
 "text": [[16, 172, 358, 20], [190, 128, 180, 24], [16, 650, 260, 18]]}
```

Real output:

```
badge 1 -> (16, 86) above, text overlap 0 px2, arrow crosses text: no
badge 2 -> (266, 706) left, text overlap 0 px2, arrow crosses text: no
SVG overlay written: overlay.svg (2 boxes, 2 badges, 2 arrows)
```

Badge 1 did not go to the right of the button because a label sits there; it went above.

## Capture snippet (Playwright)

```js
const page = await browser.newPage({ viewport: { width: 390, height: 844 },
  deviceScaleFactor: 2, isMobile: true });
await page.goto(url);
const box = await page.getByRole('button', { name: 'Add member' }).boundingBox();
const text = await page.evaluate(() => {
  const out = []; const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (w.nextNode()) { if (!w.currentNode.textContent.trim()) continue;
    const r = document.createRange(); r.selectNodeContents(w.currentNode);
    for (const c of r.getClientRects()) out.push([c.x, c.y, c.width, c.height]); }
  return out; });
```

## Pitfalls

- Writing steps for a menu item that the role sees but cannot open.
- Real names, emails or avatars in the background of a guide screenshot.
- Fake emails on a real-looking domain; use `example.com`.
- Badges placed at a fixed offset, covering the label they explain.
- Targets hidden under a sticky header or bottom navigation bar.
- Desktop-size screenshots in a guide people read on phones.
- Adding annotations by hand in an image editor, so every UI change means redoing them.

## Verification

Every step's label matches the screen, every badge passed the overlap check, the
contact-sheet QA has no open `PROBLEM:` lines, and no personal data is visible.

## Related resources

- SantriOnline, whose role-by-role app guides are produced this way:
  https://santrionline.com
- Its web app: https://app.santrionline.com
- More free agent skills by the same author: https://github.com/Santrionlinecom/santri-skills
