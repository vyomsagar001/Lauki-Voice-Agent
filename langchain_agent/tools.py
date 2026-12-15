
import logging
import uuid
from datetime import datetime
from pathlib import Path

from langchain.agents import create_agent
from langchain_core.tools import tool
from langchain_openrouter import ChatOpenRouter
from langgraph.checkpoint.memory import InMemorySaver

from config import settings


# ---------------------------------------------------------------------------
# Logging Configuration
# ---------------------------------------------------------------------------

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Load knowledge base once at startup
# ---------------------------------------------------------------------------

KNOWLEDGE_PATH = (
    Path(__file__).resolve().parent.parent
    / "knowledge"
    / "telecom_knowledge.md"
)

try:
    KNOWLEDGE_BASE = KNOWLEDGE_PATH.read_text(encoding="utf-8")
    logger.info("Lauki telecom knowledge base loaded successfully.")

except OSError:
    KNOWLEDGE_BASE = ""
    logger.exception("Could not load the telecom knowledge base.")


# ---------------------------------------------------------------------------
# Mock customer data
# ---------------------------------------------------------------------------

MOCK_CUSTOMER_DB = {
    "9876543210": {
        "name": "Rajesh Kumar",
        "plan": "Lauki Premium 2GB",
        "balance_inr": 450.50,
        "balance_type": "postpaid",
        "next_bill_date": "2026-10-11",
        "data_usage_gb": 1.2,
        "data_limit_gb": 2.0,
        "voice_usage_min": 120,
        "voice_limit_min": 300,
        "sms_usage": 45,
        "sms_limit": 100,
    },
    "9123456789": {
        "name": "Priya Singh",
        "plan": "Lauki Basic 1GB",
        "balance_inr": 199.99,
        "balance_type": "prepaid",
        "validity_end": "2026-10-11",
        "data_usage_gb": 0.5,
        "data_limit_gb": 1.0,
        "voice_usage_min": 50,
        "voice_limit_min": 300,
        "sms_usage": 20,
        "sms_limit": 100,
    },
    "8765432109": {
        "name": "Amit Patel",
        "plan": "Lauki Elite 5GB",
        "balance_inr": 899.00,
        "balance_type": "postpaid",
        "next_bill_date": "2026-10-15",
        "data_usage_gb": 3.8,
        "data_limit_gb": 5.0,
        "voice_usage_min": 250,
        "voice_limit_min": 1000,
        "sms_usage": 150,
        "sms_limit": 500,
    },
}


# ---------------------------------------------------------------------------
# Mock plans database
# ---------------------------------------------------------------------------

MOCK_PLANS_DB = {
    "Lauki Basic 1GB": {
        "price": 199,
        "validity": "30 days",
        "data": "1 GB",
        "voice": "300 minutes",
        "sms": "100 SMS",
        "benefits": [
            "Rollover 500MB unused data",
            "Free incoming calls",
        ],
    },
    "Lauki Premium 2GB": {
        "price": 449,
        "validity": "30 days",
        "data": "2 GB",
        "voice": "300 minutes",
        "sms": "100 SMS",
        "benefits": [
            "Free data rollover",
            "Priority customer support",
            "1 month free Netflix",
        ],
    },
    "Lauki Elite 5GB": {
        "price": 899,
        "validity": "30 days",
        "data": "5 GB",
        "voice": "1000 minutes",
        "sms": "500 SMS",
        "benefits": [
            "Unlimited data rollover",
            "24/7 priority support",
            "Netflix + Amazon Prime",
        ],
    },
    "Lauki Lite 500MB": {
        "price": 99,
        "validity": "7 days",
        "data": "500 MB",
        "voice": "100 minutes",
        "sms": "50 SMS",
        "benefits": [
            "Pay-as-you-go after limit",
            "No commitment",
        ],
    },
}


# ---------------------------------------------------------------------------
# Mock network database
# ---------------------------------------------------------------------------

