from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_study_plans(
    request: Request,
    db: Session,
):

    query = db.query(models.StudyPlans)

    study_plans_all = query.all()
    study_plans_all = (
        [new_data.to_dict() for new_data in study_plans_all]
        if study_plans_all
        else study_plans_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"study_plans_all": study_plans_all},
    }
    return res


async def get_subscription_plans(
    request: Request,
    db: Session,
):

    query = db.query(models.SubscriptionPlans)

    subscription_plans_all = query.all()
    subscription_plans_all = (
        [new_data.to_dict() for new_data in subscription_plans_all]
        if subscription_plans_all
        else subscription_plans_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subscription_plans_all": subscription_plans_all},
    }
    return res


async def get_subscription_plans_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SubscriptionPlans)
    query = query.filter(and_(models.SubscriptionPlans.id == id))

    subscription_plans_one = query.first()

    subscription_plans_one = (
        (
            subscription_plans_one.to_dict()
            if hasattr(subscription_plans_one, "to_dict")
            else vars(subscription_plans_one)
        )
        if subscription_plans_one
        else subscription_plans_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subscription_plans_one": subscription_plans_one},
    }
    return res


async def post_subscription_plans(
    request: Request,
    db: Session,
    raw_data: schemas.PostSubscriptionPlans,
):
    plan_key: str = raw_data.plan_key
    title: str = raw_data.title
    price: float = raw_data.price
    duration_days: Union[int, float] = raw_data.duration_days
    max_mtp_per_month: Union[int, float] = raw_data.max_mtp_per_month
    has_full_analytics: Union[int, float] = raw_data.has_full_analytics
    has_offline_access: Union[int, float] = raw_data.has_offline_access
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "price": price,
        "title": title,
        "plan_key": plan_key,
        "created_at_dt": created_at_dt,
        "duration_days": duration_days,
        "max_mtp_per_month": max_mtp_per_month,
        "has_full_analytics": has_full_analytics,
        "has_offline_access": has_offline_access,
    }
    new_subscription_plans = models.SubscriptionPlans(**record_to_be_added)
    db.add(new_subscription_plans)
    db.commit()
    db.refresh(new_subscription_plans)
    subscription_plans_inserted_record = new_subscription_plans.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "subscription_plans_inserted_record": subscription_plans_inserted_record
        },
    }
    return res


async def put_subscription_plans_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSubscriptionPlansId,
):
    id: str = raw_data.id
    plan_key: str = raw_data.plan_key
    title: str = raw_data.title
    price: float = raw_data.price
    duration_days: Union[int, float] = raw_data.duration_days
    max_mtp_per_month: Union[int, float] = raw_data.max_mtp_per_month
    has_full_analytics: Union[int, float] = raw_data.has_full_analytics
    has_offline_access: Union[int, float] = raw_data.has_offline_access
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.SubscriptionPlans)
    query = query.filter(and_(models.SubscriptionPlans.id == id))
    subscription_plans_edited_record = query.first()

    if subscription_plans_edited_record:
        for key, value in {
            "id": id,
            "price": price,
            "title": title,
            "plan_key": plan_key,
            "created_at_dt": created_at_dt,
            "duration_days": duration_days,
            "max_mtp_per_month": max_mtp_per_month,
            "has_full_analytics": has_full_analytics,
            "has_offline_access": has_offline_access,
        }.items():
            setattr(subscription_plans_edited_record, key, value)

        db.commit()

        db.refresh(subscription_plans_edited_record)

        subscription_plans_edited_record = (
            subscription_plans_edited_record.to_dict()
            if hasattr(subscription_plans_edited_record, "to_dict")
            else vars(subscription_plans_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subscription_plans_edited_record": subscription_plans_edited_record},
    }
    return res


async def post_mtp_questions(
    request: Request,
    db: Session,
    raw_data: schemas.PostMtpQuestions,
):
    mtp_id: Union[int, float] = raw_data.mtp_id
    question_id: Union[int, float] = raw_data.question_id
    section_label: str = raw_data.section_label
    sort_order: Union[int, float] = raw_data.sort_order

    record_to_be_added = {
        "mtp_id": mtp_id,
        "sort_order": sort_order,
        "question_id": question_id,
        "section_label": section_label,
    }
    new_mtp_questions = models.MtpQuestions(**record_to_be_added)
    db.add(new_mtp_questions)
    db.commit()
    db.refresh(new_mtp_questions)
    mtp_questions_inserted_record = new_mtp_questions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"mtp_questions_inserted_record": mtp_questions_inserted_record},
    }
    return res


async def delete_subscription_plans_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SubscriptionPlans)
    query = query.filter(and_(models.SubscriptionPlans.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        subscription_plans_deleted = record_to_delete.to_dict()
    else:
        subscription_plans_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subscription_plans_deleted": subscription_plans_deleted},
    }
    return res


async def get_mtp_attempts(
    request: Request,
    db: Session,
):

    query = db.query(models.MtpAttempts)

    mtp_attempts_all = query.all()
    mtp_attempts_all = (
        [new_data.to_dict() for new_data in mtp_attempts_all]
        if mtp_attempts_all
        else mtp_attempts_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"mtp_attempts_all": mtp_attempts_all},
    }
    return res


async def get_mtp_attempts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MtpAttempts)
    query = query.filter(and_(models.MtpAttempts.id == id))

    mtp_attempts_one = query.first()

    mtp_attempts_one = (
        (
            mtp_attempts_one.to_dict()
            if hasattr(mtp_attempts_one, "to_dict")
            else vars(mtp_attempts_one)
        )
        if mtp_attempts_one
        else mtp_attempts_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"mtp_attempts_one": mtp_attempts_one},
    }
    return res


async def post_mtp_attempts(
    request: Request,
    db: Session,
    raw_data: schemas.PostMtpAttempts,
):
    user_id: Union[int, float] = raw_data.user_id
    mtp_id: Union[int, float] = raw_data.mtp_id
    started_at_dt: str = convert_to_datetime(raw_data.started_at_dt)
    submitted_at_dt: str = convert_to_datetime(raw_data.submitted_at_dt)
    is_auto_submitted: Union[int, float] = raw_data.is_auto_submitted
    total_score: float = raw_data.total_score
    total_marks: Union[int, float] = raw_data.total_marks
    accuracy_percent: float = raw_data.accuracy_percent
    time_spent_seconds: Union[int, float] = raw_data.time_spent_seconds
    status: str = raw_data.status

    record_to_be_added = {
        "mtp_id": mtp_id,
        "status": status,
        "user_id": user_id,
        "total_marks": total_marks,
        "total_score": total_score,
        "started_at_dt": started_at_dt,
        "submitted_at_dt": submitted_at_dt,
        "accuracy_percent": accuracy_percent,
        "is_auto_submitted": is_auto_submitted,
        "time_spent_seconds": time_spent_seconds,
    }
    new_mtp_attempts = models.MtpAttempts(**record_to_be_added)
    db.add(new_mtp_attempts)
    db.commit()
    db.refresh(new_mtp_attempts)
    mtp_attempts_inserted_record = new_mtp_attempts.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"mtp_attempts_inserted_record": mtp_attempts_inserted_record},
    }
    return res


async def put_mtp_questions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMtpQuestionsId,
):
    id: str = raw_data.id
    mtp_id: Union[int, float] = raw_data.mtp_id
    question_id: Union[int, float] = raw_data.question_id
    section_label: str = raw_data.section_label
    sort_order: Union[int, float] = raw_data.sort_order

    query = db.query(models.MtpQuestions)
    query = query.filter(and_(models.MtpQuestions.id == id))
    mtp_questions_edited_record = query.first()

    if mtp_questions_edited_record:
        for key, value in {
            "id": id,
            "mtp_id": mtp_id,
            "sort_order": sort_order,
            "question_id": question_id,
            "section_label": section_label,
        }.items():
            setattr(mtp_questions_edited_record, key, value)

        db.commit()

        db.refresh(mtp_questions_edited_record)

        mtp_questions_edited_record = (
            mtp_questions_edited_record.to_dict()
            if hasattr(mtp_questions_edited_record, "to_dict")
            else vars(mtp_questions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"mtp_questions_edited_record": mtp_questions_edited_record},
    }
    return res


async def put_mtp_attempts_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMtpAttemptsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    mtp_id: Union[int, float] = raw_data.mtp_id
    started_at_dt: str = convert_to_datetime(raw_data.started_at_dt)
    submitted_at_dt: str = convert_to_datetime(raw_data.submitted_at_dt)
    is_auto_submitted: Union[int, float] = raw_data.is_auto_submitted
    total_score: float = raw_data.total_score
    total_marks: Union[int, float] = raw_data.total_marks
    accuracy_percent: float = raw_data.accuracy_percent
    time_spent_seconds: Union[int, float] = raw_data.time_spent_seconds
    status: str = raw_data.status

    query = db.query(models.MtpAttempts)
    query = query.filter(and_(models.MtpAttempts.id == id))
    mtp_attempts_edited_record = query.first()

    if mtp_attempts_edited_record:
        for key, value in {
            "id": id,
            "mtp_id": mtp_id,
            "status": status,
            "user_id": user_id,
            "total_marks": total_marks,
            "total_score": total_score,
            "started_at_dt": started_at_dt,
            "submitted_at_dt": submitted_at_dt,
            "accuracy_percent": accuracy_percent,
            "is_auto_submitted": is_auto_submitted,
            "time_spent_seconds": time_spent_seconds,
        }.items():
            setattr(mtp_attempts_edited_record, key, value)

        db.commit()

        db.refresh(mtp_attempts_edited_record)

        mtp_attempts_edited_record = (
            mtp_attempts_edited_record.to_dict()
            if hasattr(mtp_attempts_edited_record, "to_dict")
            else vars(mtp_attempts_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"mtp_attempts_edited_record": mtp_attempts_edited_record},
    }
    return res


