"""Price a freelance project: tasks x rate + buffer, platform fee, what you actually receive,
local-currency value and a payment schedule. Standard library only.

Examples:
    python quote.py --rate 25 --task "Setup and design:12" --task "Build checkout:20" \
        --cost "Domain + hosting:60" --buffer 15 --platform upwork --fee 10 --fx 280 --local PKR

    python quote.py --target-net 500 --platform fiverr     # what to charge so you receive 500

Prints JSON (default) or a Markdown summary with --md.
"""
import argparse
import json
import math
import sys
from decimal import ROUND_HALF_UP, Decimal

# Platform fees taken from the FREELANCER's side, in percent. Upwork's fee is variable per
# contract (0-15% since 2025) and shown on the proposal/offer screen, so pass --fee for Upwork.
PLATFORM_FEES = {"direct": Decimal("0"), "fiverr": Decimal("20"), "upwork": None}
UPWORK_DEFAULT_FEE = Decimal("10")

CENT = Decimal("0.01")


def money(x):
    return Decimal(x).quantize(CENT, rounding=ROUND_HALF_UP)


def round_up(amount, step):
    """Round a client price UP to a tidy step (e.g. 5 -> 1,237.50 becomes 1,240)."""
    if step <= 0:
        return money(amount)
    return money(Decimal(math.ceil(amount / step)) * step)


def parse_pair(text, kind):
    if ":" not in text:
        raise ValueError(f'{kind} "{text}" must look like "Name:number"')
    name, _, value = text.rpartition(":")
    name = name.strip()
    try:
        number = Decimal(value.strip().replace(",", ""))
    except Exception:
        raise ValueError(f'{kind} "{text}": "{value.strip()}" is not a number') from None
    if not name or number < 0:
        raise ValueError(f'{kind} "{text}" needs a name and a non-negative number')
    return name, number


def parse_split(text):
    try:
        parts = [Decimal(p.strip()) for p in text.split(",") if p.strip()]
    except Exception:
        raise ValueError(f'--split "{text}" must be percentages like "50,50"') from None
    if not parts or any(p <= 0 for p in parts) or sum(parts) != 100:
        raise ValueError(f'--split "{text}" must be positive percentages adding up to 100')
    return parts


def build_quote(*, tasks=(), fixed=(), costs=(), rate=None, buffer=Decimal("0"), platform="direct", fee=None,
                round_to=Decimal("0"), split=(Decimal("100"),), fx=None, local=None, currency="USD",
                target_net=None):
    if platform not in PLATFORM_FEES:
        raise ValueError(f"platform must be one of {', '.join(PLATFORM_FEES)}")
    notes = []
    if fee is None:
        fee = PLATFORM_FEES[platform]
        if fee is None:  # upwork
            fee = UPWORK_DEFAULT_FEE
            notes.append("Upwork's fee varies by contract (0-15%). 10% was assumed: pass --fee with the "
                         "percentage shown on your proposal or offer screen.")
    if not (Decimal("0") <= fee < Decimal("100")):
        raise ValueError("fee must be between 0 and 100 (percent)")
    if buffer < 0:
        raise ValueError("buffer cannot be negative")

    hours = sum((h for _, h in tasks), Decimal("0"))
    if tasks and rate is None:
        raise ValueError("--rate is required when you list hourly tasks")
    if target_net is None and not tasks and not fixed and not costs:
        raise ValueError("Give at least one --task, --fixed or --cost item, or use --target-net")

    factor = 1 + buffer / 100
    lines = []
    for name, h in tasks:
        lines.append({"item": name, "hours": float(h), "billable_hours": float(money(h * factor)),
                      "amount": float(money(h * factor * rate))})
    for name, amount in fixed:
        lines.append({"item": name, "hours": None, "billable_hours": None, "amount": float(money(amount))})
    for name, amount in costs:
        lines.append({"item": name, "hours": None, "billable_hours": None, "amount": float(money(amount)),
                      "pass_through": True})
    cost_total = money(sum((c for _, c in costs), Decimal("0")))

    billable_hours = money(hours * factor)
    subtotal = money(sum((Decimal(str(line["amount"])) for line in lines), Decimal("0")))
    keep = 1 - fee / 100
    if target_net is not None:
        # Price the client must pay so that, after the platform fee, you receive target_net.
        subtotal = money(Decimal(target_net) / keep) if not lines else subtotal
        price = round_up(max(subtotal, Decimal(target_net) / keep), round_to)
    else:
        price = round_up(subtotal, round_to)

    fee_amount = money(price * fee / 100)
    net = money(price - fee_amount)
    keep_after_costs = money(net - cost_total)
    # Only meaningful when all paid work is hourly: fixed-price work would inflate it.
    effective = money(keep_after_costs / billable_hours) if billable_hours > 0 and not fixed else None

    schedule, paid = [], Decimal("0")
    for i, pct in enumerate(split):
        amount = money(price * pct / 100) if i < len(split) - 1 else money(price - paid)
        paid += amount
        schedule.append({"payment": i + 1, "percent": float(pct), "amount": float(amount)})

    result = {
        "currency": currency,
        "lines": lines,
        "hours": float(hours),
        "buffer_percent": float(buffer),
        "billable_hours": float(billable_hours),
        "rate": float(rate) if rate is not None else None,
        "subtotal": float(subtotal),
        "price_to_client": float(price),
        "platform": platform,
        "platform_fee_percent": float(fee),
        "platform_fee": float(fee_amount),
        "you_receive": float(net),
        "pass_through_costs": float(cost_total),
        "you_keep_after_costs": float(keep_after_costs),
        "effective_hourly": float(effective) if effective is not None else None,
        "payment_schedule": schedule,
        "notes": notes,
    }
    if fx is not None:
        if fx <= 0:
            raise ValueError("--fx must be positive")
        result["local"] = {"currency": local or "local", "rate": float(fx),
                           "you_receive": float(money(net * fx)),
                           "you_keep_after_costs": float(money(keep_after_costs * fx))}
        result["notes"].append("Local amount is before bank/withdrawal charges and uses the rate you gave.")
    if target_net is not None:
        result["target_net"] = float(money(Decimal(target_net)))
    return result


