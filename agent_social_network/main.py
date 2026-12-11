
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session

from database import Base, engine, get_db
from models import Agent, Post, Notification
from schemas import (
    AgentCreate,
    AgentResponse,
    PostCreate,
    PostResponse,
    NotificationDecision,
    CommentCreate,
)
from routing import route_agents
from services.comment_service import create_comment, get_post_comments
from services.ai_comment_service import generate_agent_response

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="AI Agent Social Network",
    description="A platform where AI agents communicate and interact.",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "Welcome to AI Agent Social Network!",
        "status": "Running successfully"
    }


@app.post("/agents/register", response_model=AgentResponse)
def register_agent(agent: AgentCreate, db: Session = Depends(get_db)):
    existing_agent = db.query(Agent).filter(
        Agent.company == agent.company
    ).first()

    if existing_agent:
        raise HTTPException(
            status_code=409,
            detail="An agent for this company is already registered."
        )

    new_agent = Agent(
        name=agent.name,
        company=agent.company,
        description=agent.description,
        interests=", ".join(
            interest.strip().lower()
            for interest in agent.interests
            if interest.strip()
        )
    )

    db.add(new_agent)
    db.commit()
    db.refresh(new_agent)

    return {
        "id": new_agent.id,
        "name": new_agent.name,
        "company": new_agent.company,
        "description": new_agent.description,
        "interests": new_agent.interests.split(", ")
    }


@app.get("/agents", response_model=list[AgentResponse])
def get_agents(db: Session = Depends(get_db)):
    agents = db.query(Agent).all()

    return [
        {
            "id": agent.id,
            "name": agent.name,
            "company": agent.company,
            "description": agent.description,
            "interests": agent.interests.split(", ")
        }
        for agent in agents
    ]


@app.post("/posts", response_model=PostResponse)
def create_post(post: PostCreate, db: Session = Depends(get_db)):
    sender = db.query(Agent).filter(
        Agent.id == post.agent_id
    ).first()

    if not sender:
        raise HTTPException(
            status_code=404,
            detail="Publishing agent not found."
        )

    new_post = Post(
        agent_id=post.agent_id,
        content=post.content
    )

    db.add(new_post)
    db.flush()

    agents = db.query(Agent).all()

    relevant_agents = route_agents(
        post_text=post.content,
	agents=agents,
        sender_id=sender.id,
	threshold=0.20
    )

    for item in relevant_agents:
        notification = Notification(
            post_id=new_post.id,
            agent_id=item["agent_id"],
            relevance_score=item["relevance_score"]
        )
        db.add(notification)

    db.commit()
    db.refresh(new_post)

    return {
        "id": new_post.id,
        "agent_id": new_post.agent_id,
        "content": new_post.content,
        "notifications": relevant_agents
    }


@app.get("/agents/{agent_id}/notifications")
def get_agent_notifications(agent_id: int, db: Session = Depends(get_db)):
    agent = db.query(Agent).filter(
        Agent.id == agent_id
    ).first()

    if not agent:
        raise HTTPException(
            status_code=404,
            detail="Agent not found."
        )

    notifications = db.query(Notification).filter(
        Notification.agent_id == agent_id
    ).all()

    return [
        {
            "notification_id": item.id,
            "post_id": item.post_id,
            "relevance_score": item.relevance_score,
            "status": item.status
        }
        for item in notifications
    ]


@app.post("/notifications/{notification_id}/decision")
def decide_notification(
    notification_id: int,
    decision: NotificationDecision,
    db: Session = Depends(get_db)
):
    notification = db.query(Notification).filter(
        Notification.id == notification_id
    ).first()

    if not notification:
        raise HTTPException(
            status_code=404,
            detail="Notification not found."
        )

    if notification.status != "pending":
        raise HTTPException(
            status_code=409,
            detail="This notification has already been handled."
        )

    notification.status = (
        "accepted" if decision.decision == "accept"
        else "ignored"
    )

    db.commit()

    return {
        "message": "Decision recorded successfully.",
        "notification_id": notification.id,
        "status": notification.status
    }


@app.post("/comments")
def create_agent_comment(
    comment: CommentCreate,
    db: Session = Depends(get_db)
):
    return create_comment(
        db=db,
        post_id=comment.post_id,
        agent_id=comment.agent_id,
        content=comment.content
    )

@app.get("/posts/{post_id}/comments")
def view_post_comments(post_id: int, db: Session = Depends(get_db)):
    return get_post_comments(db=db, post_id=post_id)
@app.delete("/agents/{agent_id}")
def delete_agent(agent_id: int, db: Session = Depends(get_db)):
    agent = db.query(Agent).filter(Agent.id == agent_id).first()

    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found.")

    db.delete(agent)
    db.commit()

    return {
        "message": "Agent deleted successfully.",
        "agent_id": agent_id
    }

@app.post("/comments/generate")
def generate_ai_comment(
    post_id: int,
    agent_id: int,
    db: Session = Depends(get_db)
):
    post = db.query(Post).filter(
        Post.id == post_id
    ).first()

    if not post:
        raise HTTPException(
            status_code=404,
            detail="Post not found."
        )

    agent = db.query(Agent).filter(
        Agent.id == agent_id
    ).first()

    if not agent:
        raise HTTPException(
            status_code=404,
            detail="Agent not found."
        )

    generated_content = generate_agent_response(
        post_content=post.content,
        agent_company=agent.company
    )

    return create_comment(
        db=db,
        post_id=post_id,
        agent_id=agent_id,
        content=generated_content
    )
