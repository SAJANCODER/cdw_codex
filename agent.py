import os
import re
import requests
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

# ---------------- SYSTEM PROMPT ---------------- #

SYSTEM_PROMPT = """
You are a tool-using AI agent.

You MUST decide whether to call a tool.

Rules:

1. If the user asks for weather information, you MUST respond ONLY in this exact format:
WEATHER: <city name>

2. If the user asks for a mathematical calculation, you MUST respond ONLY in this format:
CALCULATE: <expression>

3. Do NOT explain.
4. Do NOT answer directly when a tool is required.
5. If no tool is required, respond normally.
"""

memory = [
    {"role": "system", "content": SYSTEM_PROMPT}
]

# ---------------- CALCULATOR TOOL ---------------- #

def calculator(expression):
    try:
        # normalize symbols
        expression = expression.replace("×", "*").replace("÷", "/")

        # allow only safe characters
        if not re.match(r'^[0-9+\-*/(). ]+$', expression):
            return "Invalid expression"

        return str(eval(expression))
    except:
        return "Invalid expression"

# ---------------- WEATHER TOOL ---------------- #

def get_weather(city):
    api_key = os.environ.get("WEATHER_API_KEY")

    print("DEBUG API KEY:", api_key)

    url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric"

    response = requests.get(url)
    print("DEBUG STATUS CODE:", response.status_code)

    data = response.json()
    print("DEBUG FULL RESPONSE:", data)

    return "Check terminal logs"

# ---------------- AGENT LOOP ---------------- #

def agent(user_input):
    memory.append({"role": "user", "content": user_input})

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=memory,
        temperature=0   # VERY IMPORTANT for tool reliability
    )

    reply = response.choices[0].message.content.strip()

    print("DEBUG MODEL REPLY:", reply)

    # -------- Calculator Tool -------- #
    if reply.startswith("CALCULATE:"):
        expression = reply.split("CALCULATE:")[-1].strip().split("\n")[0]
        result = calculator(expression)
        reply = f"🧮 Result: {result}"

    # -------- Weather Tool -------- #
    elif reply.startswith("WEATHER:"):
        city = reply.split("WEATHER:")[-1].strip().split("\n")[0]
        result = get_weather(city)
        reply = result

    memory.append({"role": "assistant", "content": reply})

    return reply


# ---------------- MAIN ---------------- #

print("🔥 Groq AI Agent Started (type 'exit' to stop)\n")

while True:
    user = input("You: ")

    if user.lower() == "exit":
        break

    print("Agent:", agent(user))
