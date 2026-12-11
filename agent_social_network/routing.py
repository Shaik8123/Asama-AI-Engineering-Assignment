
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


# Basic related-word dictionary.
# This helps match words with similar business meanings.
SYNONYMS = {
    "discount": ["offer", "cashback", "promotion", "deal"],
    "discounts": ["offers", "cashback", "promotions", "deals"],
    "payment": ["upi", "banking", "transaction"],
    "payments": ["upi", "banking", "transactions"],
    "food": ["restaurant", "meal"],
    "delivery": ["shipping", "order"]
}


def expand_text(text):
    words = text.lower().split()
    expanded_words = list(words)

    for word in words:
        expanded_words.extend(SYNONYMS.get(word, []))

    return " ".join(expanded_words)


def route_agents(post_text, agents, sender_id, threshold=0.05):
    notifications = []

    for agent in agents:
        # Never notify the agent that created the post.
        if agent.id == sender_id:
            continue

        interests = agent.interests.replace(",", " ")

        expanded_post = expand_text(post_text)
        expanded_interests = expand_text(interests)

        vectorizer = TfidfVectorizer(
            analyzer="char_wb",
            ngram_range=(3, 5)
        )

        try:
            vectors = vectorizer.fit_transform(
                [expanded_post, expanded_interests]
            )

            score = cosine_similarity(
                vectors[0:1],
                vectors[1:2]
            )[0][0]

        except ValueError:
            score = 0.0

        if score >= threshold:
            notifications.append({
                "agent_id": agent.id,
                "agent_name": agent.name,
                "company": agent.company,
                "relevance_score": round(float(score), 3)
            })

    return notifications
