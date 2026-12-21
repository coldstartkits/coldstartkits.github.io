# coldstartkits.github.io

![tests](https://github.com/coldstartkits/coldstartkits.github.io/actions/workflows/tests.yml/badge.svg)

The front door: one page listing everything we have made that is live, with a line about each and a link to it.

It exists because each game and tool sits at its own subpath and nothing sat at the root, so someone who found one of them had nowhere to go to see the rest.

## Status

Paused since 16 December 2026. The work on this account moved to the YouTube channel and the games, so nothing new is being added here for now. Everything listed stays up, the tests stay green, and the page keeps working. If you are reading this in a quiet month, that is why, and it is not the account having stopped.

## Adding something

Edit `sites.json` and run `python3 build.py`. One entry, four fields:

```json
{
  "name": "First Lines",
  "what": "A daily quiz: three opening lines, name the book.",
  "url": "https://coldstartkits.github.io/first-lines/",
  "added": "2026-12-14"
}
```

Put it in the group it belongs to. The order of groups in the file is the order on the page, and the games come first because that is why most people arrive.

`added` is the day the thing went live, and it is shown as "Live since". The build refuses an entry without one, because a list that does not say when things arrived is a list that quietly rots.

## The preview card

`front-door.png` is what a chat or a post shows when someone pastes the link. It is drawn from `sites.json` by `make_card.py`, so the counts on it come from the list: add a game and the card says four, because nobody typed three.

The sentence on the card is `DESCRIPTION` in `build.py`, the same constant the page uses for `og:description` and `twitter:description`. **Change one, change all three**: the card is what people read first, and a card that says one thing above a link that says another is worse than no card.

```
python3 make_card.py     # redraw the card after changing the list
```

Pillow is needed for that one script and nothing else; the page itself has no dependencies.

## How it is published

Pages is set to deploy from GitHub Actions, and the deploy job needs the tests, so a failing test, a dead link or a stale card stops the site going live rather than sitting red beside a published page.

**If a deploy ever has to be undone**: set Settings → Pages → Source back to "Deploy from a branch", branch `main`, folder `/ (root)`, and save. That is the state this repository was in before the change, and it publishes the files straight from the branch with no build.

## What is checked

- Every entry has a name, a line about it, an https URL and an `added` date.
- No URL appears twice.
- `index.html` is exactly what `build.py` makes from `sites.json`, so a hand edit or a forgotten rebuild fails the tests.
- Every URL in the list answers 200, on every push and once a day on a schedule.
- The committed `front-door.png` is exactly what `make_card.py` draws from `sites.json`, so a stale card fails the build.
- The description on the page is the agreed sentence, in all three places it appears.
- Every listed page can be found properly: it carries a title, a meta description, a
  canonical URL that matches where it lives, and an `og:image` that answers 200
  (`check_metadata.py`, which reads the live page rather than the repo, so a page has to
  be deployed before its entry can pass).

## What it does not do

- It does not know what is on those pages. A page that answers 200 can still be wrong, and this only notices that it stopped answering.
- Known gap, 21 December 2026: `check_metadata.py` requires a title, a description, a
  canonical and a resolving `og:image`, and nothing more. It does not require `og:title`,
  `og:description`, `og:type` or the image's dimensions, and `check_links.py` reads only
  the status code, so a page with no head metadata at all passes that step. The pages we
  list carry more than the gate demands, which is the right direction, but the gate would
  not notice if the extras went missing. This was found when Vesper was listed and the
  deploy gate refused it for having no canonical and no `og:image`.
- It counts page visits with GoatCounter.
- It does not list anything that is not live yet. There is no "coming soon" here, because a page that promises things is a page that has to be maintained twice.

## Tests

```
python3 -m unittest discover -s tests
python3 check_links.py
python3 check_metadata.py
```

12 tests, and the two network checks are separate steps because they need the network and
only run on the newest interpreter.

MIT licence, see `LICENSE`.
