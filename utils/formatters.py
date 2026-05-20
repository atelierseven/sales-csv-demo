def format_currency(value) -> str:
    try:
        return f"{int(round(value)):,}円"
    except Exception:
        return "-"


def format_number(value) -> str:
    try:
        if isinstance(value, float):
            return f"{value:,.2f}"
        return f"{int(value):,}"
    except Exception:
        return "-"


def format_date(value) -> str:
    try:
        return str(value)[:10]
    except Exception:
        return "-"


def format_date_range(start_date, end_date) -> str:
    return f"{format_date(start_date)} 〜 {format_date(end_date)}"
