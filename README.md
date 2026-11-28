# 💼 freelancer-skills

**Freelancer skills for Claude.** Five ready-made skills that make Claude write and think like an
experienced freelancer: proposals that get replies, quotes that don't lose money, scopes that stop
scope creep, client updates that build trust, and the hard messages everyone puts off.

> Ask Claude for "a proposal for this Upwork job" and, without skills, you get "Dear Hiring
> Manager, I am the perfect fit". With freelancer-skills it opens with the client's problem, uses
> only your real experience, follows the job post's instructions and ends with a question the
> client wants to answer.

[![Tests](https://github.com/mubasher1111/freelancer-skills/actions/workflows/test.yml/badge.svg)](https://github.com/mubasher1111/freelancer-skills/actions/workflows/test.yml)
![License](https://img.shields.io/badge/license-MIT-blue)
![Claude Code plugin](https://img.shields.io/badge/Claude%20Code-plugin-D97757)

📖 **[Full guide](https://zexcart.site/freelancer-skills/)**

---

## The skills

| Skill | Ask Claude something like | What you get |
|---|---|---|
| `write-proposal` | "Write a proposal for this job: [paste]" / "Fix my proposal" | A short proposal: their problem in the first line, your most relevant real project, a plan for this job, one smart question. Never invents experience. |
| `price-quote` | "How much should I charge for this?" / "What do I get after Upwork fees?" | Tasks and hours with a buffer, client price, Upwork or Fiverr fee, what you receive (also in PKR), effective hourly rate and milestones. Every number from a tested script. |
| `project-scope` | "Turn this chat with the client into a scope" | Deliverables, what's **not** included, assumptions, client responsibilities, milestones, revisions, acceptance and how changes are handled. |
| `client-update` | "Write this week's update from my notes / git log" | Done, next, **what I need from you by when**, risks. 30 seconds for the client to read. |
| `client-messages` | "Client hasn't paid for 10 days" / "They keep adding features" | Follow-ups, 3-step payment reminders, scope-creep replies, apologies, review requests, rate increases, saying no. English or Roman Urdu. |

### Your profile, once

Fill in [`profile-template.md`](plugins/freelancer-skills/skills/write-proposal/profile-template.md)
and save it as `FREELANCER.md` in the folder where you work with Claude (or add it to a Claude
Project). The skills use it for your experience, proof, rates and tone, and they never make up
clients, numbers or reviews that aren't in it. No profile? Claude asks for what it needs and can
create the file for you.

## Install

### Claude Code

```text
/plugin marketplace add mubasher1111/freelancer-skills
/plugin install freelancer-skills@zexcart-freelancer
```

Then just ask, or call a skill directly, for example `/freelancer-skills:write-proposal`.

### Claude.ai and Claude Desktop

Download a skill's `.zip` from the [latest release](https://github.com/mubasher1111/freelancer-skills/releases/latest),
then go to **Settings → Capabilities → Skills → Upload skill**. Upload one zip per skill.
(Skills need code execution to be turned on in Settings → Capabilities.)

`price-quote` runs a small Python script (standard library only, nothing to install). The other
four skills are instructions and templates only.

## Example: what should I charge?

> "Quote this Shopify job: setup 6h, product pages 10h, testing 6h, 15% buffer, plus a $180
> theme I'll buy for the client. My rate is $25, Upwork shows a 10% fee, 50% upfront. Dollar is
> 280 rupees."

```text
| Item                  | Hours | Amount     |
|-----------------------|------:|-----------:|
| Store setup           |   6.9 | USD 172.50 |
| Product page design   |  11.5 | USD 287.50 |
| Testing and revisions |   6.9 | USD 172.50 |
| Premium theme         |  cost | USD 180    |
| Total to client       |  25.3 | USD 815    |

- Platform fee (upwork, 10%): USD 81.50
- You receive: USD 733.50 (about PKR 205,380)
- After paying the costs (USD 180): USD 553.50 (about PKR 154,980)
- Effective rate after fees and costs: USD 21.88/hour
- Payment schedule: USD 407.50 (50%), USD 407.50 (50%)
```

Claude then writes the client-facing quote (deliverables, price, timeline, milestones, what's not
included, validity) and keeps the fee and take-home in a separate note for you.

## Platform fees

Fiverr keeps 20% of each order. Upwork's freelancer fee is variable per contract (0-15%) and is
shown on the proposal or offer screen, so the skill asks you for it; if you don't give it, it
assumes 10% and says so. Bank and withdrawal charges are not included. Check your platform's
current fees before relying on any figure.

## Development

```bash
git clone https://github.com/mubasher1111/freelancer-skills.git
cd freelancer-skills
python -m unittest discover -s tests -v   # quote maths + skill structure
python tools/zip_skills.py                # dist/<skill>.zip for Claude.ai
```

## License

[MIT](LICENSE). Made by [ZexCart](https://zexcart.site). More free tools:
[zexcart.site/dev-tools](https://zexcart.site/dev-tools/). Need help with a project?
[Get in touch](https://zexcart.site/contact/).

If it helps you win work, please ⭐ **star the repo**.