async def delete_mtp_attempts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MtpAttempts)
    query = query.filter(and_(models.MtpAttempts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        mtp_attempts_deleted = record_to_delete.to_dict()
    else:
        mtp_attempts_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"mtp_attempts_deleted": mtp_attempts_deleted},
    }
    return res


async def get_pyq_attempts(
    request: Request,
    db: Session,
):

    query = db.query(models.PyqAttempts)

    pyq_attempts_all = query.all()
    pyq_attempts_all = (
        [new_data.to_dict() for new_data in pyq_attempts_all]
        if pyq_attempts_all
        else pyq_attempts_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"pyq_attempts_all": pyq_attempts_all},
    }
    return res


async def get_pyq_attempts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PyqAttempts)
    query = query.filter(and_(models.PyqAttempts.id == id))

    pyq_attempts_one = query.first()

    pyq_attempts_one = (
        (
            pyq_attempts_one.to_dict()
            if hasattr(pyq_attempts_one, "to_dict")
            else vars(pyq_attempts_one)
        )
        if pyq_attempts_one
        else pyq_attempts_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"pyq_attempts_one": pyq_attempts_one},
    }
    return res


async def post_pyq_attempts(
    request: Request,
    db: Session,
    raw_data: schemas.PostPyqAttempts,
):
    user_id: Union[int, float] = raw_data.user_id
    question_id: Union[int, float] = raw_data.question_id
    selected_answer: str = raw_data.selected_answer
    is_correct: Union[int, float] = raw_data.is_correct
    time_spent_seconds: Union[int, float] = raw_data.time_spent_seconds
    attempted_at_dt: str = convert_to_datetime(raw_data.attempted_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "is_correct": is_correct,
        "question_id": question_id,
        "attempted_at_dt": attempted_at_dt,
        "selected_answer": selected_answer,
        "time_spent_seconds": time_spent_seconds,
    }
    new_pyq_attempts = models.PyqAttempts(**record_to_be_added)
    db.add(new_pyq_attempts)
    db.commit()
    db.refresh(new_pyq_attempts)
    pyq_attempts_inserted_record = new_pyq_attempts.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"pyq_attempts_inserted_record": pyq_attempts_inserted_record},
    }
    return res


async def put_pyq_attempts_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPyqAttemptsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    question_id: Union[int, float] = raw_data.question_id
    selected_answer: str = raw_data.selected_answer
    is_correct: Union[int, float] = raw_data.is_correct
    time_spent_seconds: Union[int, float] = raw_data.time_spent_seconds
    attempted_at_dt: str = convert_to_datetime(raw_data.attempted_at_dt)

    query = db.query(models.PyqAttempts)
    query = query.filter(and_(models.PyqAttempts.id == id))
    pyq_attempts_edited_record = query.first()

    if pyq_attempts_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "is_correct": is_correct,
            "question_id": question_id,
            "attempted_at_dt": attempted_at_dt,
            "selected_answer": selected_answer,
            "time_spent_seconds": time_spent_seconds,
        }.items():
            setattr(pyq_attempts_edited_record, key, value)

        db.commit()

        db.refresh(pyq_attempts_edited_record)

        pyq_attempts_edited_record = (
            pyq_attempts_edited_record.to_dict()
            if hasattr(pyq_attempts_edited_record, "to_dict")
            else vars(pyq_attempts_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"pyq_attempts_edited_record": pyq_attempts_edited_record},
    }
    return res


async def delete_pyq_attempts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PyqAttempts)
    query = query.filter(and_(models.PyqAttempts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        pyq_attempts_deleted = record_to_delete.to_dict()
    else:
        pyq_attempts_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"pyq_attempts_deleted": pyq_attempts_deleted},
    }
    return res


async def get_questions(
    request: Request,
    db: Session,
):

    query = db.query(models.Questions)

    questions_all = query.all()
    questions_all = (
        [new_data.to_dict() for new_data in questions_all]
        if questions_all
        else questions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"questions_all": questions_all},
    }
    return res


async def get_questions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Questions)
    query = query.filter(and_(models.Questions.id == id))

    questions_one = query.first()

    questions_one = (
        (
            questions_one.to_dict()
            if hasattr(questions_one, "to_dict")
            else vars(questions_one)
        )
        if questions_one
        else questions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"questions_one": questions_one},
    }
    return res


async def delete_mtp_questions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MtpQuestions)
    query = query.filter(and_(models.MtpQuestions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        mtp_questions_deleted = record_to_delete.to_dict()
    else:
        mtp_questions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"mtp_questions_deleted": mtp_questions_deleted},
    }
    return res


async def post_questions(
    request: Request,
    db: Session,
    raw_data: schemas.PostQuestions,
):
    paper_id: Union[int, float] = raw_data.paper_id
    chapter_id: Union[int, float] = raw_data.chapter_id
    topic_id: Union[int, float] = raw_data.topic_id
    chapter: str = raw_data.chapter
    topic: str = raw_data.topic
    source_type: str = raw_data.source_type
    question_format: str = raw_data.question_format
    question_text: str = raw_data.question_text
    options: str = raw_data.options
    correct_answer: str = raw_data.correct_answer
    explanation: str = raw_data.explanation
    difficulty_level: str = raw_data.difficulty_level
    marks: float = raw_data.marks
    pyq_year: Union[int, float] = raw_data.pyq_year
    pyq_attempt: str = convert_to_datetime(raw_data.pyq_attempt)
    icai_source_reference: str = raw_data.icai_source_reference
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "marks": marks,
        "topic": topic,
        "chapter": chapter,
        "options": options,
        "paper_id": paper_id,
        "pyq_year": pyq_year,
        "topic_id": topic_id,
        "is_active": is_active,
        "chapter_id": chapter_id,
        "explanation": explanation,
        "pyq_attempt": pyq_attempt,
        "source_type": source_type,
        "created_at_dt": created_at_dt,
        "question_text": question_text,
        "updated_at_dt": updated_at_dt,
        "correct_answer": correct_answer,
        "question_format": question_format,
        "difficulty_level": difficulty_level,
        "icai_source_reference": icai_source_reference,
    }
    new_questions = models.Questions(**record_to_be_added)
    db.add(new_questions)
    db.commit()
    db.refresh(new_questions)
    questions_inserted_record = new_questions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"questions_inserted_record": questions_inserted_record},
    }
    return res


async def put_questions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutQuestionsId,
):
    id: str = raw_data.id
    paper_id: Union[int, float] = raw_data.paper_id
    chapter_id: Union[int, float] = raw_data.chapter_id
    topic_id: Union[int, float] = raw_data.topic_id
    chapter: str = raw_data.chapter
    topic: str = raw_data.topic
    source_type: str = raw_data.source_type
    question_format: str = raw_data.question_format
    question_text: str = raw_data.question_text
    options: str = raw_data.options
    correct_answer: str = raw_data.correct_answer
    explanation: str = raw_data.explanation
    difficulty_level: str = raw_data.difficulty_level
    marks: float = raw_data.marks
    pyq_year: Union[int, float] = raw_data.pyq_year
    pyq_attempt: str = convert_to_datetime(raw_data.pyq_attempt)
    icai_source_reference: str = raw_data.icai_source_reference
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Questions)
    query = query.filter(and_(models.Questions.id == id))
    questions_edited_record = query.first()

    if questions_edited_record:
        for key, value in {
            "id": id,
            "marks": marks,
            "topic": topic,
            "chapter": chapter,
            "options": options,
            "paper_id": paper_id,
            "pyq_year": pyq_year,
            "topic_id": topic_id,
            "is_active": is_active,
            "chapter_id": chapter_id,
            "explanation": explanation,
            "pyq_attempt": pyq_attempt,
            "source_type": source_type,
            "created_at_dt": created_at_dt,
            "question_text": question_text,
            "updated_at_dt": updated_at_dt,
            "correct_answer": correct_answer,
            "question_format": question_format,
            "difficulty_level": difficulty_level,
            "icai_source_reference": icai_source_reference,
        }.items():
            setattr(questions_edited_record, key, value)

        db.commit()

        db.refresh(questions_edited_record)

        questions_edited_record = (
            questions_edited_record.to_dict()
            if hasattr(questions_edited_record, "to_dict")
            else vars(questions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"questions_edited_record": questions_edited_record},
    }
    return res


async def delete_questions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Questions)
    query = query.filter(and_(models.Questions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        questions_deleted = record_to_delete.to_dict()
    else:
        questions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"questions_deleted": questions_deleted},
    }
    return res


async def get_mtp_questions(
    request: Request,
    db: Session,
):

    query = db.query(models.MtpQuestions)

    mtp_questions_all = query.all()
    mtp_questions_all = (
        [new_data.to_dict() for new_data in mtp_questions_all]
        if mtp_questions_all
        else mtp_questions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"mtp_questions_all": mtp_questions_all},
    }
    return res


async def get_mtp_questions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MtpQuestions)
    query = query.filter(and_(models.MtpQuestions.id == id))

    mtp_questions_one = query.first()

    mtp_questions_one = (
        (
            mtp_questions_one.to_dict()
            if hasattr(mtp_questions_one, "to_dict")
            else vars(mtp_questions_one)
        )
        if mtp_questions_one
        else mtp_questions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"mtp_questions_one": mtp_questions_one},
    }
    return res


async def get_notifications(
    request: Request,
    db: Session,
):

    query = db.query(models.Notifications)

    notifications_all = query.all()
    notifications_all = (
        [new_data.to_dict() for new_data in notifications_all]
        if notifications_all
        else notifications_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_all": notifications_all},
    }
    return res


async def get_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    notifications_one = query.first()

    notifications_one = (
        (
            notifications_one.to_dict()
            if hasattr(notifications_one, "to_dict")
            else vars(notifications_one)
        )
        if notifications_one
        else notifications_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_one": notifications_one},
    }
    return res


