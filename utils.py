def format_history(messages: list) -> str:
    """Convert messages list to readable transcript string for prompt injection."""
    lines = []
    name_map = {
        "kevin": "Kevin O'Leary", 
        "barbara": "Barbara Corcoran", 
        "mark": "Mark Cuban", 
        "founder": "Founder"
    }
    for m in messages:
        # Default to 'founder' if role not recognized (though it should be)
        role_name = name_map.get(m['role'], "System")
        lines.append(f"{role_name}: {m['content']}")
    return "\n".join(lines)

def format_currency(amount: int) -> str:
    """Format integer as $X,XXX,XXX"""
    return f"${amount:,}"

def calculate_valuation(funding_ask: int, equity_pct: int) -> int:
    """Calculate implied valuation from ask and equity percentage."""
    if equity_pct == 0:
        return 0
    return int((funding_ask / equity_pct) * 100)

def parse_decision(verdict_text: str) -> str:
    """Extract DEAL or NO DEAL from verdict text."""
    if "NO DEAL" in verdict_text.upper():
        return "NO DEAL"
    return "DEAL"
