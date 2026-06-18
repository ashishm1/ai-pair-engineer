import os

from langchain_groq import ChatGroq
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("API_KEY")

llm = ChatGroq(
    model="groq/compound",
    temperature=0.3,
    api_key=api_key,
)
