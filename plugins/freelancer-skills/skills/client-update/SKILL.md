---
name: client-update
description: Turn a freelancer's rough notes, task list, git commits or time log into a short, professional client progress update or weekly report - what got done, what's next, blockers, and decisions or items needed from the client - that builds trust and prevents surprises. Use when the user asks for a status update, progress report, weekly or end-of-day update, milestone delivery message or handover note for a client.
---

# Write a client progress update

Clients who hear from you regularly don't worry, don't micromanage, and come back with more work.
A good update takes the client 30 seconds to read and tells them exactly what they need to do.

## 1. Collect the raw material

Use whatever the user gives: bullet notes, a to-do list, `git log` output, a time-tracking
export, messages. If they're working in a git repo and ask for an update on "this week", you
may read `git log --since="1 week ago" --oneline` yourself. Ask for the reporting period if it
isn't obvious.

## 2. Translate, don't copy

- Turn technical work into client outcomes: "Fixed checkout bug on mobile Safari" →
  "Customers on iPhone can now complete checkout". Keep a technical detail only if the client
  is technical.
- Group small tasks; don't list 20 commits.
- Be honest about delays: say what slipped, why in one line, and the new date. Never hide a
  problem until the deadline.
- Never invent progress, percentages or dates that the user didn't give.

## 3. Structure

**Subject / first line:** project name + period + overall status in a few words
(e.g. "Store redesign, week 2: on track").

1. **Done** - 3-6 bullets, outcomes first, links to preview or staging where available.
2. **Next** - what happens before the next update, with dates.
3. **Need from you** - each item bold, with a date ("**Please send the product photos by
   Thursday** so the shop page stays on schedule"). If nothing is needed, say "Nothing needed
   from you this week."
4. **Risks or blockers** - only if there are any.
5. Optional: hours used vs estimate, or milestone status, if the user tracks it.

Keep it under 200 words for weekly updates, under 80 for daily or chat updates. Match the
channel: email with a subject line; Upwork, Slack or WhatsApp as short paragraphs without
headings.

## Milestone delivery / handover

For a delivery message add: what's delivered and where to find it, how to check it (2-3 steps),
what you need (approval, release of the milestone payment), and what happens next. For a final
handover, list logins and access transferred, documentation, any support period, and a polite
request for a review (see the `client-messages` skill).
