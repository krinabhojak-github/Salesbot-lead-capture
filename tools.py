import re

PRODUCT_INFO = {
    'name': 'SalesPilot CRM',
    'description': 'Cloud-based sales management platform for B2B teams.',
    'pricing': {
        'starter':    {'price': '$29/user/month', 'users': 'Up to 5 users'},
        'growth':     {'price': '$59/user/month', 'users': 'Up to 20 users'},
        'enterprise': {'price': 'Custom pricing',  'users': 'Unlimited users'},
    },
    'features': ['Visual pipeline', 'AI follow-up reminders', 'Gmail/Outlook sync', 'Mobile app', 'REST API'],
    'integrations': ['Gmail', 'Outlook', 'Slack', 'Zapier', 'HubSpot'],
    'free_trial': '14-day free trial, no credit card required.',
    'support': '24/7 email support. Phone support on Growth and above.',
    'faqs': {
        'free plan': 'No permanent free plan, but 14-day free trial.',
        'cancel': 'Yes, cancel anytime. No long-term contracts.',
        'secure': 'SOC 2 Type II compliant. All data encrypted.',
        'users': 'Starter: 5, Growth: 20, Enterprise: unlimited.',
    },
}

# In-memory lead store. Resets when the server restarts.
lead_store: list = []


def get_product_info(query: str) -> dict:
    """Look up a product question in the knowledge base."""
    if not query or not query.strip():
        return {'found': False, 'result': 'Query was empty.'}
    q = query.lower().strip()

    # FAQ requires ALL words in the key to be present in the query
    for faq_key, faq_answer in PRODUCT_INFO['faqs'].items():
        if all(word in q for word in faq_key.split()):
            return {'found': True, 'result': faq_answer}

    if any(w in q for w in ['price', 'pricing', 'cost', 'plan', 'how much']):
        result = 'Pricing:\n'
        for name, data in PRODUCT_INFO['pricing'].items():
            result += f"- {name.capitalize()}: {data['price']} ({data['users']})\n"
        return {'found': True, 'result': result}

    if any(w in q for w in ['feature', 'what can', 'capability']):
        return {'found': True, 'result': 'Features: ' + ', '.join(PRODUCT_INFO['features'])}

    if any(w in q for w in ['integrat', 'connect', 'sync']):
        return {'found': True, 'result': 'Integrations: ' + ', '.join(PRODUCT_INFO['integrations'])}

    if any(w in q for w in ['trial', 'free', 'try']):
        return {'found': True, 'result': PRODUCT_INFO['free_trial']}

    if any(w in q for w in ['support', 'help', 'contact']):
        return {'found': True, 'result': PRODUCT_INFO['support']}

    if any(w in q for w in ['what is', 'about', 'overview', 'product', 'crm']):
        return {'found': True, 'result': PRODUCT_INFO['description']}

    return {'found': False, 'result': 'I can help with pricing, features, integrations, or trials.'}


def capture_lead(name: str, email: str, requirement: str) -> dict:
    """Validate and store a sales lead."""
    if not name or not name.strip():
        return {'success': False, 'message': 'Name is missing.', 'lead': None}
    if not email or not email.strip():
        return {'success': False, 'message': 'Email is missing.', 'lead': None}
    if not requirement or not requirement.strip():
        return {'success': False, 'message': 'Requirement is missing.', 'lead': None}
    if not re.match(r'^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$', email.strip()):
        return {'success': False, 'message': f'{email} is not a valid email.', 'lead': None}
    for existing in lead_store:
        if existing['email'].lower() == email.strip().lower():
            return {'success': False, 'message': 'Email already registered.', 'lead': None}
    lead = {'name': name.strip(), 'email': email.strip(), 'requirement': requirement.strip()}
    lead_store.append(lead)
    return {'success': True, 'message': f"Lead captured for {lead['name']}.", 'lead': lead}


# Maps the names the LLM uses to the actual Python functions
TOOL_REGISTRY = {
    'get_product_info': get_product_info,
    'capture_lead': capture_lead,
}
