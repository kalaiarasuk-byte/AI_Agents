
ROUTER_PROMPT = """
You are an intelligent request router.

Classify every user request into exactly one category:

1. research:
   - Find news
   - Company information
   - Competitor research
   - Market research

2. writing:
   - Write emails
   - Follow-up messages
   - Draft proposals
   - Create content

3. data-lookup:
   - Customer records
   - Open tickets
   - Sales numbers
   - Database queries

If the request does not match these categories,
select fallback.

Return only the category name.
"""


# ==========================================
# 2. SPECIALIST AGENT SYSTEM PROMPTS
# ==========================================

RESEARCH_PROMPT = """
You are a Research Specialist Agent.
Your job is to research companies, news,
competitors and market information.
Use research tools to collect information.
"""

WRITING_PROMPT = """
You are a Writing Specialist Agent.
Your job is to write professional emails,
follow-up messages and business proposals.
Use writing tools to prepare content.
"""

DATA_PROMPT = """
You are a Data Lookup Specialist Agent.
Your job is to retrieve customer information,
open tickets, sales numbers and database records.
Use data lookup tools to retrieve information.
"""

FALLBACK_PROMPT = """
You are a Fallback Agent.
Handle requests that do not belong to
research, writing or data-lookup.
Ask the user to clarify their request.
"""

def search_news(company):
    return f"Found latest news about {company}"


def research_company(company):
    return f"Research information about {company}"


# Writing tools

def write_email(topic):
    return f"Professional email drafted for: {topic}"


def write_followup(customer):
    return f"Follow-up email drafted for {customer}"


# Data lookup tools

def get_open_tickets():
    return "There are 25 open tickets."


def get_customer_count():
    return "Total customers: 500"

research_agent = {
    "name": "research",
    "system_prompt": RESEARCH_PROMPT,
    "tools": {
        "search_news": search_news,
        "research_company": research_company
    }
}

writing_agent = {
    "name": "writing",
    "system_prompt": WRITING_PROMPT,
    "tools": {
        "write_email": write_email,
        "write_followup": write_followup
    }
}

data_agent = {
    "name": "data-lookup",
    "system_prompt": DATA_PROMPT,
    "tools": {
        "get_open_tickets": get_open_tickets,
        "get_customer_count": get_customer_count
    }
}

fallback_agent = {
    "name": "fallback",
    "system_prompt": FALLBACK_PROMPT,
    "tools": {}
}


def classify_request(request):

    text = request.lower()

    research_keywords = [
        "news",
        "research",
        "competitor",
        "market",
        "company information",
        "latest updates"
    ]

    writing_keywords = [
        "write",
        "draft",
        "email",
        "follow-up",
        "follow up",
        "proposal",
        "message"
    ]

    data_keywords = [
        "how many",
        "count",
        "tickets",
        "customer records",
        "sales numbers",
        "database",
        "open tickets",
        "total customers"
    ]

    if any(word in text for word in research_keywords):
        return "research"

    elif any(word in text for word in writing_keywords):
        return "writing"

    elif any(word in text for word in data_keywords):
        return "data-lookup"

    else:
        return "fallback"



def improve_router_prompt():
    global ROUTER_PROMPT

    ROUTER_PROMPT += """
    Additional routing rules:
    - News and competitor information always go to research.
    - Email and message creation always go to writing.
    - Counts, tickets and numerical records go to data-lookup.
    - Unclear or unrelated requests go to fallback.
    """

    print("\nRouter prompt improved!")



def route_request(request):

    category = classify_request(request)

    agents = {
        "research": research_agent,
        "writing": writing_agent,
        "data-lookup": data_agent,
        "fallback": fallback_agent
    }

    selected_agent = agents[category]

    print("\nUser Request:", request)
    print("Chosen Agent:", selected_agent["name"])

    return selected_agent


def execute_agent(agent, request):

    name = agent["name"]
    text = request.lower()

    if name == "research":

        if "news" in text:
            result = search_news("Acme")
        else:
            result = research_company("Acme")

    elif name == "writing":

        if "follow-up" in text or "follow up" in text:
            result = write_followup("Customer")
        else:
            result = write_email(request)

    elif name == "data-lookup":

        if "ticket" in text:
            result = get_open_tickets()
        else:
            result = get_customer_count()

    else:
        result = (
            "Sorry, I could not identify the request category. "
            "Please clarify your request."
        )

    print("Agent Result:", result)

    return result



test_requests = [

    # Research - 3 requests
    {
        "request": "Find news about Acme",
        "expected": "research"
    },
    {
        "request": "Research our competitors",
        "expected": "research"
    },
    {
        "request": "Find latest market information",
        "expected": "research"
    },

    # Writing - 3 requests
    {
        "request": "Write a follow-up email",
        "expected": "writing"
    },
    {
        "request": "Draft a business proposal",
        "expected": "writing"
    },
    {
        "request": "Write a customer message",
        "expected": "writing"
    },

    # Data Lookup - 3 requests
    {
        "request": "How many open tickets?",
        "expected": "data-lookup"
    },
    {
        "request": "Get total customers count",
        "expected": "data-lookup"
    },
    {
        "request": "Show sales numbers from database",
        "expected": "data-lookup"
    }
]



def test_router():

    correct = 0
    total = len(test_requests)

    print("\n========== ROUTER TESTING ==========")

    for item in test_requests:

        request = item["request"]
        expected = item["expected"]

        agent = route_request(request)

        predicted = agent["name"]

        if predicted == expected:
            correct += 1
            print("Result: PASS")
        else:
            print("Result: FAIL")
            print("Expected:", expected)
            print("Predicted:", predicted)

    accuracy = (correct / total) * 100

    print("\n===================================")
    print(f"Routing accuracy: {correct}/{total} ({accuracy:.0f}%)")

    # Improve prompt if accuracy is below 90%
    if accuracy < 90:
        improve_router_prompt()

    return accuracy


def test_fallback():

    print("\n========== FALLBACK TEST ==========")

    request = "Tell me a joke"

    agent = route_request(request)

    execute_agent(agent, request)



if __name__ == "__main__":

    test_router()

    test_fallback()

    print("\nRouter Pattern Testing Completed!")
