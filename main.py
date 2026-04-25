import os, json, asyncio
from typing import Literal
from pydantic import BaseModel
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

# ---- SINGLE CONFIG SWITCH ----
USE_MOCK = False  # flip to True to skip API calls

client = None if USE_MOCK else OpenAI(
    api_key=os.getenv("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1"
)

# ---- DATA CONTRACT ----
class TicketClassification(BaseModel):
    category: Literal["Billing", "Technical Issue", "Account", "General Inquiry"]
    priority: Literal["High", "Medium", "Low"]

# ---- TWO STRATEGIES ----
async def classify_with_api(message: str) -> dict:
    completion = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": (
                "You are a support ticket classifier. "
                "Return ONLY valid JSON with keys: category and priority.\n"
                "Categories: Billing, Technical Issue, Account, General Inquiry\n"
                "Priority: High (urgent/blocking), Medium (moderate), Low (informational)"
            )},
            {"role": "user", "content": f"Message: {message}"},
        ],
        response_format={"type": "json_object"}
    )
    result = TicketClassification.model_validate_json(
        completion.choices[0].message.content
    )
    return {"message": message, **result.model_dump()}

async def classify_with_mock(message: str) -> dict:
    await asyncio.sleep(0.05)
    msg = message.lower()
    if any(w in msg for w in ["payment", "charged", "refund", "invoice", "subscription"]):
        res = TicketClassification(category="Billing", priority="High")
    elif any(w in msg for w in ["crash", "error", "broken", "bug", "not working", "slow"]):
        res = TicketClassification(category="Technical Issue", priority="High")
    elif any(w in msg for w in ["login", "password", "email", "account", "2fa", "reset"]):
        res = TicketClassification(category="Account", priority="Medium")
    else:
        res = TicketClassification(category="General Inquiry", priority="Low")
    return {"message": message, **res.model_dump()}

# ---- ROUTER ----
async def classify_message(message: str) -> dict:
    return await (classify_with_mock(message) if USE_MOCK else classify_with_api(message))

# ---- BATCH PROCESSING (the key requirement) ----
async def process_batch(messages: list[str]) -> list[dict]:
    return await asyncio.gather(*[classify_message(m) for m in messages])

# ---- MAIN ----
async def main():
    print("Enter messages one by one. Press Enter exit or quit when done.\n")
    messages = []
    while True:
        msg = input("Message: ").strip()
        if msg == "quit" or msg == "exit":
            break
        messages.append(msg)

    if not messages:
        print("No messages entered.")
        return

    print(f"\nMode: {'MOCK' if USE_MOCK else 'LIVE'}\n")
    results = await process_batch(messages)
    print(json.dumps(results, indent=2))

if __name__ == "__main__":
    asyncio.run(main())