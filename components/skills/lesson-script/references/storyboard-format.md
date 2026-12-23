# Storyboard format

Use this layout so that a person or a tool can build the lesson without asking what was meant.

## File outline

1. Title, audience, objectives, the sentence to remember, target and calculated length, sources with versions
2. Segments
3. Check questions with answers
4. Fact-check list
5. Hand-off notes

## Segment

```text
Segment 3: Why the second lookup is faster
Time: 01:10 to 01:45 (35 s, 78 words)
Narration (shortened in this example):
  The first time, the resolver has to ask three servers. [cue A] It then keeps
  the answer for as long as the record allows. [cue B] So the second time, it
  answers on its own.
On screen:
  Start: resolver in the centre, three servers on the right (as at the end of segment 2)
  Cue A: a small table "Cache" opens under the resolver and one row is added
  Cue B: a new request arrives; the arrow stops at the table; the servers fade
  End: the table stays on screen
Text on screen: "Cache", "TTL 300 s (example)"
Meaning carried only by the picture: the servers are not contacted
```

Rules:

- Start and end states match the neighbouring segments, so nothing jumps.
- A cue is placed directly before the words it goes with.
- At most one thing moves at a time, unless the relation between two movements is the point.
- Keep one colour and one shape per concept for the whole lesson, and do not rely on colour alone.
- Keep text on screen to labels, values and commands.

## Timing

Seconds = words / words per minute x 60, plus planned pauses. Example: 78 words at 140 words a minute is 33 seconds, plus a pause of 2 seconds.

A reader who works through a listing or a dense diagram needs silence. Plan two to four seconds.

## Fact-check list

| No. | Claim | Segment | Shown or said | Source and version | Status |
|---|---|---|---|---|---|
| 1 | A resolver may keep an answer until its TTL expires | 3 | Both | RFC 1035 | Unverified until the source is opened |

## Hand-off notes

- Assets: list each picture, icon, recording or capture, with owner and licence.
- Elements used in more than one segment, with their names.
- Exact spelling of all text on screen.
- Pronunciation list.
- Captions: the narration text. Descriptions: every "meaning carried only by the picture" line.
- Open points that block production.