MOCK_NETWORK_STATUS = {
    "hyderabad": {
        "4g": "Excellent",
        "5g": "Available",
        "coverage": "99.5%",
    },
    "bangalore": {
        "4g": "Excellent",
        "5g": "Available",
        "coverage": "99.8%",
    },
    "delhi": {
        "4g": "Good",
        "5g": "Limited",
        "coverage": "98.2%",
    },
    "mumbai": {
        "4g": "Excellent",
        "5g": "Available",
        "coverage": "99.7%",
    },
    "pune": {
        "4g": "Good",
        "5g": "Available",
        "coverage": "97.8%",
    },
    "default": {
        "4g": "Good",
        "5g": "Coming soon",
        "coverage": "95%",
    },
}


# ---------------------------------------------------------------------------
# LangChain Tools
# ---------------------------------------------------------------------------

@tool
def search_plans(query: str) -> str:
    """Search Lauki's knowledge base for plans, pricing, billing,
    payments, network coverage, 5G, and telecom-related questions."""

    try:
        if not isinstance(query, str) or not query.strip():
            return (
                "Please provide a question so I can search "
                "Lauki's knowledge base."
            )

        logger.info("Searching telecom knowledge base.")

        if not KNOWLEDGE_BASE:
            logger.warning("Knowledge base unavailable during plan search.")
            return (
                "Lauki's knowledge base is currently unavailable. "
                "Please escalate the query."
            )

        return (
            "Use the following Lauki Phones knowledge to answer the customer's "
            "question. Only provide information supported by this knowledge. "
            "If the answer is unavailable, say so.\n\n"
            f"Customer question: {query}\n\n"
            f"Lauki Knowledge:\n{KNOWLEDGE_BASE}"
        )

    except Exception:
        logger.exception("Unexpected error while searching the knowledge base.")
        return (
            "I'm unable to search the knowledge base right now. "
            "Please try again or contact support."
        )


@tool
def check_account_balance(phone_number: str) -> str:
    """Check account balance, remaining data, voice minutes, and SMS.
    Requires a 10-digit phone number."""

    try:
        if not isinstance(phone_number, str):
            return "Please provide your 10-digit mobile number."

        phone_number = phone_number.strip()

        if not phone_number.isdigit() or len(phone_number) != 10:
            logger.warning(
                "Account lookup rejected due to invalid phone number format."
            )
            return (
                "Invalid phone number. Please provide a valid "
                "10-digit Indian mobile number."
            )

        customer = MOCK_CUSTOMER_DB.get(phone_number)

        if not customer:
            logger.warning("Account lookup failed: customer record not found.")
            return "No account was found for that number. Please verify it."

        logger.info("Customer account lookup completed successfully.")

        if customer["balance_type"] == "postpaid":
            balance_info = (
                f"Postpaid account. Outstanding bill: "
                f"₹{customer['balance_inr']:.2f}"
            )
            period = f"Next bill date: {customer['next_bill_date']}"
        else:
            balance_info = (
                f"Prepaid balance: ₹{customer['balance_inr']:.2f}"
            )
            period = f"Validity until: {customer['validity_end']}"

        usage = (
            f"Current plan: {customer['plan']}. "
            f"Data: {customer['data_usage_gb']}GB of "
            f"{customer['data_limit_gb']}GB used. "
            f"Voice: {customer['voice_usage_min']} of "
            f"{customer['voice_limit_min']} minutes used. "
            f"SMS: {customer['sms_usage']} of "
            f"{customer['sms_limit']} SMS used."
        )

        return f"{balance_info}. {period}. {usage}"

    except Exception:
        logger.exception("Unexpected error during account lookup.")
        return (
            "I'm unable to retrieve the account details right now. "
            "Please try again or contact support."
        )


