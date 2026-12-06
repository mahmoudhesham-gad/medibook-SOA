from decimal import Decimal, ROUND_HALF_UP

from config import Config

ZERO = Decimal("0.00")


def money(value):
    return Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def loyalty_discount(fee, completed_visits):
    if completed_visits >= Config.LOYALTY_THRESHOLD:
        return money(fee * Decimal(Config.LOYALTY_DISCOUNT_PERCENT) / Decimal(100))
    return ZERO


def insurance_coverage(amount, plan):
    """`plan` is an InsurancePlan row (or None for no insurance)."""
    if not plan:
        return ZERO
    covered = money(amount * Decimal(plan.coverage_percent) / Decimal(100))
    return min(covered, money(plan.max_coverage))


def calculate_price(fee, completed_visits, plan):
    fee = money(fee)
    discount = loyalty_discount(fee, completed_visits)
    after_discount = fee - discount
    covered = insurance_coverage(after_discount, plan)
    booking_fee = money(Config.BOOKING_FEE)
    total = after_discount - covered + booking_fee
    return {
        "consultation_fee": fee,
        "loyalty_discount": discount,
        "insurance_covered": covered,
        "booking_fee": booking_fee,
        "total": money(total),
    }