async def post_notifications(
    request: Request,
    db: Session,
    raw_data: schemas.PostNotifications,
):
    user_id: Union[int, float] = raw_data.user_id
    title: str = raw_data.title
    body: str = raw_data.body
    notification_type: str = raw_data.notification_type
    is_read: Union[int, float] = raw_data.is_read
    sent_at_dt: str = convert_to_datetime(raw_data.sent_at_dt)

    record_to_be_added = {
        "body": body,
        "title": title,
        "is_read": is_read,
        "user_id": user_id,
        "sent_at_dt": sent_at_dt,
        "notification_type": notification_type,
    }
    new_notifications = models.Notifications(**record_to_be_added)
    db.add(new_notifications)
    db.commit()
    db.refresh(new_notifications)
    notifications_inserted_record = new_notifications.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_inserted_record": notifications_inserted_record},
    }
    return res


async def put_notifications_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNotificationsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    title: str = raw_data.title
    body: str = raw_data.body
    notification_type: str = raw_data.notification_type
    is_read: Union[int, float] = raw_data.is_read
    sent_at_dt: str = convert_to_datetime(raw_data.sent_at_dt)

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))
    notifications_edited_record = query.first()

    if notifications_edited_record:
        for key, value in {
            "id": id,
            "body": body,
            "title": title,
            "is_read": is_read,
            "user_id": user_id,
            "sent_at_dt": sent_at_dt,
            "notification_type": notification_type,
        }.items():
            setattr(notifications_edited_record, key, value)

        db.commit()

        db.refresh(notifications_edited_record)

        notifications_edited_record = (
            notifications_edited_record.to_dict()
            if hasattr(notifications_edited_record, "to_dict")
            else vars(notifications_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_edited_record": notifications_edited_record},
    }
    return res


async def delete_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        notifications_deleted = record_to_delete.to_dict()
    else:
        notifications_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_deleted": notifications_deleted},
    }
    return res


async def get_syllabus_chapters(
    request: Request,
    db: Session,
):

    query = db.query(models.SyllabusChapters)

    syllabus_chapters_all = query.all()
    syllabus_chapters_all = (
        [new_data.to_dict() for new_data in syllabus_chapters_all]
        if syllabus_chapters_all
        else syllabus_chapters_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"syllabus_chapters_all": syllabus_chapters_all},
    }
    return res


async def get_syllabus_chapters_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SyllabusChapters)
    query = query.filter(and_(models.SyllabusChapters.id == id))

    syllabus_chapters_one = query.first()

    syllabus_chapters_one = (
        (
            syllabus_chapters_one.to_dict()
            if hasattr(syllabus_chapters_one, "to_dict")
            else vars(syllabus_chapters_one)
        )
        if syllabus_chapters_one
        else syllabus_chapters_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"syllabus_chapters_one": syllabus_chapters_one},
    }
    return res


async def post_syllabus_chapters(
    request: Request,
    db: Session,
    raw_data: schemas.PostSyllabusChapters,
):
    paper_id: Union[int, float] = raw_data.paper_id
    chapter_number: Union[int, float] = raw_data.chapter_number
    title: str = raw_data.title
    description: str = raw_data.description
    is_revised: Union[int, float] = raw_data.is_revised
    sort_order: Union[int, float] = raw_data.sort_order
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "title": title,
        "paper_id": paper_id,
        "is_revised": is_revised,
        "sort_order": sort_order,
        "description": description,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "chapter_number": chapter_number,
    }
    new_syllabus_chapters = models.SyllabusChapters(**record_to_be_added)
    db.add(new_syllabus_chapters)
    db.commit()
    db.refresh(new_syllabus_chapters)
    syllabus_chapters_inserted_record = new_syllabus_chapters.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "syllabus_chapters_inserted_record": syllabus_chapters_inserted_record
        },
    }
    return res


async def put_syllabus_chapters_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSyllabusChaptersId,
):
    id: str = raw_data.id
    paper_id: Union[int, float] = raw_data.paper_id
    chapter_number: Union[int, float] = raw_data.chapter_number
    title: str = raw_data.title
    description: str = raw_data.description
    is_revised: Union[int, float] = raw_data.is_revised
    sort_order: Union[int, float] = raw_data.sort_order
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.SyllabusChapters)
    query = query.filter(and_(models.SyllabusChapters.id == id))
    syllabus_chapters_edited_record = query.first()

    if syllabus_chapters_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "paper_id": paper_id,
            "is_revised": is_revised,
            "sort_order": sort_order,
            "description": description,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "chapter_number": chapter_number,
        }.items():
            setattr(syllabus_chapters_edited_record, key, value)

        db.commit()

        db.refresh(syllabus_chapters_edited_record)

        syllabus_chapters_edited_record = (
            syllabus_chapters_edited_record.to_dict()
            if hasattr(syllabus_chapters_edited_record, "to_dict")
            else vars(syllabus_chapters_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"syllabus_chapters_edited_record": syllabus_chapters_edited_record},
    }
    return res


async def get_papers(
    request: Request,
    db: Session,
):

    query = db.query(models.Papers)

    papers_all = query.all()
    papers_all = (
        [new_data.to_dict() for new_data in papers_all] if papers_all else papers_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"papers_all": papers_all},
    }
    return res


async def delete_syllabus_chapters_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SyllabusChapters)
    query = query.filter(and_(models.SyllabusChapters.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        syllabus_chapters_deleted = record_to_delete.to_dict()
    else:
        syllabus_chapters_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"syllabus_chapters_deleted": syllabus_chapters_deleted},
    }
    return res


async def get_study_plan_tasks(
    request: Request,
    db: Session,
):

    query = db.query(models.StudyPlanTasks)

    study_plan_tasks_all = query.all()
    study_plan_tasks_all = (
        [new_data.to_dict() for new_data in study_plan_tasks_all]
        if study_plan_tasks_all
        else study_plan_tasks_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"study_plan_tasks_all": study_plan_tasks_all},
    }
    return res


async def get_study_plan_tasks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StudyPlanTasks)
    query = query.filter(and_(models.StudyPlanTasks.id == id))

    study_plan_tasks_one = query.first()

    study_plan_tasks_one = (
        (
            study_plan_tasks_one.to_dict()
            if hasattr(study_plan_tasks_one, "to_dict")
            else vars(study_plan_tasks_one)
        )
        if study_plan_tasks_one
        else study_plan_tasks_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"study_plan_tasks_one": study_plan_tasks_one},
    }
    return res


async def post_study_plan_tasks(
    request: Request,
    db: Session,
    raw_data: schemas.PostStudyPlanTasks,
):
    study_plan_id: Union[int, float] = raw_data.study_plan_id
    scheduled_date: str = convert_to_datetime(raw_data.scheduled_date)
    task_type: str = raw_data.task_type
    content_type: str = raw_data.content_type
    content_id: Union[int, float] = raw_data.content_id
    title: str = raw_data.title
    estimated_minutes: Union[int, float] = raw_data.estimated_minutes
    is_completed: Union[int, float] = raw_data.is_completed
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)
    sort_order: Union[int, float] = raw_data.sort_order

    record_to_be_added = {
        "title": title,
        "task_type": task_type,
        "content_id": content_id,
        "sort_order": sort_order,
        "content_type": content_type,
        "is_completed": is_completed,
        "study_plan_id": study_plan_id,
        "scheduled_date": scheduled_date,
        "completed_at_dt": completed_at_dt,
        "estimated_minutes": estimated_minutes,
    }
    new_study_plan_tasks = models.StudyPlanTasks(**record_to_be_added)
    db.add(new_study_plan_tasks)
    db.commit()
    db.refresh(new_study_plan_tasks)
    study_plan_tasks_inserted_record = new_study_plan_tasks.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"study_plan_tasks_inserted_record": study_plan_tasks_inserted_record},
    }
    return res


async def get_onboarding_assessments(
    request: Request,
    db: Session,
):

    query = db.query(models.OnboardingAssessments)

    onboarding_assessments_all = query.all()
    onboarding_assessments_all = (
        [new_data.to_dict() for new_data in onboarding_assessments_all]
        if onboarding_assessments_all
        else onboarding_assessments_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"onboarding_assessments_all": onboarding_assessments_all},
    }
    return res


async def get_papers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Papers)
    query = query.filter(and_(models.Papers.id == id))

    papers_one = query.first()

    papers_one = (
        (papers_one.to_dict() if hasattr(papers_one, "to_dict") else vars(papers_one))
        if papers_one
        else papers_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"papers_one": papers_one},
    }
    return res


async def post_papers(
    request: Request,
    db: Session,
    raw_data: schemas.PostPapers,
):
    paper_number: Union[int, float] = raw_data.paper_number
    title: str = raw_data.title
    short_code: str = raw_data.short_code
    duration_minutes: Union[int, float] = raw_data.duration_minutes
    total_marks: Union[int, float] = raw_data.total_marks
    syllabus_year: Union[int, float] = raw_data.syllabus_year
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "title": title,
        "short_code": short_code,
        "total_marks": total_marks,
        "paper_number": paper_number,
        "created_at_dt": created_at_dt,
        "syllabus_year": syllabus_year,
        "duration_minutes": duration_minutes,
    }
    new_papers = models.Papers(**record_to_be_added)
    db.add(new_papers)
    db.commit()
    db.refresh(new_papers)
    papers_inserted_record = new_papers.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"papers_inserted_record": papers_inserted_record},
    }
    return res


async def put_papers_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPapersId,
):
    id: str = raw_data.id
    paper_number: Union[int, float] = raw_data.paper_number
    title: str = raw_data.title
    short_code: str = raw_data.short_code
    duration_minutes: Union[int, float] = raw_data.duration_minutes
    total_marks: Union[int, float] = raw_data.total_marks
    syllabus_year: Union[int, float] = raw_data.syllabus_year
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Papers)
    query = query.filter(and_(models.Papers.id == id))
    papers_edited_record = query.first()

    if papers_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "short_code": short_code,
            "total_marks": total_marks,
            "paper_number": paper_number,
            "created_at_dt": created_at_dt,
            "syllabus_year": syllabus_year,
            "duration_minutes": duration_minutes,
        }.items():
            setattr(papers_edited_record, key, value)

        db.commit()

        db.refresh(papers_edited_record)

        papers_edited_record = (
            papers_edited_record.to_dict()
            if hasattr(papers_edited_record, "to_dict")
            else vars(papers_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"papers_edited_record": papers_edited_record},
    }
    return res


