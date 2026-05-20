import pandas as pd
import streamlit as st
import matplotlib
import matplotlib.pyplot as plt

matplotlib.rcParams["font.family"] = ["Meiryo", "Yu Gothic", "MS Gothic", "sans-serif"]
matplotlib.rcParams["axes.unicode_minus"] = False

from config import (
    APP_DESCRIPTION,
    APP_TITLE,
    PREVIEW_ROWS,
    REQUIRED_COLUMNS,
    TOP_N,
)
from services.csv_validator import (
    convert_dataframe_types,
    validate_dataframe_not_empty,
    validate_required_columns,
)
from services.sales_analyzer import (
    build_ai_summary_payload,
    calculate_basic_stats,
    summarize_by_date,
    summarize_by_product,
    summarize_by_store,
)
from services.ai_commenter import generate_ai_comment
from utils.formatters import format_currency, format_date_range, format_number


st.set_page_config(page_title=APP_TITLE, layout="wide")


def render_header():
    st.title(APP_TITLE)
    st.write(APP_DESCRIPTION)


def render_preview(df: pd.DataFrame):
    st.subheader("データプレビュー")
    st.write(f"レコード件数: {len(df):,}")
    st.write(f"列一覧: {', '.join(df.columns.tolist())}")
    st.dataframe(df.head(PREVIEW_ROWS), use_container_width=True)


def render_basic_stats(stats: dict):
    st.subheader("基本集計")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("総売上", format_currency(stats["total_sales"]))
    col2.metric("平均売上", format_currency(stats["average_sales"]))
    col3.metric("総販売数量", format_number(stats["total_quantity"]))
    col4.metric("対象期間", format_date_range(stats["start_date"], stats["end_date"]))


def render_charts(daily_df: pd.DataFrame, product_df: pd.DataFrame, store_df: pd.DataFrame):
    st.subheader("グラフ")

    # 日別売上推移
    fig1, ax1 = plt.subplots()
    ax1.plot(daily_df["date"], daily_df["sales"])
    ax1.set_title("日別売上推移")
    ax1.set_xlabel("date")
    ax1.set_ylabel("sales")
    plt.xticks(rotation=45)
    st.pyplot(fig1)

    # 商品別売上 Top N
    top_products = product_df.head(TOP_N).sort_values("sales", ascending=True)
    fig2, ax2 = plt.subplots()
    ax2.barh(top_products["product"], top_products["sales"])
    ax2.set_title(f"商品別売上 Top {TOP_N}")
    ax2.set_xlabel("sales")
    ax2.set_ylabel("product")
    st.pyplot(fig2)

    # 店舗別売上 Top N
    top_stores = store_df.head(TOP_N).sort_values("sales", ascending=True)
    fig3, ax3 = plt.subplots()
    ax3.barh(top_stores["store"], top_stores["sales"])
    ax3.set_title(f"店舗別売上 Top {TOP_N}")
    ax3.set_xlabel("sales")
    ax3.set_ylabel("store")
    st.pyplot(fig3)


def render_rankings(product_df: pd.DataFrame, store_df: pd.DataFrame):
    st.subheader("ランキング")

    col1, col2 = st.columns(2)

    with col1:
        st.write("### 商品別売上ランキング")
        st.dataframe(product_df, use_container_width=True)

    with col2:
        st.write("### 店舗別売上ランキング")
        st.dataframe(store_df, use_container_width=True)


def render_ai_comment(comment: str):
    st.subheader("AI分析コメント")
    st.info(comment)


def main():
    render_header()

    uploaded_file = st.file_uploader("CSVファイルをアップロード", type=["csv"])
    if uploaded_file is None:
        st.stop()

    try:
        df = pd.read_csv(uploaded_file)
    except Exception:
        st.error("CSVの読み込みに失敗しました。ファイル形式または文字コードを確認してください。")
        st.stop()

    if not validate_dataframe_not_empty(df):
        st.error("データが空です。内容のあるCSVをアップロードしてください。")
        st.stop()

    missing_columns = validate_required_columns(df, REQUIRED_COLUMNS)
    if missing_columns:
        st.error(f"必須列が不足しています: {', '.join(missing_columns)}")
        st.stop()

    df, conversion_errors = convert_dataframe_types(df)
    if conversion_errors:
        for error in conversion_errors:
            st.error(error)
        st.stop()

    render_preview(df)

    basic_stats = calculate_basic_stats(df)
    product_df = summarize_by_product(df)
    store_df = summarize_by_store(df)
    daily_df = summarize_by_date(df)

    render_basic_stats(basic_stats)
    render_charts(daily_df, product_df, store_df)
    render_rankings(product_df, store_df)

    summary_payload = build_ai_summary_payload(
        basic_stats=basic_stats,
        product_df=product_df,
        store_df=store_df,
        daily_df=daily_df,
    )

    comment, ai_error = generate_ai_comment(summary_payload)
    if ai_error:
        st.warning(ai_error)
    else:
        render_ai_comment(comment)


if __name__ == "__main__":
    main()
