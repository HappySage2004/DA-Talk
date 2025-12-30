from dotenv import load_dotenv
load_dotenv()

#library imports
import os
from google import genai
from google.genai.errors import APIError

#custom imports
from utils.decorators import time_response

class GeminiClient:
    """
    Wrapper for Google's Gemini API that supports both text and image inputs.
    """

    def __init__(self, api_key=None, model="gemini-2.5-flash-lite"):
        key = api_key or os.getenv("GEMINI_API_KEY")
        if not key:
            raise ValueError("API key must be provided or set in the GEMINI_API_KEY environment variable.")

        self.client = genai.Client(api_key=key)
        self.model = model


    @time_response
    def generate_response(self, query: str) -> str:
        """
        Generates content from the Gemini model based on text and optional image/audio inputs.
        Args:
            query  : Text prompt to send to the model.
        Returns:
            Model's textual response as string
        """
        try:
            response = self.client.models.generate_content(
                model=self.model,
                contents=[{"text": query}]
            )
            return response.text
        except APIError as e:
            print(f"ERROR -- error while generating response from gemini: {e}")
            return "Error generating response."


    @time_response
    def generate_response_with_metadata(self, query: str) -> dict:
        """
        Generates content from the Gemini model based on text and optional image/audio inputs.
        Args:
            query  : Text prompt to send to the model. 
        Returns:
            Dictionary with 'content' and 'metadata' keys.
        """
        try:
            response = self.client.models.generate_content(
                model=self.model,
                contents=[{"text": query}]
            )
            return {
                "content": response.text,
                "metadata": {}
            }
        except APIError as e:
            print(f"ERROR -- error while generating response from gemini: {e}")
            return {
                "content": "Error generating response.",
                "metadata": {}
            }