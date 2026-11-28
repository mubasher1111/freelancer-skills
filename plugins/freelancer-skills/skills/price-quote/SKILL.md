---
name: price-quote
description: Price a freelance project and write the quotation - break the work into tasks, estimate hours, add a buffer for unknowns, then calculate the client price, Upwork or Fiverr fee, what the freelancer actually receives (also in PKR or another local currency), effective hourly rate and a milestone payment schedule, using a tested script for every number. Use when the user asks how much to charge, wants a quote, estimate, budget or milestones, or asks what they'll receive after platform fees.
---

# Price a project and write the quote

Never do the money maths in your head. Every number comes from `scripts/quote.py`
(Python standard library, no installs).

## 1. Understand the job

Get the scope from the user, the job post or a `project-scope` document. Look for
`FREELANCER.md` in the working folder for their hourly rate, minimum project and payment
terms. If the rate is unknown, ask for it. Don't guess a rate for them. You may say what
the job post's budget implies per hour.

## 2. Break it into tasks and estimate hours

- 4-10 tasks, each a deliverable the client understands ("Product page design", not "CSS").
- Include the work people forget: setup, communication and calls, testing, revisions,
  deployment and handover.
- Suggest a buffer for unknowns: 10% for well-defined work, 20-30% when the client's setup,
  content or requirements are unclear. Explain why.
- Fixed-price pieces of the freelancer's own work (e.g. "Logo pack") are `--fixed` items.
- Expenses the freelancer pays and passes on to the client (domain, hosting, premium theme or
  plugin, stock images) are `--cost` items. The script subtracts them from what the freelancer
  keeps, so the effective hourly rate is honest.

Show the task list with hours and ask the user to adjust it before the final quote, unless
they asked for a quick estimate.

## 3. Run the calculator

From this skill's folder:

```bash
python scripts/quote.py --rate 25 --task "Store setup:6" --task "Product page design:10" \
  --task "Testing and revisions:6" --cost "Premium theme:180" --buffer 15 \
  --platform upwork --fee 10 --split "50,50" --round 5 --fx 280 --local PKR --md
```

- `--task "Name:hours"`, `--fixed "Name:amount"`, `--cost "Name:amount"`: repeat as needed. Names may contain colons;
  the number after the last colon is used.
- `--platform direct|upwork|fiverr`. Fiverr keeps 20%. **Upwork's fee is variable per contract
  (0-15%) and is shown on the proposal or offer screen:** ask the user for it and pass `--fee`.
  Without `--fee`, 10% is assumed and the output says so.
- `--split "30,40,30"` for milestones (must add up to 100), `--round 5` rounds the price up.
- `--fx 280 --local PKR` shows what they receive in local currency, at the rate they give
  (ask for today's rate; don't guess it). Bank and withdrawal charges are not included.
- `--target-net 500` answers "what should I charge so I receive 500 after fees?"
- Without `--md` it prints JSON. Use it when you need the numbers for a document.

## 4. Write the quote for the client

Use the calculator's numbers exactly. A good quote has:

1. One line on the goal of the project.
2. The deliverables (task names, not hours, unless the client is hiring hourly).
3. Price and what it includes, including the number of revision rounds.
4. Timeline, as working days from the start.
5. Payment schedule (the milestones from `--split`), and when each is due.
6. What is **not** included, and that extra work is quoted separately.
7. How long the quote is valid (e.g. 14 days).

Never show the platform fee, buffer or "you receive" to the client. Those are for the
freelancer. Give the freelancer a separate short note with the fee, what they receive, what they keep
after costs (and in PKR if given) and the effective hourly rate, and flag it if that rate is below their normal rate.

## Pricing advice to give when relevant

- A price that only works if nothing goes wrong is too low. Keep the buffer.
- Fixed price suits a clear scope; hourly suits ongoing or unclear work.
- For new clients, ask for a deposit (30-50%) or the first milestone funded before starting.
- Offer options (Basic / Standard / Premium) when the budget is unclear. Run the script once
  per option.