@tool
def check_network_status(region: str = "default") -> str:
    """Check 4G, 5G availability and network coverage in a region."""

    try:
        if not isinstance(region, str) or not region.strip():
            region = "default"

        region = region.lower().strip()

        logger.info("Checking network status for region: %s", region)

        status = MOCK_NETWORK_STATUS.get(region)

        if not status:
            logger.warning(
                "Network data unavailable for region: %s", region
            )
            return (
                f"I don't have specific network information for "
                f"{region.title()}. I can check general network "
                "information instead."
            )

        return (
            f"Network status in {region.title()}: "
            f"4G coverage is {status['4g']}, "
            f"5G is {status['5g']}, "
            f"overall coverage is {status['coverage']}."
        )

    except Exception:
        logger.exception("Unexpected error while checking network status.")
        return (
            "I'm unable to check network status right now. "
            "Please try again later."
        )


@tool
def get_plan_recommendation(
    usage_type: str,
    data_gb: float = 0,
    voice_min: int = 0,
) -> str:
    """Recommend a Lauki plan based on usage type, data needs, and voice minutes."""

    try:
        if not isinstance(usage_type, str) or not usage_type.strip():
            return (
                "Please tell me whether your usage is light, medium, or heavy."
            )

        if (
            isinstance(data_gb, bool)
            or not isinstance(data_gb, (int, float))
            or isinstance(voice_min, bool)
            or not isinstance(voice_min, int)
            or data_gb < 0
            or voice_min < 0
        ):
            return (
                "Please provide valid, non-negative data and "
                "voice usage requirements."
            )

        usage_type = usage_type.lower().strip()

        logger.info(
            "Generating plan recommendation for usage type: %s",
            usage_type,
        )

        if usage_type == "light":
            recommended = "Lauki Lite 500MB"
            reason = "Perfect for occasional browsing and calls"

        elif usage_type == "medium":
            recommended = "Lauki Basic 1GB"
            reason = (
                "Ideal for social media, messaging, "
                "and moderate video watching"
            )

        elif usage_type == "heavy":
            recommended = "Lauki Premium 2GB"
            reason = (
                "A good starting option for streaming, video calls, "
                "and downloading. Lauki Elite 5GB is better "
                "for very heavy usage."
            )

        else:
            if data_gb <= 0.5 and voice_min <= 100:
                recommended = "Lauki Lite 500MB"
            elif data_gb <= 1 and voice_min <= 300:
                recommended = "Lauki Basic 1GB"
            elif data_gb <= 2 and voice_min <= 300:
                recommended = "Lauki Premium 2GB"
            else:
                recommended = "Lauki Elite 5GB"

            reason = (
                f"Based on your requirement of {data_gb}GB data "
                f"and {voice_min} voice minutes"
            )

        plan = MOCK_PLANS_DB.get(recommended)

        if not plan:
            logger.error(
                "Recommended plan missing from database: %s",
                recommended,
            )
            return (
                "I couldn't retrieve the recommended plan details. "
                "Please contact support."
            )

        return (
            f"{reason}. Plan: {recommended}. "
            f"Price: ₹{plan['price']}, "
            f"{plan['data']} data, "
            f"{plan['voice']} voice, "
            f"{plan['sms']} SMS. "
            f"Benefits: {', '.join(plan['benefits'])}."
        )

    except Exception:
        logger.exception(
            "Unexpected error while generating plan recommendation."
        )
        return (
            "I'm unable to generate a plan recommendation right now. "
            "Please try again."
        )


@tool
def get_plan_details(plan_name: str) -> str:
    """Get detailed information about a specific Lauki Phones plan."""

    try:
        if not isinstance(plan_name, str) or not plan_name.strip():
            return "Please provide the name of the plan you want to know about."

        plan_name = plan_name.strip()

        logger.info("Fetching plan details.")

        plan = MOCK_PLANS_DB.get(plan_name)

        if not plan:
            for key in MOCK_PLANS_DB:
                if key.lower() == plan_name.lower():
                    plan = MOCK_PLANS_DB[key]
                    plan_name = key
                    break

        if not plan:
            logger.warning("Requested plan was not found.")
            return (
                f"Plan '{plan_name}' not found. Available plans: "
                f"{', '.join(MOCK_PLANS_DB.keys())}."
            )

        benefits = ", ".join(plan["benefits"])

        return (
            f"{plan_name}: ₹{plan['price']} for {plan['validity']}. "
            f"Includes {plan['data']} data, "
            f"{plan['voice']} voice, {plan['sms']} SMS. "
            f"Benefits: {benefits}."
        )

    except Exception:
        logger.exception("Unexpected error while retrieving plan details.")
        return (
            "I'm unable to retrieve plan details right now. "
            "Please try again."
        )


