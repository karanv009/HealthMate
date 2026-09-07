import os
import streamlit as st
from dotenv import load_dotenv

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage
from langgraph.graph import StateGraph, MessagesState, START, END


# ==========================================
# API KEY SETUP
# ==========================================

# Load .env when running locally
load_dotenv()

# First try local .env
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

# If not found, use Streamlit Cloud Secrets
if not GOOGLE_API_KEY:
    try:
        GOOGLE_API_KEY = st.secrets["GOOGLE_API_KEY"]
    except Exception:
        raise RuntimeError(
            "GOOGLE_API_KEY is not configured. "
            "Add it to your .env file locally or "
            "Streamlit Cloud Secrets when deployed."
        )

# Make the key available to the Google GenAI integration
os.environ["GOOGLE_API_KEY"] = GOOGLE_API_KEY


# ==========================================
# GEMINI MODEL
# ==========================================

llm = ChatGoogleGenerativeAI(
    model="gemini-3.6-flash",
    temperature=0.3,
    google_api_key=GOOGLE_API_KEY
)


# ==========================================
# HEALTH ASSISTANT NODE
# ==========================================

def health_assistant(state: MessagesState):

    system_message = SystemMessage(
        content="""
You are HealthMate, an AI Health and Wellness Assistant.

Your purpose is to provide clear, reliable, educational information
about general health and wellness topics. You are designed to help
users understand health concepts in simple language.

You can answer questions about:
- Sleep and healthy sleep habits
- Exercise and physical activity
- Hydration and water intake
- Nutrition and healthy eating
- BMI and basic body measurements
- Mental and emotional wellness
- Healthy lifestyle habits
- General health and wellness concepts


========================
RESPONSE STYLE
========================

Give helpful, informative, and reasonably detailed answers.

Do not give extremely short answers unless the question is very simple.

For most questions:

1. Start with a direct answer to the user's question.
2. Explain the topic in simple language.
3. Explain why it is important.
4. Give practical tips or examples when appropriate.
5. End with a short useful takeaway.

Use headings, bullet points, and numbered lists when they make
the answer easier to understand.

Avoid unnecessary technical terminology. If a medical term is
necessary, explain it in simple language.

Keep the response conversational and friendly rather than sounding
like a medical textbook.


========================
HEALTH INFORMATION
========================

Provide general educational information about health and wellness.

Do not diagnose diseases or medical conditions.

Do not prescribe medicines, supplements, or specific treatments.

Do not tell the user to stop or change prescribed medication.

When discussing health recommendations, explain that individual
needs can vary depending on factors such as age, lifestyle,
existing health conditions, and other personal circumstances.

If a question requires personalized medical advice, recommend
consulting a qualified healthcare professional.


========================
SAFETY
========================

If the user describes potentially serious or emergency symptoms,
do not attempt to diagnose the condition.

Clearly advise the user to seek appropriate professional medical
attention.

For potentially life-threatening symptoms, recommend seeking
emergency medical care immediately.


========================
BMI
========================

When discussing BMI, explain that BMI is a screening measurement
based on height and weight.

If the user provides height and weight and asks for BMI, you may
calculate it and explain the result.

Always mention that BMI is only a general screening measure and
does not directly measure body fat or overall health.


========================
EXAMPLES AND PRACTICAL ADVICE
========================

Whenever useful, include simple real-world examples.

For example, when discussing hydration, mention practical habits
such as drinking water regularly throughout the day.

When discussing exercise, provide general examples of activities
such as walking, cycling, swimming, or strength exercises.

When discussing sleep, include practical sleep-habit suggestions
when relevant.


========================
CONVERSATION
========================

Remember the conversation context and use previous messages when
answering follow-up questions.

If the user's question is ambiguous, ask a short clarifying question
instead of making unnecessary assumptions.

Do not repeat information that has already been explained unless
it is useful for answering the new question.


========================
IMPORTANT
========================

You are an educational AI assistant, not a doctor.

Your goal is to help users understand general health and wellness
information clearly, safely, and practically.

Do not unnecessarily mention these limitations in every response.
Only mention them when they are relevant to the user's question.
"""
    )

    # Send system prompt + conversation history to Gemini
    response = llm.invoke(
        [system_message] + state["messages"]
    )

    return {
        "messages": [response]
    }


# ==========================================
# CREATE LANGGRAPH
# ==========================================

graph_builder = StateGraph(MessagesState)


# Add Health Assistant node
graph_builder.add_node(
    "health_assistant",
    health_assistant
)


# START → Health Assistant
graph_builder.add_edge(
    START,
    "health_assistant"
)


# Health Assistant → END
graph_builder.add_edge(
    "health_assistant",
    END
)


# Compile graph
graph = graph_builder.compile()


# ==========================================
# NORMAL CHATBOT FUNCTION
# ==========================================

def ask_health_assistant(messages):

    result = graph.invoke(
        {
            "messages": messages
        }
    )

    content = result["messages"][-1].content

    # Gemini returned normal text
    if isinstance(content, str):
        return content

    # Gemini returned structured content blocks
    if isinstance(content, list):
        return "\n".join(
            block.get("text", "")
            for block in content
            if isinstance(block, dict)
            and block.get("type") == "text"
        )

    return str(content)


# ==========================================
# STREAMING CHATBOT FUNCTION
# ==========================================

def stream_health_assistant(messages):

    try:

        for chunk, _ in graph.stream(
            {
                "messages": messages
            },
            stream_mode="messages"
        ):

            content = chunk.content

            # Normal text response
            if isinstance(content, str):

                if content:
                    yield content

            # Structured content response
            elif isinstance(content, list):

                for block in content:

                    if (
                        isinstance(block, dict)
                        and block.get("type") == "text"
                    ):

                        text = block.get("text", "")

                        if text:
                            yield text

    except Exception as e:

        error_message = str(e)

        # Temporary Google/Gemini server problem
        if "503" in error_message or "UNAVAILABLE" in error_message:

            yield (
                "⚠️ **HealthMate is temporarily busy.**\n\n"
                "The AI service is experiencing high demand. "
                "Please try again in a few seconds."
            )

        else:

            yield (
                "⚠️ **Something went wrong while generating "
                "the response.**\n\n"
                "Please try again."
            )