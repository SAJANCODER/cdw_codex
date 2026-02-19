import os
import json
from dotenv import load_dotenv
from groq import Groq

# 1. Load environment variables
load_dotenv()
client = Groq(
    api_key=os.environ.get("grok_api_key"),  # Ensure this matches your .env file
)


def get_structured_explanation(topic):
    try:
        # 2. Define the request with JSON instructions
        chat_completion = client.chat.completions.create(
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a technical assistant. "
                        "You must respond ONLY in JSON format. "
                        "Include the following keys: 'topic', 'importance_level', 'summary', and 'benefits'."
                    )
                },
                {
                    "role": "user",
                    "content": f"Explain the importance of {topic}",
                }
            ],
            model="llama-3.3-70b-versatile",
            # 3. Force the output format to JSON
            response_format={"type": "json_object"},
            temperature=0.2,  # Lower temperature for more consistent formatting
        )

        # 4. Extract the raw string from the response
        raw_content = chat_completion.choices[0].message.content

        # 5. Convert the string into a Python Dictionary (The "Conversion" Step)
        data = json.loads(raw_content)

        return data

    except Exception as e:
        print(f"An error occurred: {e}")
        return None


# --- Execution ---
if __name__ == "__main__":
    result = get_structured_explanation("fast language models")

    if result:
        # Print the Python dictionary as pretty-printed JSON
        print("Successfully converted to JSON:")
        print(json.dumps(result, indent=4))

        # 6. Optional: Save to a file in G:\cdw
        with open("output.json", "w") as f:
            json.dump(result, f, indent=4)
            print("\nFile saved as 'output.json'")