import pandas as pd


def calculate_basic_stats(df: pd.DataFrame) -> dict:
    return {
        "record_count": len(df),
        "total_sales": df["sales"].sum(),
        "average_sales": df["sales"].mean(),
        "total_quantity": df["quantity"].sum(),
        "average_quantity": df["quantity"].mean(),
        "start_date": df["date"].min(),
        "end_date": df["date"].max(),
        "product_count": df["product"].nunique(),
        "store_count": df["store"].nunique(),
    }


def summarize_by_product(df: pd.DataFrame) -> pd.DataFrame:
    result = (
        df.groupby("product", as_index=False)[["sales", "quantity"]]
        .sum()
        .sort_values("sales", ascending=False)
    )
    return result


def summarize_by_store(df: pd.DataFrame) -> pd.DataFrame:
    result = (
        df.groupby("store", as_index=False)[["sales", "quantity"]]
        .sum()
        .sort_values("sales", ascending=False)
    )
    return result


def summarize_by_date(df: pd.DataFrame) -> pd.DataFrame:
    result = (
        df.groupby("date", as_index=False)[["sales", "quantity"]]
        .sum()
        .sort_values("date", ascending=True)
    )
    return result


def extract_highlights(product_df: pd.DataFrame, store_df: pd.DataFrame, daily_df: pd.DataFrame) -> dict:
    top_product_row = product_df.iloc[0]
    top_store_row = store_df.iloc[0]

    best_day_row = daily_df.loc[daily_df["sales"].idxmax()]
    worst_day_row = daily_df.loc[daily_df["sales"].idxmin()]

    return {
        "top_product": top_product_row["product"],
        "top_product_sales": float(top_product_row["sales"]),
        "top_store": top_store_row["store"],
        "top_store_sales": float(top_store_row["sales"]),
        "best_day": str(best_day_row["date"])[:10],
        "best_day_sales": float(best_day_row["sales"]),
        "worst_day": str(worst_day_row["date"])[:10],
        "worst_day_sales": float(worst_day_row["sales"]),
    }


def build_ai_summary_payload(
    basic_stats: dict,
    product_df: pd.DataFrame,
    store_df: pd.DataFrame,
    daily_df: pd.DataFrame,
    top_n: int = 3,
) -> dict:
    highlights = extract_highlights(product_df, store_df, daily_df)

    top_products = product_df.head(top_n).to_dict(orient="records")
    top_stores = store_df.head(top_n).to_dict(orient="records")

    return {
        "basic_stats": basic_stats,
        "highlights": highlights,
        "top_products": top_products,
        "top_stores": top_stores,
    }