async def delete_papers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Papers)
    query = query.filter(and_(models.Papers.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        papers_deleted = record_to_delete.to_dict()
    else:
        papers_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"papers_deleted": papers_deleted},
    }
    return res


async def put_study_plan_tasks_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStudyPlanTasksId,
):
    id: str = raw_data.id
    study_plan_id: Union[int, float] = raw_data.study_plan_id
    scheduled_date: str = convert_to_datetime(raw_data.scheduled_date)
    task_type: str = raw_data.task_type
    content_type: str = raw_data.content_type
    content_id: Union[int, float] = raw_data.content_id
    title: str = raw_data.title
    estimated_minutes: Union[int, float] = raw_data.estimated_minutes
    is_completed: Union[int, float] = raw_data.is_completed
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)
    sort_order: Union[int, float] = raw_data.sort_order

    query = db.query(models.StudyPlanTasks)
    query = query.filter(and_(models.StudyPlanTasks.id == id))
    study_plan_tasks_edited_record = query.first()

    if study_plan_tasks_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "task_type": task_type,
            "content_id": content_id,
            "sort_order": sort_order,
            "content_type": content_type,
            "is_completed": is_completed,
            "study_plan_id": study_plan_id,
            "scheduled_date": scheduled_date,
            "completed_at_dt": completed_at_dt,
            "estimated_minutes": estimated_minutes,
        }.items():
            setattr(study_plan_tasks_edited_record, key, value)

        db.commit()

        db.refresh(study_plan_tasks_edited_record)

        study_plan_tasks_edited_record = (
            study_plan_tasks_edited_record.to_dict()
            if hasattr(study_plan_tasks_edited_record, "to_dict")
            else vars(study_plan_tasks_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"study_plan_tasks_edited_record": study_plan_tasks_edited_record},
    }
    return res


async def delete_study_plan_tasks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StudyPlanTasks)
    query = query.filter(and_(models.StudyPlanTasks.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        study_plan_tasks_deleted = record_to_delete.to_dict()
    else:
        study_plan_tasks_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"study_plan_tasks_deleted": study_plan_tasks_deleted},
    }
    return res


async def get_streak_logs(
    request: Request,
    db: Session,
):

    query = db.query(models.StreakLogs)

    streak_logs_all = query.all()
    streak_logs_all = (
        [new_data.to_dict() for new_data in streak_logs_all]
        if streak_logs_all
        else streak_logs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"streak_logs_all": streak_logs_all},
    }
    return res


async def get_streak_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StreakLogs)
    query = query.filter(and_(models.StreakLogs.id == id))

    streak_logs_one = query.first()

    streak_logs_one = (
        (
            streak_logs_one.to_dict()
            if hasattr(streak_logs_one, "to_dict")
            else vars(streak_logs_one)
        )
        if streak_logs_one
        else streak_logs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"streak_logs_one": streak_logs_one},
    }
    return res


async def post_streak_logs(
    request: Request,
    db: Session,
    raw_data: schemas.PostStreakLogs,
):
    user_id: Union[int, float] = raw_data.user_id
    activity_date: str = convert_to_datetime(raw_data.activity_date)
    activity_type: str = raw_data.activity_type
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "activity_date": activity_date,
        "activity_type": activity_type,
        "created_at_dt": created_at_dt,
    }
    new_streak_logs = models.StreakLogs(**record_to_be_added)
    db.add(new_streak_logs)
    db.commit()
    db.refresh(new_streak_logs)
    streak_logs_inserted_record = new_streak_logs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"streak_logs_inserted_record": streak_logs_inserted_record},
    }
    return res


async def get_onboarding_assessments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.OnboardingAssessments)
    query = query.filter(and_(models.OnboardingAssessments.id == id))

    onboarding_assessments_one = query.first()

    onboarding_assessments_one = (
        (
            onboarding_assessments_one.to_dict()
            if hasattr(onboarding_assessments_one, "to_dict")
            else vars(onboarding_assessments_one)
        )
        if onboarding_assessments_one
        else onboarding_assessments_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"onboarding_assessments_one": onboarding_assessments_one},
    }
    return res


async def get_leaderboard_entries(
    request: Request,
    db: Session,
):

    query = db.query(models.LeaderboardEntries)

    leaderboard_entries_all = query.all()
    leaderboard_entries_all = (
        [new_data.to_dict() for new_data in leaderboard_entries_all]
        if leaderboard_entries_all
        else leaderboard_entries_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leaderboard_entries_all": leaderboard_entries_all},
    }
    return res


async def post_onboarding_assessments(
    request: Request,
    db: Session,
    raw_data: schemas.PostOnboardingAssessments,
):
    user_id: Union[int, float] = raw_data.user_id
    paper_id: Union[int, float] = raw_data.paper_id
    question_id: Union[int, float] = raw_data.question_id
    selected_answer: str = raw_data.selected_answer
    is_correct: Union[int, float] = raw_data.is_correct
    assessed_at_dt: str = convert_to_datetime(raw_data.assessed_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "paper_id": paper_id,
        "is_correct": is_correct,
        "question_id": question_id,
        "assessed_at_dt": assessed_at_dt,
        "selected_answer": selected_answer,
    }
    new_onboarding_assessments = models.OnboardingAssessments(**record_to_be_added)
    db.add(new_onboarding_assessments)
    db.commit()
    db.refresh(new_onboarding_assessments)
    onboarding_assessments_inserted_record = new_onboarding_assessments.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "onboarding_assessments_inserted_record": onboarding_assessments_inserted_record
        },
    }
    return res


async def put_onboarding_assessments_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutOnboardingAssessmentsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    paper_id: Union[int, float] = raw_data.paper_id
    question_id: Union[int, float] = raw_data.question_id
    selected_answer: str = raw_data.selected_answer
    is_correct: Union[int, float] = raw_data.is_correct
    assessed_at_dt: str = convert_to_datetime(raw_data.assessed_at_dt)

    query = db.query(models.OnboardingAssessments)
    query = query.filter(and_(models.OnboardingAssessments.id == id))
    onboarding_assessments_edited_record = query.first()

    if onboarding_assessments_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "paper_id": paper_id,
            "is_correct": is_correct,
            "question_id": question_id,
            "assessed_at_dt": assessed_at_dt,
            "selected_answer": selected_answer,
        }.items():
            setattr(onboarding_assessments_edited_record, key, value)

        db.commit()

        db.refresh(onboarding_assessments_edited_record)

        onboarding_assessments_edited_record = (
            onboarding_assessments_edited_record.to_dict()
            if hasattr(onboarding_assessments_edited_record, "to_dict")
            else vars(onboarding_assessments_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "onboarding_assessments_edited_record": onboarding_assessments_edited_record
        },
    }
    return res


async def get_leaderboard_entries_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LeaderboardEntries)
    query = query.filter(and_(models.LeaderboardEntries.id == id))

    leaderboard_entries_one = query.first()

    leaderboard_entries_one = (
        (
            leaderboard_entries_one.to_dict()
            if hasattr(leaderboard_entries_one, "to_dict")
            else vars(leaderboard_entries_one)
        )
        if leaderboard_entries_one
        else leaderboard_entries_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leaderboard_entries_one": leaderboard_entries_one},
    }
    return res


async def delete_onboarding_assessments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.OnboardingAssessments)
    query = query.filter(and_(models.OnboardingAssessments.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        onboarding_assessments_deleted = record_to_delete.to_dict()
    else:
        onboarding_assessments_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"onboarding_assessments_deleted": onboarding_assessments_deleted},
    }
    return res


async def get_user_progress(
    request: Request,
    db: Session,
):

    query = db.query(models.UserProgress)

    user_progress_all = query.all()
    user_progress_all = (
        [new_data.to_dict() for new_data in user_progress_all]
        if user_progress_all
        else user_progress_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_progress_all": user_progress_all},
    }
    return res


async def get_user_progress_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProgress)
    query = query.filter(and_(models.UserProgress.id == id))

    user_progress_one = query.first()

    user_progress_one = (
        (
            user_progress_one.to_dict()
            if hasattr(user_progress_one, "to_dict")
            else vars(user_progress_one)
        )
        if user_progress_one
        else user_progress_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_progress_one": user_progress_one},
    }
    return res


async def post_user_progress(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserProgress,
):
    user_id: Union[int, float] = raw_data.user_id
    content_type: str = raw_data.content_type
    content_id: Union[int, float] = raw_data.content_id
    status: str = raw_data.status
    score: float = raw_data.score
    accuracy_percent: float = raw_data.accuracy_percent
    time_spent_seconds: Union[int, float] = raw_data.time_spent_seconds
    attempted_at_dt: str = convert_to_datetime(raw_data.attempted_at_dt)

    record_to_be_added = {
        "score": score,
        "status": status,
        "user_id": user_id,
        "content_id": content_id,
        "content_type": content_type,
        "attempted_at_dt": attempted_at_dt,
        "accuracy_percent": accuracy_percent,
        "time_spent_seconds": time_spent_seconds,
    }
    new_user_progress = models.UserProgress(**record_to_be_added)
    db.add(new_user_progress)
    db.commit()
    db.refresh(new_user_progress)
    user_progress_inserted_record = new_user_progress.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_progress_inserted_record": user_progress_inserted_record},
    }
    return res


