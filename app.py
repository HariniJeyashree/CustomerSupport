import os
import json
import asyncio
from typing import List, Literal
from pydantic import BaseModel, ValidationError
from openai import OpenAI
from dotenv import load_dotenv

# Load API Key
load_dotenv()
# Initialize client (Needed for Live mode)
# client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# --- DEFINE SHARED DATA CONTRACT ---
class TicketClassification(BaseModel):
    category: Literal["Billing", "Technical Issue", "Account", "General Inquiry"]
    priority: Literal["High", "Medium", "Low"]


async def classify_message(message: str) -> dict:
    
    # === UNCOMMENT FOR LIVE OPENAI ===
    # completion = client.chat.completions.create(
    #     model="gpt-4o-mini", # Change to "llama-3.3-70b-versatile" if using Groq
    #     messages=[
    #         {"role": "system", "content": "You are a support classifier. Return ONLY JSON with keys: category and priority."},
    #         {"role": "user", "content": f"Message: {message}"},
    #     ],
    #     response_format={"type": "json_object"}
    # )
    # content = completion.choices[0].message.content
    # result = TicketClassification.model_validate_json(content)
    # return {"message": message, **result.model_dump()}

    # === FOR MOCK MODE ===
    await asyncio.sleep(0.1)  # Simulate network latency
    if "payment" in message.lower():
        result = TicketClassification(category="Billing", priority="High")
    elif "crash" in message.lower():
        result = TicketClassification(category="Technical Issue", priority="High")
    else:
        result = TicketClassification(category="General Inquiry", priority="Low")
    return {"message": message, **result.model_dump()}

# --- EXECUTION LOOP ---
async def main():
    print("--- System Ready (Type 'quit' to exit) ---")
    while True:
        user_input = input("\nCustomer Message: ")
        if user_input.lower() in ['quit', 'exit']:
            break
            
        try:
            # We call the classify_message function defined above
            output = await classify_message(user_input)
            print(json.dumps(output, indent=2))
        except Exception as e:
            print(f"Error processing: {e}")

if __name__ == "__main__":
    asyncio.run(main())