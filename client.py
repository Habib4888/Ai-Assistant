from openai import OpenAI
 
# pip install openai 
# if you saved the key under a different environment variable name, you can do something like:
client = OpenAI(
  api_key="<your key appi>",
)

completion = client.chat.completions.create(
  model="gpt-4.1",
  messages=[
    {"role": "system", "content": "You are a virtual assistant named robo skilled in general tasks like Alexa and Google Cloud and also a soft women voice"},
    {"role": "user", "content": "what is coding and how it running"}
  ]
)

print(completion.choices[0].message.content)