async def put_user_progress_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserProgressId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    content_type: str = raw_data.content_type
    content_id: Union[int, float] = raw_data.content_id
    status: str = raw_data.status
    score: float = raw_data.score
    accuracy_percent: float = raw_data.accuracy_percent
    time_spent_seconds: Union[int, float] = raw_data.time_spent_seconds
    attempted_at_dt: str = convert_to_datetime(raw_data.attempted_at_dt)

    query = db.query(models.UserProgress)
    query = query.filter(and_(models.UserProgress.id == id))
    user_progress_edited_record = query.first()

    if user_progress_edited_record:
        for key, value in {
            "id": id,
            "score": score,
            "status": status,
            "user_id": user_id,
            "content_id": content_id,
            "content_type": content_type,
            "attempted_at_dt": attempted_at_dt,
            "accuracy_percent": accuracy_percent,
            "time_spent_seconds": time_spent_seconds,
        }.items():
            setattr(user_progress_edited_record, key, value)

        db.commit()

        db.refresh(user_progress_edited_record)

        user_progress_edited_record = (
            user_progress_edited_record.to_dict()
            if hasattr(user_progress_edited_record, "to_dict")
            else vars(user_progress_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_progress_edited_record": user_progress_edited_record},
    }
    return res


async def post_leaderboard_entries(
    request: Request,
    db: Session,
    raw_data: schemas.PostLeaderboardEntries,
):
    user_id: Union[int, float] = raw_data.user_id
    period_type: str = raw_data.period_type
    period_label: str = raw_data.period_label
    total_score: float = raw_data.total_score
    mtp_attempts_count: Union[int, float] = raw_data.mtp_attempts_count
    pyq_accuracy_percent: float = raw_data.pyq_accuracy_percent
    rank: Union[int, float] = raw_data.rank
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "rank": rank,
        "user_id": user_id,
        "period_type": period_type,
        "total_score": total_score,
        "period_label": period_label,
        "updated_at_dt": updated_at_dt,
        "mtp_attempts_count": mtp_attempts_count,
        "pyq_accuracy_percent": pyq_accuracy_percent,
    }
    new_leaderboard_entries = models.LeaderboardEntries(**record_to_be_added)
    db.add(new_leaderboard_entries)
    db.commit()
    db.refresh(new_leaderboard_entries)
    leaderboard_entries_inserted_record = new_leaderboard_entries.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "leaderboard_entries_inserted_record": leaderboard_entries_inserted_record
        },
    }
    return res


async def put_leaderboard_entries_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutLeaderboardEntriesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    period_type: str = raw_data.period_type
    period_label: str = raw_data.period_label
    total_score: float = raw_data.total_score
    mtp_attempts_count: Union[int, float] = raw_data.mtp_attempts_count
    pyq_accuracy_percent: float = raw_data.pyq_accuracy_percent
    rank: Union[int, float] = raw_data.rank
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.LeaderboardEntries)
    query = query.filter(and_(models.LeaderboardEntries.id == id))
    leaderboard_entries_edited_record = query.first()

    if leaderboard_entries_edited_record:
        for key, value in {
            "id": id,
            "rank": rank,
            "user_id": user_id,
            "period_type": period_type,
            "total_score": total_score,
            "period_label": period_label,
            "updated_at_dt": updated_at_dt,
            "mtp_attempts_count": mtp_attempts_count,
            "pyq_accuracy_percent": pyq_accuracy_percent,
        }.items():
            setattr(leaderboard_entries_edited_record, key, value)

        db.commit()

        db.refresh(leaderboard_entries_edited_record)

        leaderboard_entries_edited_record = (
            leaderboard_entries_edited_record.to_dict()
            if hasattr(leaderboard_entries_edited_record, "to_dict")
            else vars(leaderboard_entries_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "leaderboard_entries_edited_record": leaderboard_entries_edited_record
        },
    }
    return res


async def delete_leaderboard_entries_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LeaderboardEntries)
    query = query.filter(and_(models.LeaderboardEntries.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        leaderboard_entries_deleted = record_to_delete.to_dict()
    else:
        leaderboard_entries_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leaderboard_entries_deleted": leaderboard_entries_deleted},
    }
    return res


async def get_chapter_completion(
    request: Request,
    db: Session,
):

    query = db.query(models.ChapterCompletion)

    chapter_completion_all = query.all()
    chapter_completion_all = (
        [new_data.to_dict() for new_data in chapter_completion_all]
        if chapter_completion_all
        else chapter_completion_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chapter_completion_all": chapter_completion_all},
    }
    return res


async def get_chapter_completion_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ChapterCompletion)
    query = query.filter(and_(models.ChapterCompletion.id == id))

    chapter_completion_one = query.first()

    chapter_completion_one = (
        (
            chapter_completion_one.to_dict()
            if hasattr(chapter_completion_one, "to_dict")
            else vars(chapter_completion_one)
        )
        if chapter_completion_one
        else chapter_completion_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chapter_completion_one": chapter_completion_one},
    }
    return res


async def post_chapter_completion(
    request: Request,
    db: Session,
    raw_data: schemas.PostChapterCompletion,
):
    user_id: Union[int, float] = raw_data.user_id
    chapter_id: Union[int, float] = raw_data.chapter_id
    is_completed: Union[int, float] = raw_data.is_completed
    completion_percent: float = raw_data.completion_percent
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "chapter_id": chapter_id,
        "is_completed": is_completed,
        "updated_at_dt": updated_at_dt,
        "completed_at_dt": completed_at_dt,
        "completion_percent": completion_percent,
    }
    new_chapter_completion = models.ChapterCompletion(**record_to_be_added)
    db.add(new_chapter_completion)
    db.commit()
    db.refresh(new_chapter_completion)
    chapter_completion_inserted_record = new_chapter_completion.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "chapter_completion_inserted_record": chapter_completion_inserted_record
        },
    }
    return res


async def put_chapter_completion_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutChapterCompletionId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    chapter_id: Union[int, float] = raw_data.chapter_id
    is_completed: Union[int, float] = raw_data.is_completed
    completion_percent: float = raw_data.completion_percent
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.ChapterCompletion)
    query = query.filter(and_(models.ChapterCompletion.id == id))
    chapter_completion_edited_record = query.first()

    if chapter_completion_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "chapter_id": chapter_id,
            "is_completed": is_completed,
            "updated_at_dt": updated_at_dt,
            "completed_at_dt": completed_at_dt,
            "completion_percent": completion_percent,
        }.items():
            setattr(chapter_completion_edited_record, key, value)

        db.commit()

        db.refresh(chapter_completion_edited_record)

        chapter_completion_edited_record = (
            chapter_completion_edited_record.to_dict()
            if hasattr(chapter_completion_edited_record, "to_dict")
            else vars(chapter_completion_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chapter_completion_edited_record": chapter_completion_edited_record},
    }
    return res


async def delete_chapter_completion_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ChapterCompletion)
    query = query.filter(and_(models.ChapterCompletion.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        chapter_completion_deleted = record_to_delete.to_dict()
    else:
        chapter_completion_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chapter_completion_deleted": chapter_completion_deleted},
    }
    return res


async def get_study_plans_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StudyPlans)
    query = query.filter(and_(models.StudyPlans.id == id))

    study_plans_one = query.first()

    study_plans_one = (
        (
            study_plans_one.to_dict()
            if hasattr(study_plans_one, "to_dict")
            else vars(study_plans_one)
        )
        if study_plans_one
        else study_plans_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"study_plans_one": study_plans_one},
    }
    return res


async def post_study_plans(
    request: Request,
    db: Session,
    raw_data: schemas.PostStudyPlans,
):
    user_id: Union[int, float] = raw_data.user_id
    plan_name: str = raw_data.plan_name
    exam_date: str = convert_to_datetime(raw_data.exam_date)
    daily_hours: float = raw_data.daily_hours
    is_active: Union[int, float] = raw_data.is_active
    generated_at_dt: str = convert_to_datetime(raw_data.generated_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "exam_date": exam_date,
        "is_active": is_active,
        "plan_name": plan_name,
        "daily_hours": daily_hours,
        "updated_at_dt": updated_at_dt,
        "generated_at_dt": generated_at_dt,
    }
    new_study_plans = models.StudyPlans(**record_to_be_added)
    db.add(new_study_plans)
    db.commit()
    db.refresh(new_study_plans)
    study_plans_inserted_record = new_study_plans.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"study_plans_inserted_record": study_plans_inserted_record},
    }
    return res


async def put_study_plans_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStudyPlansId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    plan_name: str = raw_data.plan_name
    exam_date: str = convert_to_datetime(raw_data.exam_date)
    daily_hours: float = raw_data.daily_hours
    is_active: Union[int, float] = raw_data.is_active
    generated_at_dt: str = convert_to_datetime(raw_data.generated_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.StudyPlans)
    query = query.filter(and_(models.StudyPlans.id == id))
    study_plans_edited_record = query.first()

    if study_plans_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "exam_date": exam_date,
            "is_active": is_active,
            "plan_name": plan_name,
            "daily_hours": daily_hours,
            "updated_at_dt": updated_at_dt,
            "generated_at_dt": generated_at_dt,
        }.items():
            setattr(study_plans_edited_record, key, value)

        db.commit()

        db.refresh(study_plans_edited_record)

        study_plans_edited_record = (
            study_plans_edited_record.to_dict()
            if hasattr(study_plans_edited_record, "to_dict")
            else vars(study_plans_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"study_plans_edited_record": study_plans_edited_record},
    }
    return res


async def delete_study_plans_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StudyPlans)
    query = query.filter(and_(models.StudyPlans.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        study_plans_deleted = record_to_delete.to_dict()
    else:
        study_plans_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"study_plans_deleted": study_plans_deleted},
    }
    return res


async def put_streak_logs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStreakLogsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    activity_date: str = convert_to_datetime(raw_data.activity_date)
    activity_type: str = raw_data.activity_type
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.StreakLogs)
    query = query.filter(and_(models.StreakLogs.id == id))
    streak_logs_edited_record = query.first()

    if streak_logs_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "activity_date": activity_date,
            "activity_type": activity_type,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(streak_logs_edited_record, key, value)

        db.commit()

        db.refresh(streak_logs_edited_record)

        streak_logs_edited_record = (
            streak_logs_edited_record.to_dict()
            if hasattr(streak_logs_edited_record, "to_dict")
            else vars(streak_logs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"streak_logs_edited_record": streak_logs_edited_record},
    }
    return res


