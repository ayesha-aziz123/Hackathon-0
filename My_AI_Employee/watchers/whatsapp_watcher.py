from fastapi import FastAPI, Form
from fastapi.responses import PlainTextResponse
from pathlib import Path
from datetime import datetime
import os

VAULT_PATH = Path(os.getenv("VAULT_PATH", "./AI_Employee_Vault"))
NEEDS_ACTION = VAULT_PATH / "Needs_Action"
NEEDS_ACTION.mkdir(parents=True, exist_ok=True)

app = FastAPI()

@app.post("/whatsapp", response_class=PlainTextResponse)
async def receive_whatsapp(
    From: str = Form(...),
    Body: str = Form(...)
):
    print("Request received!")  # Yeh print hone chahiye
    print(f"From: {From}")
    print(f"Body: {Body}")

    timestamp = datetime.now().isoformat()
    safe_timestamp = timestamp.replace(":", "_").replace(".", "_")
    filename = f"WHATSAPP_{safe_timestamp}.md"
    filepath = NEEDS_ACTION / filename

    content = f"""---
type: whatsapp
from: {From}
received: {timestamp}
priority: normal
status: pending
---

## Message
{Body}

## Suggested Actions
- [ ] Reply
- [ ] Create task
- [ ] Escalate
"""

    filepath.write_text(content)

    print(f"File saved: {filepath}")  # Yeh bhi print hoga

    return "OK"




# uvicorn watchers.whatsapp_watcher:app --host 0.0.0.0 --port 8000 --reload --log-level debug
# lt --port 8000 --subdomain ayesha-test --print-requests