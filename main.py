from fastapi import FastAPI, Request, UploadFile
import os
import requests
import base64
import uvicorn

TELEGRAM_TOKEN = os.getenv("8568226913:AAHCfgm8vFtJ4rbCx_ol0nWJEL9HtjwD4Uk")
DEEPSEEK_KEY = os.getenv("sk-e5626050b245478b99b0cc330319819f")

app = FastAPI()

TG_SEND = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
TG_GET_FILE = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/getFile"
TG_FILE_URL = "https://api.telegram.org/file/bot{}/{}"

DEEPSEEK_CHAT = "https://api.deepseek.com/chat/completions"
DEEPSEEK_VISION = "https://api.deepseek.com/images/vision"


def send_msg(cid, text):
    requests.post(TG_SEND, json={"chat_id": cid, "text": text})


def deepseek_text(prompt):
    headers = {
        "Authorization": f"Bearer {sk-e5626050b245478b99b0cc330319819f}",
        "Content-Type": "application/json"
    }
    data = {
        "model": "deepseek-chat",
        "messages": [{"role": "user", "content": prompt}]
    }
    r = requests.post(DEEPSEEK_CHAT, json=data, headers=headers)
    return r.json()["choices"][0]["message"]["content"]


def deepseek_image(b64img, prompt="Describe this image"):
    headers = {
        "Authorization": f"Bearer {sk-e5626050b245478b99b0cc330319819f}",
        "Content-Type": "application/json"
    }
    data = {
        "model": "deepseek-chat",
        "messages": [
            {"role": "user",
             "content": [
                 {"type": "input_text", "text": prompt},
                 {"type": "input_image", "image_url": f"data:image/jpeg;base64,{b64img}"}
             ]}
        ]
    }

    r = requests.post(DEEPSEEK_CHAT, json=data, headers=headers)
    return r.json()["choices"][0]["message"]["content"]


@app.post("/webhook")
async def bot(request: Request):
    data = await request.json()

    if "message" in data:
        msg = data["message"]
        cid = msg["chat"]["id"]

        # ─── TEXT HANDLING ───────────────────────
        if "text" in msg:
            reply = deepseek_text(msg["text"])
            send_msg(cid, reply)

        # ─── IMAGE HANDLING ───────────────────────
        if "photo" in msg:
            file_id = msg["photo"][-1]["file_id"]

            # Step 1: get file path
            r = requests.get(TG_GET_FILE, params={"file_id": file_id}).json()
            file_path = r["result"]["file_path"]

            # Step 2: download image
            real_url = TG_FILE_URL.format(TELEGRAM_TOKEN, file_path)
            img_data = requests.get(real_url).content

            # Step 3: convert to base64
            b64 = base64.b64encode(img_data).decode()

            # Step 4: send to DeepSeek
            result = deepseek_image(b64, "Analyze this screenshot in detail.")

            # Step 5: send back to Telegram
            send_msg(cid, result)

    return {"ok": True}


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)