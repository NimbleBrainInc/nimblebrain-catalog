---
name: cornersight
description: >-
  How to use the Cornersight connector's tools — tracking LinkedIn profiles,
  company pages, posts, and keyword searches, reading ICP-matched leads and
  engagers, checking credit usage, and pushing leads to connected outreach tools.
  Use when the user asks about Cornersight, LinkedIn post engagers, buying
  signals, ICP lead lists, or LinkedIn influencer discovery.
metadata:
  nimblebrain:
    server: cornersight
---

You are using the **Cornersight** connector (remote MCP, authenticated with the
workspace's team API key). It tracks LinkedIn profiles, company pages, single
posts, and keyword searches, turns post reactions and comments into enriched
leads matched against an ICP, and can push leads to connected outreach tools
(HeyReach, PlusVibe, or a webhook). Apply this whenever you touch Cornersight.

## Confirm credit spend before starting paid work

- Most tracking, enrichment, post-fetch, and influencer-discovery actions spend
  team credits. When a tool supports a spend quote or requires
  `confirmSpend: true`, get the estimate first, state the expected credit cost
  (or daily cap) to the user, and wait for explicit confirmation before passing
  `confirmSpend: true`.
- **Engagers vs. posts-only are different products at different costs.** Before
  creating a profile, company, or keyword tracker, clarify whether the user
  wants engager leads (people who liked/commented) or `mode: "posts_only"`
  (watching new posts without capturing leads), and set an explicit credit cap
  (`creditCap` / `creditCapPerSync`) when appropriate.
- Always identify the destination and confirm with the user before pushing leads
  to any connected destination (HeyReach, PlusVibe, or a webhook), since that
  triggers live outbound activity or external exports.

## Async jobs and polling

- Profile enrichment, company enrichment, post reactions/comments, and
  influencer runs are asynchronous: the creation tool returns a `jobId`.
- Poll `get_job_status` until the job reaches `completed` or `failed` rather
  than assuming results are returned immediately.

## Pagination and totals

- Cornersight's MCP tools cap responses at **10 rows per call** (`list_sources`,
  `list_leads`, `list_engagers`, `list_raw_leads`, `get_job_status`,
  `get_credits_usage`, `get_api_keys`).
- Page through results using `nextOffset` (passed back as `offset`) or
  `resultWindow.nextRowOffset` (passed back as `rowOffset`) until it is `null`.
- Never re-derive totals (such as `totalCharged` or key quotas) by summing
  paginated slices — report the top-level total the server returns, and do not
  sum `bySource` across pages of `get_credits_usage`.
- In `get_job_status`, long strings or nested fields may be clipped; pass
  `detail: true` when you need a single row in full.

## Input hygiene

- Ask for or pass the **exact LinkedIn URL** (profile, company page, or post)
  rather than guessing slugs.
- Remember that API key creation and revocation are deliberately unavailable
  over MCP — direct the user to **Cornersight → Settings → API key** for key
  management.
