# Feed tool reference

Discover full installed names and inspect live descriptions and input schemas first. The expected names are `mcp__plugin_hype_hype__<operation-id>`; the live tool list wins. These operation IDs do not grant access.

## Operations used by this skill

Current envelope: `catalogVersion: 1`, plus only the listed `pathParams`, `query` and/or `body`. Omit absent sections rather than sending null. Use exact authorized saved IDs or a trustworthy known target; generate UUID operation keys only for genuinely new approved writes, never saved-record IDs. Retain operation keys and the prepared input for person-requested recovery, not automatic replay. Do not supply a caller identity, credentials, headers or extra fields. Keep schema field names and operation keys internal; explain results in plain words as in [the workflow](../SKILL.md).

| Operation ID | Inputs besides catalogVersion | Result and meaning |
| --- | --- | --- |
| `feed-eligible-teams-list` | `query: {}` | `teams: [{ teamId, label }]`, `complete: true`; if the team list is refused or missing, stop |
| `feed-posts-list` | `body: { scope: "mine" }` for All or `{ scope: "team:<teamId>" }`; optional `limit`, `after`, `kind` | `posts`, `nextCursor`; one page, default limit 20, maximum 100. Kind may be `announcement` or `event_notice`; omit it for All, including welcome posts and moments. Never send `search`: search is not enabled |
| `feed-post-read` | `pathParams: { id: postId }` | `post`; currently authorized exact post, not a seen/read mark |
| `feed-post-comments-list` | `pathParams: { id: postId }`, `query: {}` or `{ limit, after }` | `comments`, `nextCursor`; root comments oldest first, default 20, maximum 50. Cursor is bound to caller, post and limit; even an empty page can continue |
| `feed-post-comment-create` | `pathParams: { id: postId }`, `body: { operationId, text }` | `{ status: "confirmed", commentId }` or `{ status: "unavailable" }`; only confirmed plus ID confirms publication. Exact approved text, nonblank, within live limits |
| `feed-announcement-delete` | `pathParams: { id: postId }` | Only `{ removed: true }` confirms local removal of the announcement and its comments; no Undo or external-storage removal promise |
| `feed-comment-delete` | `pathParams: { id: commentId }` | Only `{ removed: true }` confirms local removal of one root comment; confirm whose comment, current rights apply, no Undo |
| `feed-post-hype` | `pathParams: { id: postId }`, `body: { operationId }` | `total`, `mine`, `operationId`; one-way Hype with no Undo. A replay returns its saved receipt, not current counts |
| `feed-announcement-audience-options-list` | `query: {}` | `origins: [{ origin: { type, id }, label, recipientRoles, targets: [{ type, id, label, parent? }] }]`; current permitted choices, not later authority |
| `feed-announcement-reach-read` | `body: { origin, targets, recipientRoles }` | `{ count }`; current audience-size snapshot only. Consumes reach allowance, not a reservation or delivery promise |
| `feed-announcement-intent-create` | `body: { opId, origin, targets, recipientRoles, text, commentsEnabled }` | `intentId`, `state` (`pending` or `cancelled`), `undoUntil`, `commentsEnabled`, `execution`. For a pending announcement, `queued` means lined up to go out after the 10-second Undo window unless held or refused; `unavailable` means saved but not lined up to go out. Neither proves phone delivery |
| `feed-author-notices-read` | `query: {}` for the first page, `query: { cursor }` for a later page, or `query: { opId }` for one own send; never both cursor and opId | List: `notices: [{ intentId, opId, createdAt, reason, inputAvailable }]`, `nextCursor`; one page of the person's own announcements that did not go out. Lookup: one own send with `outcome`, `reason`, `definitelyNotPublished` (a compatibility value, not proof of publication) and, when `inputAvailable` is true, the retained `input`. Missing or another person's send returns not found |
| `feed-author-notice-acknowledge` | `pathParams: { id: intentId }` | `intentId`, `acknowledgedAt`, `inputAvailable: false`. Got it for one own eligible notice; sends nothing and removes access to the retained text. Only on the person's explicit request in the shared review |
| `feed-announcement-send-again` | `pathParams: { id: intentId }`, `body: { opId }` with a new key from `request-key-new` | The announcement receipt shape. A replacement was recorded, not delivered; it closes the original notice. Only after a fresh complete review and next-message yes. A refusal, including an unconfirmed original, is not permission to write a new announcement |
| `feed-announcement-intent-cancel` | `pathParams: { id: intentId }` | Same receipt shape; only `state: "cancelled"` confirms Undo. Cancel the exact just-saved own announcement immediately on the person's “Undo”; no extra confirmation. Original 10-second window; a requested replay of successful cancellation needs a fresh complete review and next-message yes, with unchanged original inputs |

`origin` and each target are `{ type: "team" | "division" | "league", id }`, selected from the returned options for that origin. There must be 1–50 targets and 1–4 recipient roles, only as offered: `staff`, `parents_guardians`, `fans`, `league_staff`. Display these as Staff, parents/guardians, fans and league staff without inventing access. Preserve exact IDs and types. The API normalizes duplicate targets and roles; never use that as permission to broaden the approved audience. Comments setting is optional at the API boundary, but this workflow resolves and sends it explicitly for an unambiguous review.

For Feed lists, keep `scope`, `kind` and `limit` unchanged while using returned `nextCursor` as `after`. Start again without the old cursor when filters change. Cursors are opaque; do not decode or manufacture them. Reads are bounded, not full-history exports. Do not automatically fetch the next page, retry or refresh.

## Outside this workflow

Use [catch-up](../../catch-up/SKILL.md) for notification reading/read-state or [notification-settings](../../notification-settings/SKILL.md) for notification choices; a plain request selects the skill, with no typed command needed.

For pins (listing or dismissal) and seen counts, do this in the app. These remain outside this skill even when a tool exists. Comments are one level only. Hype makes moments itself; people cannot create or withdraw them. Use only the listed notice tools for an announcement's status and Send again; do not invent others. Use [messaging](../../messaging/SKILL.md) for chat reads, approved text sends and one-photo Team/Staff sends as current team staff; other chat photos stay in the app. Never substitute a Feed announcement for a chat message.