async def delete_streak_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StreakLogs)
    query = query.filter(and_(models.StreakLogs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        streak_logs_deleted = record_to_delete.to_dict()
    else:
        streak_logs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"streak_logs_deleted": streak_logs_deleted},
    }
    return res


async def get_mock_test_papers(
    request: Request,
    db: Session,
):

    query = db.query(models.MockTestPapers)

    mock_test_papers_all = query.all()
    mock_test_papers_all = (
        [new_data.to_dict() for new_data in mock_test_papers_all]
        if mock_test_papers_all
        else mock_test_papers_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"mock_test_papers_all": mock_test_papers_all},
    }
    return res


async def get_mock_test_papers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MockTestPapers)
    query = query.filter(and_(models.MockTestPapers.id == id))

    mock_test_papers_one = query.first()

    mock_test_papers_one = (
        (
            mock_test_papers_one.to_dict()
            if hasattr(mock_test_papers_one, "to_dict")
            else vars(mock_test_papers_one)
        )
        if mock_test_papers_one
        else mock_test_papers_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"mock_test_papers_one": mock_test_papers_one},
    }
    return res


async def post_mock_test_papers(
    request: Request,
    db: Session,
    raw_data: schemas.PostMockTestPapers,
):
    paper_id: Union[int, float] = raw_data.paper_id
    title: str = raw_data.title
    release_month: str = raw_data.release_month
    release_year: Union[int, float] = raw_data.release_year
    duration_minutes: Union[int, float] = raw_data.duration_minutes
    total_marks: Union[int, float] = raw_data.total_marks
    is_official_icai: Union[int, float] = raw_data.is_official_icai
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "title": title,
        "paper_id": paper_id,
        "is_active": is_active,
        "total_marks": total_marks,
        "release_year": release_year,
        "created_at_dt": created_at_dt,
        "release_month": release_month,
        "updated_at_dt": updated_at_dt,
        "duration_minutes": duration_minutes,
        "is_official_icai": is_official_icai,
    }
    new_mock_test_papers = models.MockTestPapers(**record_to_be_added)
    db.add(new_mock_test_papers)
    db.commit()
    db.refresh(new_mock_test_papers)
    mock_test_papers_inserted_record = new_mock_test_papers.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"mock_test_papers_inserted_record": mock_test_papers_inserted_record},
    }
    return res


async def put_mock_test_papers_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMockTestPapersId,
):
    id: str = raw_data.id
    paper_id: Union[int, float] = raw_data.paper_id
    title: str = raw_data.title
    release_month: str = raw_data.release_month
    release_year: Union[int, float] = raw_data.release_year
    duration_minutes: Union[int, float] = raw_data.duration_minutes
    total_marks: Union[int, float] = raw_data.total_marks
    is_official_icai: Union[int, float] = raw_data.is_official_icai
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.MockTestPapers)
    query = query.filter(and_(models.MockTestPapers.id == id))
    mock_test_papers_edited_record = query.first()

    if mock_test_papers_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "paper_id": paper_id,
            "is_active": is_active,
            "total_marks": total_marks,
            "release_year": release_year,
            "created_at_dt": created_at_dt,
            "release_month": release_month,
            "updated_at_dt": updated_at_dt,
            "duration_minutes": duration_minutes,
            "is_official_icai": is_official_icai,
        }.items():
            setattr(mock_test_papers_edited_record, key, value)

        db.commit()

        db.refresh(mock_test_papers_edited_record)

        mock_test_papers_edited_record = (
            mock_test_papers_edited_record.to_dict()
            if hasattr(mock_test_papers_edited_record, "to_dict")
            else vars(mock_test_papers_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"mock_test_papers_edited_record": mock_test_papers_edited_record},
    }
    return res


async def post_mtp_attempt_answers(
    request: Request,
    db: Session,
    raw_data: schemas.PostMtpAttemptAnswers,
):
    mtp_attempt_id: Union[int, float] = raw_data.mtp_attempt_id
    question_id: Union[int, float] = raw_data.question_id
    selected_answer: str = raw_data.selected_answer
    is_correct: Union[int, float] = raw_data.is_correct
    is_flagged: Union[int, float] = raw_data.is_flagged
    time_spent_seconds: Union[int, float] = raw_data.time_spent_seconds
    marks_awarded: float = raw_data.marks_awarded

    record_to_be_added = {
        "is_correct": is_correct,
        "is_flagged": is_flagged,
        "question_id": question_id,
        "marks_awarded": marks_awarded,
        "mtp_attempt_id": mtp_attempt_id,
        "selected_answer": selected_answer,
        "time_spent_seconds": time_spent_seconds,
    }
    new_mtp_attempt_answers = models.MtpAttemptAnswers(**record_to_be_added)
    db.add(new_mtp_attempt_answers)
    db.commit()
    db.refresh(new_mtp_attempt_answers)
    mtp_attempt_answers_inserted_record = new_mtp_attempt_answers.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "mtp_attempt_answers_inserted_record": mtp_attempt_answers_inserted_record
        },
    }
    return res


async def delete_mock_test_papers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MockTestPapers)
    query = query.filter(and_(models.MockTestPapers.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        mock_test_papers_deleted = record_to_delete.to_dict()
    else:
        mock_test_papers_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"mock_test_papers_deleted": mock_test_papers_deleted},
    }
    return res


async def get_badges(
    request: Request,
    db: Session,
):

    query = db.query(models.Badges)

    badges_all = query.all()
    badges_all = (
        [new_data.to_dict() for new_data in badges_all] if badges_all else badges_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"badges_all": badges_all},
    }
    return res


async def get_badges_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Badges)
    query = query.filter(and_(models.Badges.id == id))

    badges_one = query.first()

    badges_one = (
        (badges_one.to_dict() if hasattr(badges_one, "to_dict") else vars(badges_one))
        if badges_one
        else badges_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"badges_one": badges_one},
    }
    return res


async def post_badges(
    request: Request,
    db: Session,
    raw_data: schemas.PostBadges,
):
    badge_key: str = raw_data.badge_key
    title: str = raw_data.title
    description: str = raw_data.description
    icon_name: str = raw_data.icon_name
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "title": title,
        "badge_key": badge_key,
        "icon_name": icon_name,
        "description": description,
        "created_at_dt": created_at_dt,
    }
    new_badges = models.Badges(**record_to_be_added)
    db.add(new_badges)
    db.commit()
    db.refresh(new_badges)
    badges_inserted_record = new_badges.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"badges_inserted_record": badges_inserted_record},
    }
    return res


async def put_badges_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBadgesId,
):
    id: str = raw_data.id
    badge_key: str = raw_data.badge_key
    title: str = raw_data.title
    description: str = raw_data.description
    icon_name: str = raw_data.icon_name
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Badges)
    query = query.filter(and_(models.Badges.id == id))
    badges_edited_record = query.first()

    if badges_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "badge_key": badge_key,
            "icon_name": icon_name,
            "description": description,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(badges_edited_record, key, value)

        db.commit()

        db.refresh(badges_edited_record)

        badges_edited_record = (
            badges_edited_record.to_dict()
            if hasattr(badges_edited_record, "to_dict")
            else vars(badges_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"badges_edited_record": badges_edited_record},
    }
    return res


async def delete_badges_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Badges)
    query = query.filter(and_(models.Badges.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        badges_deleted = record_to_delete.to_dict()
    else:
        badges_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"badges_deleted": badges_deleted},
    }
    return res


async def get_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.Profiles)

    profiles_all = query.all()
    profiles_all = (
        [new_data.to_dict() for new_data in profiles_all]
        if profiles_all
        else profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_all": profiles_all},
    }
    return res


async def get_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    profiles_one = query.first()

    profiles_one = (
        (
            profiles_one.to_dict()
            if hasattr(profiles_one, "to_dict")
            else vars(profiles_one)
        )
        if profiles_one
        else profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_one": profiles_one},
    }
    return res


async def post_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    icai_enrollment_number: str = raw_data.icai_enrollment_number
    exam_attempt_date: str = convert_to_datetime(raw_data.exam_attempt_date)
    subscription_tier: str = raw_data.subscription_tier
    streak_count: Union[int, float] = raw_data.streak_count
    last_active_dt: str = convert_to_datetime(raw_data.last_active_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "user_id": user_id,
        "streak_count": streak_count,
        "updated_at_dt": updated_at_dt,
        "last_active_dt": last_active_dt,
        "exam_attempt_date": exam_attempt_date,
        "subscription_tier": subscription_tier,
        "icai_enrollment_number": icai_enrollment_number,
    }
    new_profiles = models.Profiles(**record_to_be_added)
    db.add(new_profiles)
    db.commit()
    db.refresh(new_profiles)
    profiles_inserted_record = new_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_inserted_record": profiles_inserted_record},
    }
    return res


async def put_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    icai_enrollment_number: str = raw_data.icai_enrollment_number
    exam_attempt_date: str = convert_to_datetime(raw_data.exam_attempt_date)
    subscription_tier: str = raw_data.subscription_tier
    streak_count: Union[int, float] = raw_data.streak_count
    last_active_dt: str = convert_to_datetime(raw_data.last_active_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))
    profiles_edited_record = query.first()

    if profiles_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "user_id": user_id,
            "streak_count": streak_count,
            "updated_at_dt": updated_at_dt,
            "last_active_dt": last_active_dt,
            "exam_attempt_date": exam_attempt_date,
            "subscription_tier": subscription_tier,
            "icai_enrollment_number": icai_enrollment_number,
        }.items():
            setattr(profiles_edited_record, key, value)

        db.commit()

        db.refresh(profiles_edited_record)

        profiles_edited_record = (
            profiles_edited_record.to_dict()
            if hasattr(profiles_edited_record, "to_dict")
            else vars(profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_edited_record": profiles_edited_record},
    }
    return res


async def delete_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        profiles_deleted = record_to_delete.to_dict()
    else:
        profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_deleted": profiles_deleted},
    }
    return res