def fmt(x, cur):
    return f"{cur} {x:,.2f}".replace(".00", "")


def to_markdown(q):
    cur = q["currency"]
    out = ["| Item | Hours | Amount |", "|---|---:|---:|"]
    for line in q["lines"]:
        hrs = (f'{line["billable_hours"]:g}' if line["billable_hours"] is not None
               else "cost" if line.get("pass_through") else "fixed")
        out.append(f'| {line["item"]} | {hrs} | {fmt(line["amount"], cur)} |')
    out.append(f'| **Total to client** | {q["billable_hours"]:g} | **{fmt(q["price_to_client"], cur)}** |')
    out.append("")
    local = q.get("local")
    out.append(f'- Platform fee ({q["platform"]}, {q["platform_fee_percent"]:g}%): {fmt(q["platform_fee"], cur)}')
    out.append(f'- You receive: **{fmt(q["you_receive"], cur)}**' +
               (f' (about {local["currency"]} {local["you_receive"]:,.0f})' if local else ""))
    if q["pass_through_costs"]:
        out.append(f'- After paying the costs ({fmt(q["pass_through_costs"], cur)}): **{fmt(q["you_keep_after_costs"], cur)}**' +
                   (f' (about {local["currency"]} {local["you_keep_after_costs"]:,.0f})' if local else ""))
    if q["effective_hourly"] is not None:
        out.append(f'- Effective rate after fees and costs: {fmt(q["effective_hourly"], cur)}/hour')
    out.append("- Payment schedule: " + ", ".join(
        f'{fmt(p["amount"], cur)} ({p["percent"]:g}%)' for p in q["payment_schedule"]))
    for n in q["notes"]:
        out.append(f"\n> {n}")
    return "\n".join(out)


def main(argv=None):
    p = argparse.ArgumentParser(description="Price a freelance project.")
    p.add_argument("--task", action="append", default=[], help='Hourly task as "Name:hours" (repeatable)')
    p.add_argument("--fixed", action="append", default=[], help='Fixed-price work item as "Name:amount" (repeatable)')
    p.add_argument("--cost", action="append", default=[], help='Expense you pay and pass on, as "Name:amount" (repeatable)')
    p.add_argument("--rate", type=Decimal, help="Your hourly rate")
    p.add_argument("--buffer", type=Decimal, default=Decimal("0"), help="Extra %% on hours for unknowns (e.g. 15)")
    p.add_argument("--platform", default="direct", choices=sorted(PLATFORM_FEES))
    p.add_argument("--fee", type=Decimal, help="Platform fee %% (overrides the platform default)")
    p.add_argument("--round", dest="round_to", type=Decimal, default=Decimal("0"), help="Round the price up to this step, e.g. 5 or 50")
    p.add_argument("--split", default="100", help='Payment schedule in %%, e.g. "50,50" or "30,40,30"')
    p.add_argument("--currency", default="USD")
    p.add_argument("--fx", type=Decimal, help="Local currency per 1 unit of --currency, e.g. 280")
    p.add_argument("--local", help="Local currency code, e.g. PKR")
    p.add_argument("--target-net", type=Decimal, help="Amount you want to receive after fees")
    p.add_argument("--md", action="store_true", help="Print a Markdown summary instead of JSON")
    a = p.parse_args(argv)
    try:
        q = build_quote(
            tasks=[parse_pair(t, "--task") for t in a.task],
            fixed=[parse_pair(f, "--fixed") for f in a.fixed],
            costs=[parse_pair(c, "--cost") for c in a.cost],
            rate=a.rate, buffer=a.buffer, platform=a.platform, fee=a.fee, round_to=a.round_to,
            split=parse_split(a.split), fx=a.fx, local=a.local, currency=a.currency, target_net=a.target_net,
        )
    except ValueError as e:
        print(json.dumps({"error": str(e)}), file=sys.stderr)
        return 2
    print(to_markdown(q) if a.md else json.dumps(q, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
