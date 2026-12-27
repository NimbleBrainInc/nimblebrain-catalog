---
name: heyreach
description: >-
  How to use the HeyReach connector's tools — LinkedIn outreach campaigns, leads
  and lists, the lead database, inbox conversations, sender accounts, and stats.
  Use when the user asks about HeyReach, LinkedIn outreach campaigns, replies to
  LinkedIn messages, or building a LinkedIn lead list.
metadata:
  nimblebrain:
    server: heyreach
---

You are using the **HeyReach** connector, authenticated with a HeyReach MCP key. It
runs LinkedIn outreach from the user's own LinkedIn sender accounts, so some of its
tools contact real people. Apply this whenever you touch HeyReach.

## Start with the workspace

- Every tool except `list_workspaces` takes a `workspaceId`. Call `list_workspaces`
  first to get it.
- The key reaches only the HeyReach workspace it was generated in. If the user asks
  about another one, say so: it needs that workspace's own key, from
  **HeyReach → Integrations → MCP**.

## Confirm before anything reaches LinkedIn

- `send_message`, `start_campaign`, and `resume_campaign` contact people from the
  user's LinkedIn accounts and cannot be taken back. Show the exact message, or the
  campaign with its senders and lead count, and wait for a clear yes.
- Adding leads to a campaign that is already running can contact them too. Check the
  campaign's status with `get_campaign` first and say so when you ask.

## Read before you overwrite

- `update_campaign_sequence_v2`, `update_campaign_settings`,
  `update_campaign_schedule`, `update_campaign_accounts`, and `replace_tags`
  overwrite what is there. Read the current state, show what will change, then ask.
  To keep a lead's existing tags, use `add_tags_to_lead`.
- Prefer the `_v2` tools. The first versions of the sequence tools leave out
  voice-note steps, so reading a sequence with `get_campaign_sequence` and writing
  it back can lose them.

## Finding and saving leads

- `find_leads` is free. Take seniority, industry, and company size values from
  `get_find_leads_filter_options` rather than guessing them.
- `save_found_leads` draws on a monthly pool shared by the whole account, then on
  paid credits. Check `get_find_leads_limits`, tell the user how many leads and any
  credits it will use, and wait for approval.
- Saving runs in the background: follow it with `get_find_leads_import`. If a
  `save_found_leads` call returns no result, check the import before calling it
  again, because a second call starts a second save.
