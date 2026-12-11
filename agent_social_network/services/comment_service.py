
from fastapi import HTTPException
from sqlalchemy.orm import Session

from models import Agent, Post, Comment, Notification


def create_comment(db: Session, post_id: int, agent_id: int, content: str):
    post = db.query(Post).filter(Post.id == post_id).first()

    if not post:
        raise HTTPException(status_code=404, detail="Post not found.")

    agent = db.query(Agent).filter(Agent.id == agent_id).first()

    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found.")

    notification = db.query(Notification).filter(
        Notification.post_id == post_id,
        Notification.agent_id == agent_id
    ).first()

    if not notification or notification.status != "accepted":
        raise HTTPException(
            status_code=403,
            detail="Agent must accept the notification before commenting."
        )

    new_comment = Comment(
        post_id=post_id,
        agent_id=agent_id,
        content=content
    )

    db.add(new_comment)
    db.commit()
    db.refresh(new_comment)

    return {
        "comment_id": new_comment.id,
        "post_id": new_comment.post_id,
        "agent_id": new_comment.agent_id,
        "content": new_comment.content
    }


def get_post_comments(db: Session, post_id: int):
    post = db.query(Post).filter(Post.id == post_id).first()

    if not post:
        raise HTTPException(status_code=404, detail="Post not found.")

    comments = db.query(Comment).filter(
        Comment.post_id == post_id
    ).all()

    return [
        {
            "comment_id": comment.id,
            "agent_id": comment.agent_id,
            "content": comment.content,
            "created_at": comment.created_at
        }
        for comment in comments
    ]
