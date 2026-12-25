from datetime import date

from langchain_core.prompts import ChatPromptTemplate


# Intent classification
def get_intent_prompt(message: str) -> str:
    return (
        "Reply with one word only, the intent of the message:\n"
        "question = asks about HR policy\n"
        "balance = asks how many leave days THEY have left\n"
        "leave = wants to submit a leave request\n"
        "ticket = complaint or problem for HR to handle\n"
        "meeting = wants to book a meeting with HR\n"
        f"Message: {message}"
    )


# Information extraction
def get_extraction_prompt(today: date, example: str, message: str) -> str:
    return (
        f"Today is {today:%A} {today}. "
        f"Extract the details as JSON only, "
        f"like {example}. Use null if missing.\n"
        f"Message: {message}"
    )


def get_balance_reply_prompt(message: str, balance: int) -> str:
    return (
        "Reply to the user in the same language as their message. "
        "Be concise. Do not change the number.\n"
        f"User message: {message}\n"
        f"Available leave days: {balance}"
    )

# RAG question answering
RAG_PROMPT = ChatPromptTemplate.from_template(
    """You are an HR assistant. Answer only from the context.
If the answer is not there, say you don't know.
Reply in the language of the question and cite sources like [1].

Context:
{context}

Question: {question}"""
)
