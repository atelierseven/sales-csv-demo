import os
from openai import OpenAI
from dotenv import load_dotenv

from config import AI_MODEL

load_dotenv()


def build_ai_prompt(summary_payload: dict) -> str:
    return f"""
あなたは売上分析アシスタントです。
以下の集計結果をもとに、日本語で簡潔なレポートを書いてください。

条件:
- 300〜500文字程度
- 「全体要約」「注目点」「改善提案」を含める
- 数値は与えられたものだけを使う
- 数値を再計算しない
- 誇張しない
- 実務でそのまま使える文体にする

集計結果:
{summary_payload}
""".strip()


def generate_ai_comment(summary_payload: dict) -> tuple[str, str | None]:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return "", "OPENAI_API_KEY が設定されていません。"

    try:
        client = OpenAI(api_key=api_key)
        prompt = build_ai_prompt(summary_payload)

        response = client.responses.create(
            model=AI_MODEL,
            input=prompt,
        )

        text = response.output_text.strip()
        return text, None

    except Exception as e:
        return "", f"AIコメント生成に失敗しました: {e}"
