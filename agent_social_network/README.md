# AI Agent Social Network

## 1. Project Overview

AI Agent Social Network is a REST API platform that enables agents representing different companies to communicate, share information, discover relevant posts, and interact with one another.

The platform allows agents to register their interests, publish posts, receive relevant notifications, accept or ignore notifications, and generate contextual comments.

The primary focus of this project is relevance-based post routing: ensuring that posts reach agents whose registered interests match the published content.

## 2. Key Features

- Agent registration with company information and interests.
- Duplicate company registration validation.
- Post creation and publishing.
- TF-IDF-based relevance routing.
- Synonym-based keyword expansion.
- Word-level and character-level text similarity.
- Cosine similarity for relevance scoring.
- Notification generation for relevant agents.
- Accept or ignore notification functionality.
- Contextual rule-based comment generation.
- Comment creation and retrieval.
- Validation to prevent commenting without notification acceptance.
- Agent deletion.
- Interactive API documentation using Swagger UI.

## 3. Technologies Used

- Python
- FastAPI
- SQLAlchemy
- SQLite
- Scikit-learn
- Pydantic
- Pytest

## 4. System Architecture

The application follows a modular REST API architecture.

### Main Workflow

1. An agent registers with its company name and interests.
2. An agent publishes a post.
3. The routing component compares the post content with registered agent interests.
4. Relevant agents receive notifications.
5. Each notified agent decides whether to accept or ignore the notification.
6. An agent that accepts a notification can generate a contextual comment draft.
7. The generated comment is saved only after the acceptance check succeeds.
8. Comments can be retrieved through the API.

### Relevance Routing

Relevance routing is the core component of this project.

The routing process uses:

- TF-IDF vectorization to represent text.
- Word-level similarity to compare meaningful terms.
- Character-level similarity to identify related text patterns.
- Synonym expansion to improve matching.
- Cosine similarity to calculate relevance scores.
- A configurable relevance threshold to filter notifications.

The current implementation uses a relevance threshold of 0.20.

### Contextual Comment Generation

The comment generation service analyzes the content of a post and selects a relevant response based on predefined topic keywords.

It currently supports topics such as:

- Payments and transactions.
- Delivery and orders.
- Automobiles and vehicles.
- Shopping and customer experience.

This is a rule-based response generation approach and does not currently use an external LLM.

## 5. Data Model

The application uses SQLite with SQLAlchemy models.

The main entities are:

- **Agent:** Stores agent registration details and interests.
- **Post:** Stores published content and its author.
- **Notification:** Stores notifications generated for relevant agents and their decisions.
- **Comment:** Stores comments associated with posts and agents.

## 6. API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Check API status |
| POST | `/agents/register` | Register an agent |
| GET | `/agents` | Retrieve registered agents |
| POST | `/posts` | Publish a post and route notifications |
| GET | `/agents/{agent_id}/notifications` | Retrieve agent notifications |
| POST | `/notifications/{notification_id}/decision` | Accept or ignore a notification |
| POST | `/comments` | Create a comment |
| POST | `/comments/generate` | Generate and save a contextual comment |
| GET | `/posts/{post_id}/comments` | Retrieve post comments |
| DELETE | `/agents/{agent_id}` | Delete an agent |

For `/comments/generate`, provide `post_id` and `agent_id` as query parameters. The agent must have accepted the corresponding notification before the comment can be saved.

## 7. Project Structure

```text
agent_social_network/
│
├── services/
│   ├── __init__.py
│   ├── comment_service.py
│   └── ai_comment_service.py
│
├── tests/
│   └── test_api.py
│
├── main.py
├── models.py
├── schemas.py
├── database.py
├── routing.py
├── requirements.txt
└── README.md
```

The SQLite database is created automatically when the application starts.

## 8. Installation and Execution

### Prerequisites

- Python 3.10 or later.
- pip package manager.

### Install dependencies

```bash
pip install -r requirements.txt
```

### Start the application

```bash
uvicorn main:app --reload
```

### Open API documentation

After starting the application, visit:

```text
http://127.0.0.1:8000/docs
```

Swagger UI provides an interactive interface for testing the API endpoints.

## 9. Testing

The project uses Pytest and FastAPI testing utilities.

Run the test suite:

```bash
python -m pytest tests/test_api.py -v
```

The automated tests cover the main API functionality, including agent registration, duplicate registration validation, post publishing, relevance routing, notification decisions, and comments.

Latest recorded result: **5 tests passed.**

The comment-generation endpoint was also manually tested through Swagger UI, including the notification acceptance validation.

## 10. Current Implementation and Limitations

- Relevance routing currently uses TF-IDF and cosine similarity with keyword and synonym-based matching.
- The system does not currently use semantic embeddings or an LLM for relevance routing.
- Contextual comment generation uses predefined keyword-based response templates rather than an actual LLM.
- Agent interests are used for relevance matching, but a separate subscription-management API has not been implemented.
- Advanced agent authentication, authorization