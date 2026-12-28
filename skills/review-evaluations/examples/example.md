# Review an own saved tryout ranking

This illustrates the [main workflow](../SKILL.md) and [result rules](../references/results.md), not a live run or permission to fetch or save anything.

**Person:** Who did I rate highest at tryouts?

Read the person's own saved headers after checking the connection, versions and live schemas. Resolve the selected set without guessing a title or treating a dataset ID as an evaluation ID. Use a current read for the current sheet or history for saved rows, according to the request. Neither read saves players or assigns numbers. Suppose the person chooses saved history and asks for Calculated average, highest first.

For illustration, a permitted own-history read contains three categories and these observed points:

| Player | Observed category points | Calculated average | Observed/total |
| --- | --- | --- | --- |
| Robin Lane | 8, 7 | 3.75 stars, provisional | 2/3 |
| Avery Moss | 8, 7 | 3.75 stars, provisional | 2/3 |
| Quinn Reed | 0 | 0 stars, provisional | 1/3 |
| Unavailable name | none | No calculated score; unranked | 0/3 |

Calculate Robin and Avery as `(8 / 2 + 7 / 2) / 2`, not divided by all three categories. Preserve their tie. Quinn's observed zero counts; blank or skipped categories do not. Keep any Hand-set score separate and do not recover the unavailable name from another list.

**Person:** Save that as a CSV.

Preview the chosen own saved set, exact columns, destination and unavailable fields, excluding written notes unless requested. Wait for the one yes in the person's next message to the complete review before saving. Quote fields and neutralize formula-leading text as the reference requires. Do not upload or send the file. If this were a received share, offer an on-screen ranking only, not a file or a re-share.

## A missing score is not missing coverage

**Person:** Who still needs a score before the draft?

Resolve the exact tryout and requested sheets. Suppose the caller can check one shared sheet and the evaluation player list. Of the five current players on the list, three have checkable rows on the sheet: one observed zero, one Hand-set score and one neither. The other two have no matched sheet row.

**Assistant:** On the one sheet I could check, one of three players has no score. Two other players on the tryout list weren't covered by that sheet. I can't tell whether anyone was scored on a sheet I can't read.

## Read who came without changing anything

For “who came to tryouts,” use `evaluation-attendance-read` for the exact evaluation and event, joining participant IDs only to the same evaluation's permitted player list. Explain “not marked came” rather than asserting absence. If asked to mark or clear a player, hand off to `run-evaluations`; this review never calls `evaluation-attendance-set`.
