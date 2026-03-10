from typing import TypedDict, List
from langchain_core.messages import BaseMessage

class State(TypedDict):
    """
    Represent the structure of state used in graph
    """
    messages: List[BaseMessage]