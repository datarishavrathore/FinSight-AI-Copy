from decimal import Decimal, InvalidOperation
def calculate(operation, numerator, denominator):
    try:
        a,b=Decimal(str(numerator)),Decimal(str(denominator))
        if not a.is_finite() or not b.is_finite() or b==0:
            raise ValueError("Finite values and nonzero denominator required")
        if operation=="growth_pct":
            if b<=0:
                raise ValueError("Growth requires positive prior period")
            return str(((a-b)/b*100).quantize(Decimal("0.01")))
        if operation=="margin_pct":
            return str((a/b*100).quantize(Decimal("0.01")))
        if operation=="ratio":
            return str((a/b).quantize(Decimal("0.0001")))
        raise ValueError("Unsupported operation")
    except InvalidOperation as exc:
        raise ValueError("Invalid numeric inputs") from exc
