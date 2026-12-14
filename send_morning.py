import json
import os
import random
import requests


def pick_image_url(style: str, catalog_path: str = "catalog.json") -> str:
    with open(catalog_path, "r", encoding="utf-8") as f:
        catalog = json.load(f)

    urls = catalog.get(style) or catalog.get("flowers") or []
    if not urls:
        raise RuntimeError(f"catalog.json 中找不到可用圖片（style={style}）")
    return random.choice(urls)


def send_line_image(
    access_token: str,
    image_url: str,
    reply_token: str = "",
    to_user_id: str = "",
):
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {access_token}",
    }
    image_msg = {
        "type": "image",
        "originalContentUrl": image_url,
        "previewImageUrl": image_url,
    }

    if reply_token:
        # 被動回覆（不扣每月 200 則推播額度）
        payload = {
            "replyToken": reply_token,
            "messages": [image_msg],
        }
        url = "https://api.line.me/v2/bot/message/reply"
    elif to_user_id:
        # 主動推播（台灣免費方案每月上限 200 則）
        payload = {
            "to": to_user_id,
            "messages": [image_msg],
        }
        url = "https://api.line.me/v2/bot/message/push"
    else:
        raise ValueError("必須提供 REPLY_TOKEN 或 LINE_USER_ID 其中一項")

    resp = requests.post(url, headers=headers, json=payload, timeout=20)
    resp.raise_for_status()
    print("LINE 圖片發送成功：", image_url)


def main():
    access_token = os.environ["LINE_CHANNEL_ACCESS_TOKEN"]
    style = os.environ.get("MORNING_STYLE", "flowers").strip().lower()
    reply_token = os.environ.get("LINE_REPLY_TOKEN", "").strip()
    to_user_id = os.environ.get("LINE_USER_ID", "").strip()

    image_url = pick_image_url(style)
    send_line_image(
        access_token=access_token,
        image_url=image_url,
        reply_token=reply_token,
        to_user_id=to_user_id,
    )


if __name__ == "__main__":
    main()
