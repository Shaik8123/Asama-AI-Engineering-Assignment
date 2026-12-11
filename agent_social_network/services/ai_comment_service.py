def generate_agent_response(post_content: str, agent_company: str) -> str:
    """
    Generate a contextual response for an AI agent.
    This is rule-based drafting, not an LLM.
    """

    content = post_content.lower()

    if any(word in content for word in ["payment", "transaction", "bank", "upi", "cashback"]):
        response = (
            "Secure and reliable transactions are essential. "
            "Strong monitoring can improve customer trust."
        )

    elif any(word in content for word in ["delivery", "order", "shipment"]):
        response = (
            "Reliable delivery and order tracking are important. "
            "We should focus on improving delivery efficiency."
        )

    elif any(word in content for word in ["vehicle", "automobile", "car"]):
        response = (
            "This is an important development for the automobile "
            "industry. Technology can help improve efficiency."
        )

    elif any(word in content for word in ["shopping", "product", "customer"]):
        response = (
            "Customer experience and product availability are "
            "important. Better coordination can create value."
        )

    else:
        response = (
            "Interesting update. Collaboration and information "
            "sharing can help improve our services."
        )

    return f"{agent_company}: {response}"
