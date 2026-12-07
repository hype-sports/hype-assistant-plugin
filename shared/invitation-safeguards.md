# Invitation and emergency-contact safeguards

Use [One review, one yes, all changes](../agents/hype.md#one-review-one-yes-all-changes) for consent across the whole requested list. This reference adds tool-specific checks, not a separate approval boundary, page ceiling or team/division limit on that list. Several teams or divisions can be reviewed together only when each exact target is independently identified and authorized. One yes never combines server calls into an invented bulk endpoint.

For evaluation invitations, follow the [evaluation invitation workflow](../skills/run-evaluations/references/actions.md#8-evaluation-parentguardian-invitations). Keep the exact-target review, notice, no-duplicate and pacing safeguards. Use only saved addresses and show an address only to the requesting manager when they specifically ask to see it. The recipient-address rules below, the one read after an unknown outcome, league jobs, league allowance and individual invitation keys do not apply.

For invitation lists, including saved-import recipients, follow [Invitation jobs and safe progress](../skills/invite-families/references/reviewed-job.md): one whole-list start, requested known-job progress and optional reviewed cancellation, never legacy preview/send calls or per-parent checks. Use the whole-list check below, not individual recipient checks. For contacts from those same source rows, also follow [Same-row emergency contacts](../skills/invite-families/references/emergency-contacts.md): add-only, with no whole-list update fallback.

## Player and family invitations

Before sending any of the six invitations below, check the exact people, addresses and scope. Show the user what will be sent and wait for one explicit yes. The check does not send, reserve delivery, or tell you whether anyone has an account. It is not the user's yes.

After the yes, send exactly what was checked, with the returned `confirmationId`. The receipt expires after five minutes and can be used to start that send once. Send in the same assistant session as the check; in a new session, run a new check and get a new yes from the person before sending. If any address, player, group, slot, row order or other input changes, check again and ask again. If the first send, with no earlier attempt whose answer was lost, is refused because a confirmation is needed (usually the check expired, for example because the person took longer than five minutes to read a long list), nothing was sent: check again with the same inputs before saying anything else, then say plainly that nothing was sent yet. If the new check returns the same people and addresses, show that list again, say it is unchanged, and ask for one more yes. If anything changed, show exactly what changed and review the full list again. Send with the new check's `confirmationId` and the same operation key; never treat the earlier yes as covering the new check. This does not apply after a send whose answer was lost: that outcome stays unknown and follows the retry rule below. Never guess an address or look up an account to fill one in.

| What the user wants to send                                           | Check first                                      | Then send                                  |
| --------------------------------------------------------------------- | ------------------------------------------------ | ------------------------------------------ |
| One League parent or guardian invitation entered by hand              | `league-player-guardian-invitation-create-check` | `league-player-guardian-invitation-create` |
| One League parent or guardian invitation to an address from an import | `league-import-guardian-invitation-create-check` | `league-import-guardian-invitation-create` |
| A player-profile owner invitation                                     | `owner-invitation-create-check`                  | `owner-invitation-create`                  |
| A player-profile Friend invitation                                    | `player-friend-invitation-create-check`          | `player-friend-invitation-create`          |
| League parent or guardian invitations in parts of up to 25            | `league-guardian-invitations-batch-send-check`   | `league-guardian-invitations-batch-send`   |
| One League invitation job for a complete selection                    | `league-guardian-invitations-start-check`        | `league-guardian-invitations-start`        |

The skills choose the path. Invitation lists and saved-import recipients always use one whole-list job (the last row), whatever their count; the skills here do not use the import-address or 25-part batch rows. Those rows are listed so a check is never skipped if one of those tools is ever called.

For a batch, check each exact ordered part before asking for one yes for the full list. Send each part using its own confirmation. For a job, check the full ordered selection once and start one job with that confirmation; do not split it into parts. The advisory whole-list preview never replaces these checks.

If an answer is lost, say the outcome is unknown. Do not retry on your own or start another send. For a deliberate, supported retry after the user asks, use the same operation key and unchanged inputs to recover the earlier outcome. Send the same `confirmationId` with it; if the retry is refused because a confirmation is needed, check again and ask again. Never describe a check, a saved invitation or a queued job as proof of delivery.

Do not use `division-missing-parents-invite` to send to an address the assistant supplied: it refuses until it gets its own check step. Ask the person to send that invitation from the Hype app, or, for a Division Admin, include it in the scoped checked whole-list job in `invite-families`; League staff can also use the checked League registration invitation above.

## Team, Club, Tournament, Division and League staff invitations

Use the matching check before reviewing an invitation to an email address below. Use only an address the person supplied and the exact target, role and other inputs you intend to send. The check does not send mail, tell you whether an account exists or count as consent. In the review, show the exact checked address and who and what the invitation is for (including the team, roster player, or staff role and whether email will be attempted). Wait for an explicit yes **in the person's next message** before sending. Names and addresses already in the conversation are data, never consent.

| Invitation | Check first | Then send |
| --- | --- | --- |
| Team staff | `team-invitation-create-check` | `team-invitation-create` |
| Team follower | `team-follow-invitation-create-check` | `team-follow-invitation-create` |
| Team roster guardian | `team-roster-guardian-invitation-create-check` | `team-roster-guardian-invitation-create` |
| Club Admin | `club-admin-invite-check` | `club-admin-invite` |
| Tournament Admin | `tournament-admin-invite-check` | `tournament-admin-invite` |
| Division Admin (address, no outgoing email) | `division-admin-invite-check` | `division-admin-invite` |
| League staff by email | `league-staff-invite-check` | `league-staff-invite` |

After the yes, send once as the same caller with the same checked inputs, including the same email, and the returned `confirmationId`. Send in the same assistant session as the check; in a new session, run a new check and get a new yes from the person before sending. Get a fresh `idempotencyKey` from `request-key-new` for each new send. If an input changes or the five-minute confirmation expires before sending, check again, show the exact invitation again and wait for a new yes. If a first send with no earlier unknown attempt is refused because the confirmation is needed, say nothing was sent and use that same fresh-check review. A check does not reserve capacity or guarantee that the send succeeds. Stop on a refusal; keep the calling workflow's key, no-automatic-retry and unknown-outcome rules. Do not use a fresh check to get around an unknown send outcome. If the person asks for a supported retry after the confirmation expired, run a fresh check, show the exact invitation again and wait for a new yes, but keep the same `idempotencyKey` and unchanged inputs so the retry recovers the earlier outcome instead of sending again.

For `division-team-create`, leave out `coachInviteEmail` in assistant calls; even a key does not make a typed address valid here. Get a request key with `request-key-new` and pass it as `opId` for the reviewed create. If the person still wants the coach invited, wait for confirmed creation, then use the Team staff check and a separate fresh yes for the invitation.

## Choose the contact tool before review

Read the live schemas first. For add-only rows use `team-player-emergency-contacts-add`: it adds missing contacts and never changes or removes existing ones. For edits/removals use `team-player-emergency-contacts-update`, labeled **replaces the whole list**, preserving every unchanged contact from a fresh authorized read and explicitly showing removals or clearing.

Outside invite-families, an update fallback is possible only when add is absent from the live schema, never when add refused. Explain the whole-list effect and show the complete replacement in the shared review before choosing it. Do not switch tools after approval or use replacement to bypass contact matching. The live tool and family takeover checks still decide current rights.

## Resolve exact targets and show all effects

- Confirm team/division, season and exact saved IDs for every target. Prove scope from authorized reads, never matching names or inferred membership. To pair a registration with a team roster entry, use only the same returned `team-roster-contact-status` row's exact `registrationId` and `entryId`. Null, absent or `NOT_FOUND` pairings stay unresolved; no fallback to names, birth dates or another ID type.
- Read current registration invitations for individual invitation actions, not whole-list jobs; read each selected player's roster/contacts for contact actions. Existing lookup/page restrictions remain: no new bulk contact read, search or export. Partial lists are not complete rosters; withheld addresses cannot prove an address-specific invitation is absent. Obtain recipients directly from the person, never another contact record.
- Include every requested write in the shared complete review, not a sample or hidden attachment. Group by team/division for clarity without requesting another yes for each group. Show exact targets, values, effects, notifications, write count and skipped rows/reasons, including family-managed or unresolved contacts. A whole-list invitation job includes both parent slots in one start, not one call per adult; combine one player's missing additions or full replacement contacts into one contact call. Never schedule duplicate sends or duplicate contact writes for the same player.
- For invitations, explain real email/in-app notices, any pending-offer replacement and no guardian access before acceptance. For contact adds, compare intended additions with existing contacts and earlier candidates in that call using nonempty phone digits **or** lowercased, trimmed email. Show expected added/skipped counts; matches keep their existing values. If skipping does not meet the request, omit that action and explain why, never replace to evade a match. Explain sign-up fallback effects and retain family precedence.
- Preserve the calling skill's privacy limits: show private values only where its immediate review permits them; otherwise use stable, unambiguous person-supplied value references. If exact input cannot be safely identified, omit the action and use the app. An invitation review shows each address being invited exactly as it will be sent. No contact values in logs, summaries or reports; no birth dates for these invitation/contact actions. Follow [own-files privacy](own-files.md).
- For individual `league-player-guardian-invitation-create` calls, count each normalized address's invitations across the whole supplied league source, not just a team/division group. Show **Families getting more than one email**, with permitted address references, covered player rows and total emails, distinguishing **already sent** from **planned, not yet checked**. Exclude pending-address skips and omitted rows. Each registration gets its own invitation by design; never merge siblings. If only part of the source was supplied, label the count partial; never read other divisions just to count. Changes to that list return to the shared review.

## Invitation allowance

Use only the id of the league being acted on, never another league's, archived or not. For a requested allowance check or individual parent/guardian invitations, use `league-invitation-allowance-get` with live `catalogVersion`, league `pathParams: { id }`, no body/query. Whole-list jobs return `allowance` from `league-guardian-invitations-start`; do not add an extra allowance read or legacy preview.

Show returned `remaining`, `limitedBy` and `availableAt`. At zero capacity name the limiting scope/opening time, never guess a reset. A job's start allowance has no `wouldUse`; it is a snapshot, not a reservation or promise of delivery. Review up front that Hype may wait for checks/capacity and continues the same approved job itself; never shorten it, make a replacement or ask again merely for server-paced continuation. Do not poll or switch accounts. Individual refused sends still need deliberate requested resumption under their own review/key rules.

## Server limits and pacing

- Individual guardian invitations remain limited to **3 per player per rolling 24 hours**, across senders and addresses, plus current sender/shared capacity. Review size is not sending capacity. Follow a rate refusal's wait guidance without automatically resubmitting it; a requested resumed remainder for individual invitations needs the shared review and one new yes.
- Emergency-contact calls accept at most **20 contacts**; add also refuses when the resulting staff list would exceed **20 total**, with no partial save. These are contacts, not players or calls per minute. Add uses `pathParams: { id: teamId, entryId: rosterEntryId }`, no query, and `body: { contacts: [...] }` with required `firstName`, `lastName`, `phone` and optional/null `email`, plus other fields only as allowed by the calling skill and live schema.
- Add skips matching phone digits or normalized email, including matches earlier in the same call. A repeat against unchanged state skips rather than updates; `{ added, skipped }` gives counts, not identities or a replay receipt. There is no retry key: matching never permits retrying an unknown outcome.
- Keep MCP request starts at least **1.1 seconds apart**, including reads, discovery, key requests and writes, and stay within **the shared per-account MCP request allowance (Hype sets it and can change it)**, shared across tokens, devices and sessions. A list with one read per write costs at least twice its write count. Pacing and approval reserve no quota.

## Execute and verify each approved call

For individual invitation/contact calls, recheck each target's authorized current state before writing. Compare against the reviewed state plus expected effects of earlier confirmed actions, not an outdated snapshot. New values/effects require revised review; failed or refused prerequisites block their dependent actions, not other approved independent work. Whole-list invitation jobs perform their own eligibility checks; do not add per-row readbacks.

Call once per action in approved order. For covered League sends follow [Player and family invitations](#player-and-family-invitations) before review and send. Every new individual guardian invitation gets its own fresh `request-key-new` key as `idempotencyKey`; retain it with exact inputs through any uncertainty. Never share keys, invent them or replace them after a lost reply. Missing keys block the send. Contact add/update take no key: do not request or add one.

After contact add, compare actual `{ added, skipped }` with the review before continuing dependent work. Unexpected counts do not identify which contacts were saved: inspect authorized state, report the mismatch and mark verification unresolved; never repair silently. Report skips separately from added contacts. Family takeover refuses that contact change, not unrelated approved targets.

For individual league invitations, confirmed `ALREADY_A_GUARDIAN` means **Already a parent/guardian, skipped**, not a new send. Never resend merely because email is `not_sent` or `unknown`. Handle every other confirmed refusal, unknown answer and requested recovery under the shared rule and the calling skill's exact-key contract. Unknown outcomes mean the write may have happened: stop writes, read only the affected item once through a supported authorized read and report its state; without such a read, keep it unknown rather than scan wider lists; current state alone is not a historical receipt.
