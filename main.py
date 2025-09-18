import os
from dotenv import load_dotenv
import pandas as pd
from groq import Groq
from tkinter import Tk, filedialog

load_dotenv()
client = Groq(api_key=os.getenv("GROQAPIKEY"))

# Getting file from user
Tk().withdraw() # we dont want a full GUI, just the file dialog window
file_path = filedialog.askopenfilename(
    title="Select a transcript file",
    filetypes=[("Text Files", "*.txt")]
)

if not file_path:
    print("No file selected. Exiting...")
    exit()

# Reading transcript and saving to variable
with open(file_path, "r") as f:
    transcript = f.read().strip()

# Groq prompt
prompt = f"""
Analyze the following customer call transcript.

1. Provide a summary in 2-3 sentences.
2. State the sentiment in one word (Positive / Neutral / Negative).

Format your answer exactly like this:
Summary: <your summary here>
Sentiment: <Positive/Neutral/Negative>

Transcript:
{transcript}
"""

#Groq API call
response = client.chat.completions.create(
    model="llama-3.1-8b-instant",
    messages=[{"role": "user", "content": prompt}],
    temperature=0
)

# Extract response
result_text = response.choices[0].message.content.strip()

# Parse summary & sentiment
summary, sentiment = "", ""
for line in result_text.splitlines():
    if line.lower().startswith("summary:"):
        summary = line.split(":", 1)[1].strip()
    elif line.lower().startswith("sentiment:"):
        sentiment = line.split(":", 1)[1].strip()

# Printing outputs
print("\n OUTPUT")
print("Transcript:\n", transcript)
print("\nSummary:\n", summary)
print("\nSentiment:\n", sentiment)

# Saving to CSV file, appends rows if already exists, else creates new
file_exists = os.path.isfile("call_analysis.csv")
df = pd.DataFrame([[transcript, summary, sentiment]], columns=["Transcript", "Summary", "Sentiment"])
df.to_csv("call_analysis.csv", mode="a", index=False, header=not file_exists)

print("\nResults saved to call_analysis.csv and displayed below")
print(df.head())