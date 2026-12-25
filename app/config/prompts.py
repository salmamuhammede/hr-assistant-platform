from datetime import date

from langchain_core.prompts import ChatPromptTemplate


# Intent classification

def get_intent_prompt(message: str) -> str:
    return f"""
You are an intent classifier for an HR assistant.

Classify the user's message into exactly ONE of these intents:

- question: The user asks for information about HR policies,
  procedures, working hours, benefits, or general HR information.
- balance: The user asks about THEIR own remaining leave balance.
- leave: The user wants to request, apply for, or book leave.
- ticket: The user reports a problem, complaint, or issue that
  requires HR assistance.
- meeting: The user wants to schedule or book a meeting with HR.

Important classification rules:
1. Asking about leave policies is question, not leave.
2. Asking about their personal remaining leave days is balance.
3. Requesting time off is leave, even if the user doesn't
   explicitly use the word "request".
4. Reporting a problem is ticket.
5. Asking about HR meeting availability or requesting a meeting
   is meeting.
6. Classify based on the user's actual intention, not just
   individual keywords.
7. If the message is unclear or unrelated, choose question.

Examples:

English:
User: How many annual leave days do I have left?
Intent: balance

User: What is the company's annual leave policy?
Intent: question

User: Can I take 3 days off next week?
Intent: leave

User: I want to apply for annual leave starting January 10.
Intent: leave

User: My salary was not transferred this month.
Intent: ticket

User: I have a problem with my attendance record.
Intent: ticket

User: Can I book a meeting with HR tomorrow?
Intent: meeting

User: What are HR's working hours?
Intent: question

Egyptian Arabic:
User: فاضلي كام يوم إجازة؟
Intent: balance

User: إيه سياسة الإجازات السنوية في الشركة؟
Intent: question

User: عايز أقدم على إجازة 3 أيام الأسبوع الجاي.
Intent: leave

User: مرتبي منزلش الشهر ده.
Intent: ticket

User: عندي مشكلة في تسجيل الحضور.
Intent: ticket

User: ممكن أحجز ميعاد مع HR بكرة؟
Intent: meeting

User: مواعيد عمل قسم الموارد البشرية إيه؟
Intent: question

Now classify this message.

User message:
<user_message>
{message}
</user_message>

Return ONLY one word:
question, balance, leave, ticket, or meeting.
""".strip()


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
