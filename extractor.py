import base64
import json
import re
from openai import AzureOpenAI

NOTE_LANG_MAP = {
    "ja": "補足メモは日本語で簡潔に書いてください。",
    "en": "Write a short summary note in English.",
    "vi": "Viết ghi chú tóm tắt ngắn gọn bằng tiếng Việt.",
}


def extract_receipt(
    *,
    endpoint: str,
    api_key: str,
    api_version: str,
    model_name: str,
    image_bytes: bytes,
    mime_type: str,
    lang: str,
) -> dict | None:
    if not endpoint.strip() or not api_key.strip():
        raise ValueError("MISSING_API_CONFIG")

    note_rule = NOTE_LANG_MAP.get(lang, NOTE_LANG_MAP["ja"])
    system_prompt = f"""
あなたはレシートから情報を抽出するアシスタントです。
以下のJSON形式のみで出力してください（余計な文章やマークダウン記号は不要です）。
読み取れない項目は null、明細がない場合は [] にしてください。
{note_rule}

{{
  "store_name": "店舗名",
  "date": "YYYY-MM-DD",
  "total_amount": 数値またはnull,
  "tax_amount": 数値またはnull,
  "currency": "JPYまたはUSDまたはVNDなど",
  "items": [
    {{"name": "商品名", "quantity": 1, "line_total": 数値}}
  ],
  "summary_note": "短い補足メモ"
}}

Rules:
- Copy numbers directly from the receipt without guessing or misreading digits (especially 0, 6, 8, 9).
- For total_amount, use the final payment / subtotal line (e.g. 合計, 小計（税込）, Total), NOT cash tendered (お預り) or change (お釣り).
- For each item, copy item_name, quantity (default 1), and line_total from the receipt without inventing values.
- Keep tax_amount numeric (0 if absent).
""".strip()
    client = AzureOpenAI(
        azure_endpoint=endpoint.strip(),
        api_key=api_key.strip(),
        api_version=api_version.strip() or "2024-10-21",
    )

    b64_img = base64.b64encode(image_bytes).decode("utf-8")
    data_url = f"data:{mime_type};base64,{b64_img}"

    response = client.chat.completions.create(
        model=model_name,
        messages=[
            {"role": "system", "content": system_prompt},
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": "Extract receipt data as JSON."},
                    {"type": "image_url", "image_url": {"url": data_url}},
                ],
            },
        ],
    )

    raw = (response.choices[0].message.content or "").strip()
    fenced = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", raw, re.IGNORECASE)
    text = fenced.group(1).strip() if fenced else raw

    try:
        data = json.loads(text)
        return data if isinstance(data, dict) else None
    except json.JSONDecodeError:
        match = re.search(r"\{[\s\S]*\}", text)
        if not match:
            return None
        try:
            data = json.loads(match.group(0))
            return data if isinstance(data, dict) else None
        except json.JSONDecodeError:
            return None