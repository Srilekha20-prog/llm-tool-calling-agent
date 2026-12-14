
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

# --------------------------------
# 1. Load Gemini API Key
# --------------------------------

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("Gemini API key not found in .env file")

client = genai.Client(api_key=api_key)


# --------------------------------
# 2. Fake Order Database
# --------------------------------

orders = {
    "A123": {
        "customer": "Arun",
        "product": "Laptop",
        "status": "Shipped",
        "delivery_date": "18 December 2026"
    },
    "A124": {
        "customer": "Priya",
        "product": "Headphones",
        "status": "Processing",
        "delivery_date": "20 December 2026"
    },
    "A125": {
        "customer": "Rahul",
        "product": "Smartphone",
        "status": "Delivered",
        "delivery_date": "12 December 2026"
    },
    "A126": {
        "customer": "Sneha",
        "product": "Keyboard",
        "status": "Out for Delivery",
        "delivery_date": "14 December 2026"
    },
    "A127": {
        "customer": "Karthik",
        "product": "Mouse",
        "status": "Shipped",
        "delivery_date": "17 December 2026"
    },
    "A128": {
        "customer": "Divya",
        "product": "Monitor",
        "status": "Processing",
        "delivery_date": "22 December 2026"
    }
}


# --------------------------------
# 3. Python Tool Function
# --------------------------------

def lookup_order_status(order_id: str) -> dict:

    if order_id in orders:
        return {
            "found": True,
            "order_id": order_id,
            "details": orders[order_id]
        }

    return {
        "found": False,
        "order_id": order_id,
        "message": "Order not found"
    }


# --------------------------------
# 4. Define Gemini Tool Schema
# --------------------------------

order_function = types.FunctionDeclaration(
    name="lookup_order_status",
    description="Look up the current shipping status of an order by its ID.",
    parameters_json_schema={
        "type": "object",
        "properties": {
            "order_id": {
                "type": "string",
                "description": "The unique ID of the order, for example A123"
            }
        },
        "required": ["order_id"]
    }
)

order_tool = types.Tool(
    function_declarations=[order_function]
)


# --------------------------------
# 5. Send User Question to Gemini
# --------------------------------

user_message = input("\nAsk about your order: ")

print("\nUser:", user_message)

response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents=user_message,
    config=types.GenerateContentConfig(
        tools=[order_tool],
        automatic_function_calling=types.AutomaticFunctionCallingConfig(
            disable=True
        )
    )
)


# --------------------------------
# 6. Inspect Raw Gemini Response
# --------------------------------

print("\n--- RAW GEMINI RESPONSE ---")
print(response)

# Extract the function call
candidate = response.candidates[0]

function_call = next(
    (
        part.function_call
        for part in candidate.content.parts
        if part.function_call
    ),
    None
)

if function_call:

    print("\n--- TOOL CALL DETECTED ---")
    print("Function:", function_call.name)
    print("Arguments:", function_call.args)

    # --------------------------------
    # 7. Execute Python Function
    # --------------------------------

    if function_call.name == "lookup_order_status":

        result = lookup_order_status(
            function_call.args["order_id"]
        )

        print("\n--- PYTHON TOOL RESULT ---")
        print(result)

        # --------------------------------
        # 8. Send Tool Result Back to Gemini
        # --------------------------------

        function_response = types.Part.from_function_response(
            name=function_call.name,
            response=result
        )

        follow_up = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=[
                user_message,
                candidate.content,
                types.Content(
                    role="user",
                    parts=[function_response]
                )
            ]
        )

        # --------------------------------
        # 9. Display Final AI Answer
        # --------------------------------

        print("\n--- FINAL GEMINI ANSWER ---")
        print(follow_up.text)

else:
    print("\nGemini did not request a tool call.")
    print("Gemini response:", response.text)
