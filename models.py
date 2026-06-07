from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class Badges(Base):
    __tablename__ = "badges"

    id = Column(Integer, primary_key=True, autoincrement=True)
    badge_key = Column(String)
    title = Column(String)
    description = Column(String, nullable=True)
    icon_name = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Bookmarks(Base):
    __tablename__ = "bookmarks"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    content_type = Column(String)
    content_id = Column(Integer)
    personal_note = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ChapterCompletion(Base):
    __tablename__ = "chapter_completion"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    chapter_id = Column(Integer)
    is_completed = Column(Integer, nullable=True)
    completion_percent = Column(Float, nullable=True)
    completed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class LeaderboardEntries(Base):
    __tablename__ = "leaderboard_entries"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    period_type = Column(String)
    period_label = Column(String, nullable=True)
    total_score = Column(Float, nullable=True)
    mtp_attempts_count = Column(Integer, nullable=True)
    pyq_accuracy_percent = Column(Float, nullable=True)
    rank = Column(Integer, nullable=True)
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class MockTestPapers(Base):
    __tablename__ = "mock_test_papers"

    id = Column(Integer, primary_key=True, autoincrement=True)
    paper_id = Column(Integer)
    title = Column(String)
    release_month = Column(String, nullable=True)
    release_year = Column(Integer, nullable=True)
    duration_minutes = Column(Integer)
    total_marks = Column(Integer)
    is_official_icai = Column(Integer, nullable=True)
    is_active = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class MtpAttemptAnswers(Base):
    __tablename__ = "mtp_attempt_answers"

    id = Column(Integer, primary_key=True, autoincrement=True)
    mtp_attempt_id = Column(Integer)
    question_id = Column(Integer)
    selected_answer = Column(String, nullable=True)
    is_correct = Column(Integer, nullable=True)
    is_flagged = Column(Integer, nullable=True)
    time_spent_seconds = Column(Integer, nullable=True)
    marks_awarded = Column(Float, nullable=True)


class MtpAttempts(Base):
    __tablename__ = "mtp_attempts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    mtp_id = Column(Integer)
    started_at_dt = Column(DateTime, server_default=text_sql("now()"))
    submitted_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    is_auto_submitted = Column(Integer, nullable=True)
    total_score = Column(Float, nullable=True)
    total_marks = Column(Integer, nullable=True)
    accuracy_percent = Column(Float, nullable=True)
    time_spent_seconds = Column(Integer, nullable=True)
    status = Column(String)


class MtpQuestions(Base):
    __tablename__ = "mtp_questions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    mtp_id = Column(Integer)
    question_id = Column(Integer)
    section_label = Column(String, nullable=True)
    sort_order = Column(Integer)


