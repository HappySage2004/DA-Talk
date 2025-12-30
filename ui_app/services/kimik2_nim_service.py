from dotenv import load_dotenv
load_dotenv()

import os
from langchain_nvidia_ai_endpoints import ChatNVIDIA
from utils.decorators import time_response

class Kimi_K2:
    def __init__(self, temp: float = 1.0):
        try:
            self.client = ChatNVIDIA(
                                    model="moonshotai/kimi-k2-instruct",
                                    api_key=os.getenv("NVIDIA_NIM_API_KEY"), 
                                    temperature=temp,
                                    top_p=0.9,
                                    max_completions_tokens=4096,
                                    )
        except Exception as e:
            print(f"ERROR -- Error initializing Kimi-K2 client: {e}")


    @time_response
    def generate_response(self, prompt: str) -> str:
        try:
            response = self.client.invoke(prompt)
            return response.content
        except Exception as e:
            print(f"ERROR -- Error generating response from Kimi-K2: {e}")
            return "Error generating response."
    

    @time_response
    def generate_response_with_metadata(self, prompt: str) -> dict:
        try:
            response = self.client.invoke(prompt)
            return {
                    "content": response.content,
                    "metadata": response.response_metadata
                   }
        except Exception as e:
            print(f"ERROR -- Error generating response from Kimi-K2: {e}")
            return {
                    "content": "Error generating response.",
                    "metadata": {}
                   }
        
if __name__ == "__main__":
    kimi_k2 = Kimi_K2(temp=0.7)
    prompt = "Explain the theory of relativity in simple terms."
    response = kimi_k2.generate_response(prompt)
    print("Response:", response)

  

