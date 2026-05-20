import pandas as pd


def validate_required_columns(df: pd.DataFrame, required_columns: list[str]) -> list[str]:
    return [col for col in required_columns if col not in df.columns]


def validate_dataframe_not_empty(df: pd.DataFrame) -> bool:
    return not df.empty


def convert_dataframe_types(df: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    errors: list[str] = []
    converted = df.copy()

    # date
    converted["date"] = pd.to_datetime(converted["date"], errors="coerce")
    if converted["date"].isna().any():
        errors.append("date 列に日付として解釈できない値があります。")

    # sales
    converted["sales"] = pd.to_numeric(converted["sales"], errors="coerce")
    if converted["sales"].isna().any():
        errors.append("sales 列に数値として解釈できない値があります。")

    # quantity
    converted["quantity"] = pd.to_numeric(converted["quantity"], errors="coerce")
    if converted["quantity"].isna().any():
        errors.append("quantity 列に数値として解釈できない値があります。")

    return converted, errors