class Notifications(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    title = Column(String)
    body = Column(String, nullable=True)
    notification_type = Column(String, nullable=True)
    is_read = Column(Integer, nullable=True)
    sent_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class OnboardingAssessments(Base):
    __tablename__ = "onboarding_assessments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    paper_id = Column(Integer)
    question_id = Column(Integer)
    selected_answer = Column(String, nullable=True)
    is_correct = Column(Integer, nullable=True)
    assessed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Papers(Base):
    __tablename__ = "papers"

    id = Column(Integer, primary_key=True, autoincrement=True)
    paper_number = Column(Integer)
    title = Column(String)
    short_code = Column(String)
    duration_minutes = Column(Integer)
    total_marks = Column(Integer)
    syllabus_year = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Profiles(Base):
    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    name = Column(String)
    icai_enrollment_number = Column(String, nullable=True)
    exam_attempt_date = Column(String, nullable=True)
    subscription_tier = Column(String, nullable=True)
    streak_count = Column(Integer, nullable=True)
    last_active_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PyqAttempts(Base):
    __tablename__ = "pyq_attempts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    question_id = Column(Integer)
    selected_answer = Column(String, nullable=True)
    is_correct = Column(Integer, nullable=True)
    time_spent_seconds = Column(Integer, nullable=True)
    attempted_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Questions(Base):
    __tablename__ = "questions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    paper_id = Column(Integer)
    chapter_id = Column(Integer, nullable=True)
    topic_id = Column(Integer, nullable=True)
    chapter = Column(String, nullable=True)
    topic = Column(String, nullable=True)
    source_type = Column(String)
    question_format = Column(String)
    question_text = Column(String)
    options = Column(String, nullable=True)
    correct_answer = Column(String)
    explanation = Column(String, nullable=True)
    difficulty_level = Column(String, nullable=True)
    marks = Column(Float, nullable=True)
    pyq_year = Column(Integer, nullable=True)
    pyq_attempt = Column(String, nullable=True)
    icai_source_reference = Column(String, nullable=True)
    is_active = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class StreakLogs(Base):
    __tablename__ = "streak_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    activity_date = Column(String)
    activity_type = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class StudyNotes(Base):
    __tablename__ = "study_notes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    chapter_id = Column(Integer, nullable=True)
    topic_id = Column(Integer, nullable=True)
    title = Column(String)
    content = Column(String)
    note_type = Column(String)
    is_downloadable = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class StudyPlanTasks(Base):
    __tablename__ = "study_plan_tasks"

    id = Column(Integer, primary_key=True, autoincrement=True)
    study_plan_id = Column(Integer)
    scheduled_date = Column(String)
    task_type = Column(String)
    content_type = Column(String, nullable=True)
    content_id = Column(Integer, nullable=True)
    title = Column(String)
    estimated_minutes = Column(Integer, nullable=True)
    is_completed = Column(Integer, nullable=True)
    completed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    sort_order = Column(Integer, nullable=True)


class StudyPlans(Base):
    __tablename__ = "study_plans"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    plan_name = Column(String)
    exam_date = Column(String)
    daily_hours = Column(Float)
    is_active = Column(Integer, nullable=True)
    generated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SubscriptionPlans(Base):
    __tablename__ = "subscription_plans"

    id = Column(Integer, primary_key=True, autoincrement=True)
    plan_key = Column(String)
    title = Column(String)
    price = Column(Float)
    duration_days = Column(Integer)
    max_mtp_per_month = Column(Integer, nullable=True)
    has_full_analytics = Column(Integer, nullable=True)
    has_offline_access = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SyllabusChapters(Base):
    __tablename__ = "syllabus_chapters"

    id = Column(Integer, primary_key=True, autoincrement=True)
    paper_id = Column(Integer)
    chapter_number = Column(Integer)
    title = Column(String)
    description = Column(String, nullable=True)
    is_revised = Column(Integer, nullable=True)
    sort_order = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SyllabusTopics(Base):
    __tablename__ = "syllabus_topics"

    id = Column(Integer, primary_key=True, autoincrement=True)
    chapter_id = Column(Integer)
    title = Column(String)
    description = Column(String, nullable=True)
    sort_order = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class TopicCompletion(Base):
    __tablename__ = "topic_completion"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    topic_id = Column(Integer)
    is_completed = Column(Integer, nullable=True)
    completed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserBadges(Base):
    __tablename__ = "user_badges"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    badge_id = Column(Integer)
    awarded_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserProgress(Base):
    __tablename__ = "user_progress"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    content_type = Column(String)
    content_id = Column(Integer)
    status = Column(String, nullable=True)
    score = Column(Float, nullable=True)
    accuracy_percent = Column(Float, nullable=True)
    time_spent_seconds = Column(Integer, nullable=True)
    attempted_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserSubscriptions(Base):
    __tablename__ = "user_subscriptions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    plan_id = Column(Integer)
    started_at_dt = Column(DateTime, server_default=text_sql("now()"))
    expires_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    is_active = Column(Integer, nullable=True)
    payment_reference = Column(String, nullable=True)


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


