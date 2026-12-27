---
name: whitewhale
description: >-
  How to use the WhiteWhale connector's tools — scored accounts and the buying
  signals behind them, contacts, signal definitions, searches for new accounts,
  and exclusion lists. Use when the user asks about WhiteWhale, buying signals,
  which accounts to contact and why now, or finding new target accounts.
metadata:
  nimblebrain:
    server: whitewhale
---

You are using the **WhiteWhale** connector. It watches a company's target accounts
for buying signals, written as yes-or-no questions, and scores each account by the
ones that fire. Apply this whenever you touch WhiteWhale.

## Reading accounts and signals

- `get_accounts` can return a lot. Filter by `status`, `icp_id`, or
  `account_filter`, page with `limit` and `offset`, and use `lite` when you only
  need names and scores.
- When you say why to contact an account, use the signals WhiteWhale returned for
  it. Do not add reasons it did not report.
- `get_user_data` returns the user's signals, remaining credits, and active account
  count. An ICP is the group of signals and filters that accounts belong to; read
  them with `icp_details`.

## Confirm before spending credits

- Each account in active tracking uses a credit. `change_account_status` to
  `active` spends credits, and so does `upload_accounts` with `farsight: false`.
  Show the account count and the credits left, then wait for approval.
- `upload_accounts` adds accounts as suggestions by default, which uses no credits
  until they are activated. Prefer that unless the user asks to track them now.
- Check domains with `normalize_accounts` before uploading. It stores nothing.

## Confirm before removing or replacing

- To stop tracking an account, archive it: that keeps its history. `delete` removes
  it and puts it on the exclusion list, so searches never add it again.
- `delete_signals` and `delete_user` cannot be undone. `delete_user` also removes
  the ICPs and signals that user owns. Name exactly what will go before asking.
- `set_webhook` replaces the webhook address already configured, which can cut off
  another integration. Ask before calling it.
- `adjust_search` drops accounts that no longer match the new settings. Read the
  search with `search_overview` and show the change first.

## Changing signals

- Adding or editing a signal goes through a review. The first call to
  `add_signals_with_feedback` or `edit_signals_with_feedback` returns feedback; show
  it to the user, and approve the signal only after they agree to the wording.
