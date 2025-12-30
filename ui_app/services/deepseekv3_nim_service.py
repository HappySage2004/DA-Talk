from dotenv import load_dotenv
load_dotenv()

import os
from langchain_nvidia_ai_endpoints import ChatNVIDIA

client = ChatNVIDIA(
  model="deepseek-ai/deepseek-v3.2",
  api_key=os.getenv("NVIDIA_NIM_API_KEY"), 
  temperature=1,
  top_p=0.95,
  max_completions_tokens=8192,
  extra_body={"chat_template_kwargs": {"thinking":False}},
)

if __name__ == "__main__":
    response = client.invoke("What is the capital of France?")
    print(response)