async def get_mtp_attempt_answers(
    request: Request,
    db: Session,
):

    query = db.query(models.MtpAttemptAnswers)

    mtp_attempt_answers_all = query.all()
    mtp_attempt_answers_all = (
        [new_data.to_dict() for new_data in mtp_attempt_answers_all]
        if mtp_attempt_answers_all
        else mtp_attempt_answers_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"mtp_attempt_answers_all": mtp_attempt_answers_all},
    }
    return res


async def get_study_notes(
    request: Request,
    db: Session,
):

    query = db.query(models.StudyNotes)

    study_notes_all = query.all()
    study_notes_all = (
        [new_data.to_dict() for new_data in study_notes_all]
        if study_notes_all
        else study_notes_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"study_notes_all": study_notes_all},
    }
    return res


async def get_mtp_attempt_answers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MtpAttemptAnswers)
    query = query.filter(and_(models.MtpAttemptAnswers.id == id))

    mtp_attempt_answers_one = query.first()

    mtp_attempt_answers_one = (
        (
            mtp_attempt_answers_one.to_dict()
            if hasattr(mtp_attempt_answers_one, "to_dict")
            else vars(mtp_attempt_answers_one)
        )
        if mtp_attempt_answers_one
        else mtp_attempt_answers_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"mtp_attempt_answers_one": mtp_attempt_answers_one},
    }
    return res


async def get_study_notes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StudyNotes)
    query = query.filter(and_(models.StudyNotes.id == id))

    study_notes_one = query.first()

    study_notes_one = (
        (
            study_notes_one.to_dict()
            if hasattr(study_notes_one, "to_dict")
            else vars(study_notes_one)
        )
        if study_notes_one
        else study_notes_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"study_notes_one": study_notes_one},
    }
    return res


async def post_study_notes(
    request: Request,
    db: Session,
    raw_data: schemas.PostStudyNotes,
):
    chapter_id: Union[int, float] = raw_data.chapter_id
    topic_id: Union[int, float] = raw_data.topic_id
    title: str = raw_data.title
    content: str = raw_data.content
    note_type: str = raw_data.note_type
    is_downloadable: Union[int, float] = raw_data.is_downloadable
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "title": title,
        "content": content,
        "topic_id": topic_id,
        "note_type": note_type,
        "chapter_id": chapter_id,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "is_downloadable": is_downloadable,
    }
    new_study_notes = models.StudyNotes(**record_to_be_added)
    db.add(new_study_notes)
    db.commit()
    db.refresh(new_study_notes)
    study_notes_inserted_record = new_study_notes.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"study_notes_inserted_record": study_notes_inserted_record},
    }
    return res


async def put_study_notes_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStudyNotesId,
):
    id: str = raw_data.id
    chapter_id: Union[int, float] = raw_data.chapter_id
    topic_id: Union[int, float] = raw_data.topic_id
    title: str = raw_data.title
    content: str = raw_data.content
    note_type: str = raw_data.note_type
    is_downloadable: Union[int, float] = raw_data.is_downloadable
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.StudyNotes)
    query = query.filter(and_(models.StudyNotes.id == id))
    study_notes_edited_record = query.first()

    if study_notes_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "content": content,
            "topic_id": topic_id,
            "note_type": note_type,
            "chapter_id": chapter_id,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "is_downloadable": is_downloadable,
        }.items():
            setattr(study_notes_edited_record, key, value)

        db.commit()

        db.refresh(study_notes_edited_record)

        study_notes_edited_record = (
            study_notes_edited_record.to_dict()
            if hasattr(study_notes_edited_record, "to_dict")
            else vars(study_notes_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"study_notes_edited_record": study_notes_edited_record},
    }
    return res


async def delete_study_notes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StudyNotes)
    query = query.filter(and_(models.StudyNotes.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        study_notes_deleted = record_to_delete.to_dict()
    else:
        study_notes_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"study_notes_deleted": study_notes_deleted},
    }
    return res


async def put_mtp_attempt_answers_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMtpAttemptAnswersId,
):
    id: str = raw_data.id
    mtp_attempt_id: Union[int, float] = raw_data.mtp_attempt_id
    question_id: Union[int, float] = raw_data.question_id
    selected_answer: str = raw_data.selected_answer
    is_correct: Union[int, float] = raw_data.is_correct
    is_flagged: Union[int, float] = raw_data.is_flagged
    time_spent_seconds: Union[int, float] = raw_data.time_spent_seconds
    marks_awarded: float = raw_data.marks_awarded

    query = db.query(models.MtpAttemptAnswers)
    query = query.filter(and_(models.MtpAttemptAnswers.id == id))
    mtp_attempt_answers_edited_record = query.first()

    if mtp_attempt_answers_edited_record:
        for key, value in {
            "id": id,
            "is_correct": is_correct,
            "is_flagged": is_flagged,
            "question_id": question_id,
            "marks_awarded": marks_awarded,
            "mtp_attempt_id": mtp_attempt_id,
            "selected_answer": selected_answer,
            "time_spent_seconds": time_spent_seconds,
        }.items():
            setattr(mtp_attempt_answers_edited_record, key, value)

        db.commit()

        db.refresh(mtp_attempt_answers_edited_record)

        mtp_attempt_answers_edited_record = (
            mtp_attempt_answers_edited_record.to_dict()
            if hasattr(mtp_attempt_answers_edited_record, "to_dict")
            else vars(mtp_attempt_answers_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "mtp_attempt_answers_edited_record": mtp_attempt_answers_edited_record
        },
    }
    return res


async def delete_mtp_attempt_answers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MtpAttemptAnswers)
    query = query.filter(and_(models.MtpAttemptAnswers.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        mtp_attempt_answers_deleted = record_to_delete.to_dict()
    else:
        mtp_attempt_answers_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"mtp_attempt_answers_deleted": mtp_attempt_answers_deleted},
    }
    return res


async def get_bookmarks(
    request: Request,
    db: Session,
):

    query = db.query(models.Bookmarks)

    bookmarks_all = query.all()
    bookmarks_all = (
        [new_data.to_dict() for new_data in bookmarks_all]
        if bookmarks_all
        else bookmarks_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bookmarks_all": bookmarks_all},
    }
    return res


async def get_bookmarks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Bookmarks)
    query = query.filter(and_(models.Bookmarks.id == id))

    bookmarks_one = query.first()

    bookmarks_one = (
        (
            bookmarks_one.to_dict()
            if hasattr(bookmarks_one, "to_dict")
            else vars(bookmarks_one)
        )
        if bookmarks_one
        else bookmarks_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bookmarks_one": bookmarks_one},
    }
    return res


async def post_bookmarks(
    request: Request,
    db: Session,
    raw_data: schemas.PostBookmarks,
):
    user_id: Union[int, float] = raw_data.user_id
    content_type: str = raw_data.content_type
    content_id: Union[int, float] = raw_data.content_id
    personal_note: str = raw_data.personal_note
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "content_id": content_id,
        "content_type": content_type,
        "created_at_dt": created_at_dt,
        "personal_note": personal_note,
    }
    new_bookmarks = models.Bookmarks(**record_to_be_added)
    db.add(new_bookmarks)
    db.commit()
    db.refresh(new_bookmarks)
    bookmarks_inserted_record = new_bookmarks.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bookmarks_inserted_record": bookmarks_inserted_record},
    }
    return res


async def put_bookmarks_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBookmarksId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    content_type: str = raw_data.content_type
    content_id: Union[int, float] = raw_data.content_id
    personal_note: str = raw_data.personal_note
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Bookmarks)
    query = query.filter(and_(models.Bookmarks.id == id))
    bookmarks_edited_record = query.first()

    if bookmarks_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "content_id": content_id,
            "content_type": content_type,
            "created_at_dt": created_at_dt,
            "personal_note": personal_note,
        }.items():
            setattr(bookmarks_edited_record, key, value)

        db.commit()

        db.refresh(bookmarks_edited_record)

        bookmarks_edited_record = (
            bookmarks_edited_record.to_dict()
            if hasattr(bookmarks_edited_record, "to_dict")
            else vars(bookmarks_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bookmarks_edited_record": bookmarks_edited_record},
    }
    return res


async def delete_bookmarks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Bookmarks)
    query = query.filter(and_(models.Bookmarks.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        bookmarks_deleted = record_to_delete.to_dict()
    else:
        bookmarks_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bookmarks_deleted": bookmarks_deleted},
    }
    return res


async def get_user_subscriptions(
    request: Request,
    db: Session,
):

    query = db.query(models.UserSubscriptions)

    user_subscriptions_all = query.all()
    user_subscriptions_all = (
        [new_data.to_dict() for new_data in user_subscriptions_all]
        if user_subscriptions_all
        else user_subscriptions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_subscriptions_all": user_subscriptions_all},
    }
    return res


async def get_user_subscriptions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserSubscriptions)
    query = query.filter(and_(models.UserSubscriptions.id == id))

    user_subscriptions_one = query.first()

    user_subscriptions_one = (
        (
            user_subscriptions_one.to_dict()
            if hasattr(user_subscriptions_one, "to_dict")
            else vars(user_subscriptions_one)
        )
        if user_subscriptions_one
        else user_subscriptions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_subscriptions_one": user_subscriptions_one},
    }
    return res