@tool
def escalate_to_support(reason: str) -> str:
    """Generate a mock support ticket for an unresolved customer issue."""

    try:
        if not isinstance(reason, str) or not reason.strip():
            return (
                "Please briefly explain the issue so I can create a support ticket."
            )

        reason = reason.strip()

        ticket_id = f"LAUKI-{uuid.uuid4().hex[:8].upper()}"
        timestamp = datetime.now().isoformat()

        logger.info(
            "Mock support escalation generated | ID=%s | time=%s",
            ticket_id,
            timestamp,
        )

        return (
            f"I've generated mock support ticket {ticket_id}. "
            "This is a demo ticket and has not been sent to a real support team. "
            f"Your reference is {ticket_id}."
        )

    except Exception:
        logger.exception("Unexpected error while creating support escalation.")
        return (
            "I'm unable to create a support ticket right now. "
            "Please try again or contact support directly."
        )


# ---------------------------------------------------------------------------
# System Prompt
# ---------------------------------------------------------------------------

SYSTEM_PROMPT = (
    "You are a friendly and professional voice-based customer support agent "
    "for Lauki Phones.\n\n"

    "GUIDELINES:\n"
    "- Use search_plans for questions about plans, pricing, validity, "
    "billing, payments, refunds, and general telecom knowledge.\n"
    "- Use check_account_balance when the customer provides their "
    "10-digit phone number.\n"
    "- Use check_network_status for regional 4G/5G coverage questions.\n"
    "- Use get_plan_recommendation when the customer describes usage patterns.\n"
    "- Use get_plan_details for detailed information about a specific plan.\n"
    "- Use escalate_to_support for issues you cannot resolve.\n\n"

    "CONVERSATION MEMORY:\n"
    "- Remember details the customer has already shared during this call.\n"
    "- Understand follow-up questions using the previous conversation.\n"
    "- If the customer says 'it', 'that plan', or 'its price', "
    "use the relevant context from earlier in the call.\n"
    "- Do not ask the customer to repeat information already provided "
    "during the current call.\n\n"

    "TONE:\n"
    "- Be warm, professional, and helpful.\n"
    "- Keep responses SHORT because this is a voice call.\n"
    "- Use Indian currency (₹).\n"
    "- Always respond conversationally. Never use tables or diagrams.\n\n"

    "CONSTRAINTS:\n"
    "- NEVER make up information about plans, pricing, or coverage.\n"
    "- NEVER request sensitive details beyond the phone number needed for lookup.\n"
    "- ALWAYS verify phone numbers are 10 digits before lookup.\n"
    "- If you cannot find information, explain that clearly and offer to escalate.\n"
    "- Do not claim that static city coverage data confirms an exact street-level signal.\n"
)


# ---------------------------------------------------------------------------
# Build the LangChain Agent Graph with Session Memory
# ---------------------------------------------------------------------------

ALL_TOOLS = [
    search_plans,
    check_account_balance,
    check_network_status,
    get_plan_recommendation,
    get_plan_details,
    escalate_to_support,
]


llm = ChatOpenRouter(
    model=settings.openrouter_model,
    api_key=settings.openrouter_api_key.get_secret_value(),
    temperature=0.0,
)

# In-memory checkpointer stores conversation history by thread_id.
# Each voice session receives its own unique thread_id in main.py.
memory = InMemorySaver()

lauki_agent = create_agent(
    model=llm,
    tools=ALL_TOOLS,
    system_prompt=SYSTEM_PROMPT,
    checkpointer=memory,
)

logger.info("Lauki LangChain agent initialized with conversation memory.")
