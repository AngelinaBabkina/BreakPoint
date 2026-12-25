"""Точные денежные расчёты для приложения BreakPoint."""
from decimal import Decimal, InvalidOperation, ROUND_CEILING

CENT = Decimal('0.01')
MAX_SQLITE_INT = 9_223_372_036_854_775_807


def to_kopecks(value: str) -> int:
    """Преобразует сумму в копейки, не округляя введённые доли копейки."""
    try:
        text = str(value).strip().replace(',', '.')
        amount = Decimal(text)
    except (InvalidOperation, ValueError, TypeError):
        raise ValueError('Введите корректную денежную сумму.') from None
    if not amount.is_finite():
        raise ValueError('Сумма должна быть конечным числом.')
    if amount < 0:
        raise ValueError('Значение не может быть отрицательным.')
    if amount != amount.quantize(CENT):
        raise ValueError('Допускается не более двух знаков после запятой.')
    kopecks = int(amount * 100)
    if kopecks > MAX_SQLITE_INT:
        raise ValueError('Сумма превышает допустимый диапазон хранения.')
    return kopecks


def money(kopecks: int) -> Decimal:
    return Decimal(kopecks) / Decimal(100)


def calculate(price_k: int, variable_k: int, fixed_k: int, quantity: int) -> dict:
    """Рассчитывает показатели одного продукта; деньги хранятся в копейках."""
    if any(not isinstance(x, int) or isinstance(x, bool) for x in (price_k, variable_k, fixed_k)):
        raise ValueError('Денежные значения должны быть целыми копейками.')
    if not isinstance(quantity, int) or isinstance(quantity, bool):
        raise ValueError('Объём продаж должен быть целым числом.')
    if any(x > MAX_SQLITE_INT for x in (price_k, variable_k, fixed_k, quantity)):
        raise ValueError('Значение превышает допустимый диапазон хранения.')
    if price_k <= 0:
        raise ValueError('Цена должна быть больше нуля.')
    if variable_k < 0 or fixed_k < 0 or quantity < 0:
        raise ValueError('Затраты и объём не могут быть отрицательными.')

    p, v, f = map(money, (price_k, variable_k, fixed_k))
    q = Decimal(quantity)
    margin = p - v
    revenue = p * q
    profit = margin * q - f

    if margin > 0:
        exact = f / margin
        whole = int(exact.to_integral_value(rounding=ROUND_CEILING))
        break_even_revenue = p * exact
        safety = revenue - break_even_revenue
        safety_pct = safety / revenue * 100 if revenue > 0 else None
        status = 'zero_fixed' if f == 0 else 'finite'
    elif margin == 0 and f == 0:
        exact = whole = break_even_revenue = safety = safety_pct = None
        status = 'always_zero'
    else:
        exact = whole = break_even_revenue = safety = safety_pct = None
        status = 'no_finite'

    return {
        'margin': margin, 'revenue': revenue, 'profit': profit,
        'break_even_exact': exact, 'break_even_units': whole,
        'break_even_revenue': break_even_revenue,
        'safety': safety, 'safety_pct': safety_pct, 'status': status,
    }


def fmt(value):
    if value is None:
        return '—'
    return f'{value:,.2f}'.replace(',', ' ').replace('.', ',') + ' ₽'