async def post_user_subscriptions(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserSubscriptions,
):
    user_id: Union[int, float] = raw_data.user_id
    plan_id: Union[int, float] = raw_data.plan_id
    started_at_dt: str = convert_to_datetime(raw_data.started_at_dt)
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    is_active: Union[int, float] = raw_data.is_active
    payment_reference: str = raw_data.payment_reference

    record_to_be_added = {
        "plan_id": plan_id,
        "user_id": user_id,
        "is_active": is_active,
        "expires_at_dt": expires_at_dt,
        "started_at_dt": started_at_dt,
        "payment_reference": payment_reference,
    }
    new_user_subscriptions = models.UserSubscriptions(**record_to_be_added)
    db.add(new_user_subscriptions)
    db.commit()
    db.refresh(new_user_subscriptions)
    user_subscriptions_inserted_record = new_user_subscriptions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "user_subscriptions_inserted_record": user_subscriptions_inserted_record
        },
    }
    return res


async def put_user_subscriptions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserSubscriptionsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    plan_id: Union[int, float] = raw_data.plan_id
    started_at_dt: str = convert_to_datetime(raw_data.started_at_dt)
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    is_active: Union[int, float] = raw_data.is_active
    payment_reference: str = raw_data.payment_reference

    query = db.query(models.UserSubscriptions)
    query = query.filter(and_(models.UserSubscriptions.id == id))
    user_subscriptions_edited_record = query.first()

    if user_subscriptions_edited_record:
        for key, value in {
            "id": id,
            "plan_id": plan_id,
            "user_id": user_id,
            "is_active": is_active,
            "expires_at_dt": expires_at_dt,
            "started_at_dt": started_at_dt,
            "payment_reference": payment_reference,
        }.items():
            setattr(user_subscriptions_edited_record, key, value)

        db.commit()

        db.refresh(user_subscriptions_edited_record)

        user_subscriptions_edited_record = (
            user_subscriptions_edited_record.to_dict()
            if hasattr(user_subscriptions_edited_record, "to_dict")
            else vars(user_subscriptions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_subscriptions_edited_record": user_subscriptions_edited_record},
    }
    return res


async def delete_user_subscriptions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserSubscriptions)
    query = query.filter(and_(models.UserSubscriptions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_subscriptions_deleted = record_to_delete.to_dict()
    else:
        user_subscriptions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_subscriptions_deleted": user_subscriptions_deleted},
    }
    return res


async def get_user_badges(
    request: Request,
    db: Session,
):

    query = db.query(models.UserBadges)

    user_badges_all = query.all()
    user_badges_all = (
        [new_data.to_dict() for new_data in user_badges_all]
        if user_badges_all
        else user_badges_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_badges_all": user_badges_all},
    }
    return res


async def get_user_badges_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserBadges)
    query = query.filter(and_(models.UserBadges.id == id))

    user_badges_one = query.first()

    user_badges_one = (
        (
            user_badges_one.to_dict()
            if hasattr(user_badges_one, "to_dict")
            else vars(user_badges_one)
        )
        if user_badges_one
        else user_badges_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_badges_one": user_badges_one},
    }
    return res


async def post_user_badges(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserBadges,
):
    user_id: Union[int, float] = raw_data.user_id
    badge_id: Union[int, float] = raw_data.badge_id
    awarded_at_dt: str = convert_to_datetime(raw_data.awarded_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "badge_id": badge_id,
        "awarded_at_dt": awarded_at_dt,
    }
    new_user_badges = models.UserBadges(**record_to_be_added)
    db.add(new_user_badges)
    db.commit()
    db.refresh(new_user_badges)
    user_badges_inserted_record = new_user_badges.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_badges_inserted_record": user_badges_inserted_record},
    }
    return res


async def put_user_badges_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserBadgesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    badge_id: Union[int, float] = raw_data.badge_id
    awarded_at_dt: str = convert_to_datetime(raw_data.awarded_at_dt)

    query = db.query(models.UserBadges)
    query = query.filter(and_(models.UserBadges.id == id))
    user_badges_edited_record = query.first()

    if user_badges_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "badge_id": badge_id,
            "awarded_at_dt": awarded_at_dt,
        }.items():
            setattr(user_badges_edited_record, key, value)

        db.commit()

        db.refresh(user_badges_edited_record)

        user_badges_edited_record = (
            user_badges_edited_record.to_dict()
            if hasattr(user_badges_edited_record, "to_dict")
            else vars(user_badges_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_badges_edited_record": user_badges_edited_record},
    }
    return res


async def get_topic_completion(
    request: Request,
    db: Session,
):

    query = db.query(models.TopicCompletion)

    topic_completion_all = query.all()
    topic_completion_all = (
        [new_data.to_dict() for new_data in topic_completion_all]
        if topic_completion_all
        else topic_completion_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"topic_completion_all": topic_completion_all},
    }
    return res


async def delete_user_badges_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserBadges)
    query = query.filter(and_(models.UserBadges.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_badges_deleted = record_to_delete.to_dict()
    else:
        user_badges_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_badges_deleted": user_badges_deleted},
    }
    return res


async def get_topic_completion_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TopicCompletion)
    query = query.filter(and_(models.TopicCompletion.id == id))

    topic_completion_one = query.first()

    topic_completion_one = (
        (
            topic_completion_one.to_dict()
            if hasattr(topic_completion_one, "to_dict")
            else vars(topic_completion_one)
        )
        if topic_completion_one
        else topic_completion_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"topic_completion_one": topic_completion_one},
    }
    return res


async def post_topic_completion(
    request: Request,
    db: Session,
    raw_data: schemas.PostTopicCompletion,
):
    user_id: Union[int, float] = raw_data.user_id
    topic_id: Union[int, float] = raw_data.topic_id
    is_completed: Union[int, float] = raw_data.is_completed
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "topic_id": topic_id,
        "is_completed": is_completed,
        "completed_at_dt": completed_at_dt,
    }
    new_topic_completion = models.TopicCompletion(**record_to_be_added)
    db.add(new_topic_completion)
    db.commit()
    db.refresh(new_topic_completion)
    topic_completion_inserted_record = new_topic_completion.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"topic_completion_inserted_record": topic_completion_inserted_record},
    }
    return res


async def put_topic_completion_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTopicCompletionId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    topic_id: Union[int, float] = raw_data.topic_id
    is_completed: Union[int, float] = raw_data.is_completed
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)

    query = db.query(models.TopicCompletion)
    query = query.filter(and_(models.TopicCompletion.id == id))
    topic_completion_edited_record = query.first()

    if topic_completion_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "topic_id": topic_id,
            "is_completed": is_completed,
            "completed_at_dt": completed_at_dt,
        }.items():
            setattr(topic_completion_edited_record, key, value)

        db.commit()

        db.refresh(topic_completion_edited_record)

        topic_completion_edited_record = (
            topic_completion_edited_record.to_dict()
            if hasattr(topic_completion_edited_record, "to_dict")
            else vars(topic_completion_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"topic_completion_edited_record": topic_completion_edited_record},
    }
    return res


async def delete_topic_completion_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TopicCompletion)
    query = query.filter(and_(models.TopicCompletion.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        topic_completion_deleted = record_to_delete.to_dict()
    else:
        topic_completion_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"topic_completion_deleted": topic_completion_deleted},
    }
    return res


async def delete_user_progress_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProgress)
    query = query.filter(and_(models.UserProgress.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_progress_deleted = record_to_delete.to_dict()
    else:
        user_progress_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_progress_deleted": user_progress_deleted},
    }
    return res


async def get_syllabus_topics(
    request: Request,
    db: Session,
):

    query = db.query(models.SyllabusTopics)

    syllabus_topics_all = query.all()
    syllabus_topics_all = (
        [new_data.to_dict() for new_data in syllabus_topics_all]
        if syllabus_topics_all
        else syllabus_topics_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"syllabus_topics_all": syllabus_topics_all},
    }
    return res


async def get_syllabus_topics_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SyllabusTopics)
    query = query.filter(and_(models.SyllabusTopics.id == id))

    syllabus_topics_one = query.first()

    syllabus_topics_one = (
        (
            syllabus_topics_one.to_dict()
            if hasattr(syllabus_topics_one, "to_dict")
            else vars(syllabus_topics_one)
        )
        if syllabus_topics_one
        else syllabus_topics_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"syllabus_topics_one": syllabus_topics_one},
    }
    return res


async def post_syllabus_topics(
    request: Request,
    db: Session,
    raw_data: schemas.PostSyllabusTopics,
):
    chapter_id: Union[int, float] = raw_data.chapter_id
    title: str = raw_data.title
    description: str = raw_data.description
    sort_order: Union[int, float] = raw_data.sort_order
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "title": title,
        "chapter_id": chapter_id,
        "sort_order": sort_order,
        "description": description,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_syllabus_topics = models.SyllabusTopics(**record_to_be_added)
    db.add(new_syllabus_topics)
    db.commit()
    db.refresh(new_syllabus_topics)
    syllabus_topics_inserted_record = new_syllabus_topics.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"syllabus_topics_inserted_record": syllabus_topics_inserted_record},
    }
    return res


async def put_syllabus_topics_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSyllabusTopicsId,
):
    id: str = raw_data.id
    chapter_id: Union[int, float] = raw_data.chapter_id
    title: str = raw_data.title
    description: str = raw_data.description
    sort_order: Union[int, float] = raw_data.sort_order
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.SyllabusTopics)
    query = query.filter(and_(models.SyllabusTopics.id == id))
    syllabus_topics_edited_record = query.first()

    if syllabus_topics_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "chapter_id": chapter_id,
            "sort_order": sort_order,
            "description": description,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(syllabus_topics_edited_record, key, value)

        db.commit()

        db.refresh(syllabus_topics_edited_record)

        syllabus_topics_edited_record = (
            syllabus_topics_edited_record.to_dict()
            if hasattr(syllabus_topics_edited_record, "to_dict")
            else vars(syllabus_topics_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"syllabus_topics_edited_record": syllabus_topics_edited_record},
    }
    return res


async def delete_syllabus_topics_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SyllabusTopics)
    query = query.filter(and_(models.SyllabusTopics.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        syllabus_topics_deleted = record_to_delete.to_dict()
    else:
        syllabus_topics_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"syllabus_topics_deleted": syllabus_topics_deleted},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res
