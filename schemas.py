from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Badges(BaseModel):
    badge_key: str
    title: str
    description: Optional[str]=None
    icon_name: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadBadges(BaseModel):
    badge_key: str
    title: str
    description: Optional[str]=None
    icon_name: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Bookmarks(BaseModel):
    user_id: int
    content_type: str
    content_id: int
    personal_note: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadBookmarks(BaseModel):
    user_id: int
    content_type: str
    content_id: int
    personal_note: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ChapterCompletion(BaseModel):
    user_id: int
    chapter_id: int
    is_completed: Optional[Union[int, float]]=None
    completion_percent: Optional[float]=None
    completed_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadChapterCompletion(BaseModel):
    user_id: int
    chapter_id: int
    is_completed: Optional[Union[int, float]]=None
    completion_percent: Optional[float]=None
    completed_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class LeaderboardEntries(BaseModel):
    user_id: int
    period_type: str
    period_label: Optional[str]=None
    total_score: Optional[float]=None
    mtp_attempts_count: Optional[Union[int, float]]=None
    pyq_accuracy_percent: Optional[float]=None
    rank: Optional[Union[int, float]]=None
    updated_at_dt: Optional[Any]=None


class ReadLeaderboardEntries(BaseModel):
    user_id: int
    period_type: str
    period_label: Optional[str]=None
    total_score: Optional[float]=None
    mtp_attempts_count: Optional[Union[int, float]]=None
    pyq_accuracy_percent: Optional[float]=None
    rank: Optional[Union[int, float]]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class MockTestPapers(BaseModel):
    paper_id: int
    title: str
    release_month: Optional[str]=None
    release_year: Optional[Union[int, float]]=None
    duration_minutes: int
    total_marks: int
    is_official_icai: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadMockTestPapers(BaseModel):
    paper_id: int
    title: str
    release_month: Optional[str]=None
    release_year: Optional[Union[int, float]]=None
    duration_minutes: int
    total_marks: int
    is_official_icai: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class MtpAttemptAnswers(BaseModel):
    mtp_attempt_id: int
    question_id: int
    selected_answer: Optional[str]=None
    is_correct: Optional[Union[int, float]]=None
    is_flagged: Optional[Union[int, float]]=None
    time_spent_seconds: Optional[Union[int, float]]=None
    marks_awarded: Optional[float]=None


class ReadMtpAttemptAnswers(BaseModel):
    mtp_attempt_id: int
    question_id: int
    selected_answer: Optional[str]=None
    is_correct: Optional[Union[int, float]]=None
    is_flagged: Optional[Union[int, float]]=None
    time_spent_seconds: Optional[Union[int, float]]=None
    marks_awarded: Optional[float]=None
    class Config:
        from_attributes = True


class MtpAttempts(BaseModel):
    user_id: int
    mtp_id: int
    started_at_dt: Any
    submitted_at_dt: Optional[Any]=None
    is_auto_submitted: Optional[Union[int, float]]=None
    total_score: Optional[float]=None
    total_marks: Optional[Union[int, float]]=None
    accuracy_percent: Optional[float]=None
    time_spent_seconds: Optional[Union[int, float]]=None
    status: str


class ReadMtpAttempts(BaseModel):
    user_id: int
    mtp_id: int
    started_at_dt: Any
    submitted_at_dt: Optional[Any]=None
    is_auto_submitted: Optional[Union[int, float]]=None
    total_score: Optional[float]=None
    total_marks: Optional[Union[int, float]]=None
    accuracy_percent: Optional[float]=None
    time_spent_seconds: Optional[Union[int, float]]=None
    status: str
    class Config:
        from_attributes = True


class MtpQuestions(BaseModel):
    mtp_id: int
    question_id: int
    section_label: Optional[str]=None
    sort_order: int


class ReadMtpQuestions(BaseModel):
    mtp_id: int
    question_id: int
    section_label: Optional[str]=None
    sort_order: int
    class Config:
        from_attributes = True


class Notifications(BaseModel):
    user_id: int
    title: str
    body: Optional[str]=None
    notification_type: Optional[str]=None
    is_read: Optional[Union[int, float]]=None
    sent_at_dt: Optional[Any]=None


class ReadNotifications(BaseModel):
    user_id: int
    title: str
    body: Optional[str]=None
    notification_type: Optional[str]=None
    is_read: Optional[Union[int, float]]=None
    sent_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class OnboardingAssessments(BaseModel):
    user_id: int
    paper_id: int
    question_id: int
    selected_answer: Optional[str]=None
    is_correct: Optional[Union[int, float]]=None
    assessed_at_dt: Optional[Any]=None


class ReadOnboardingAssessments(BaseModel):
    user_id: int
    paper_id: int
    question_id: int
    selected_answer: Optional[str]=None
    is_correct: Optional[Union[int, float]]=None
    assessed_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Papers(BaseModel):
    paper_number: int
    title: str
    short_code: str
    duration_minutes: int
    total_marks: int
    syllabus_year: int
    created_at_dt: Optional[Any]=None


class ReadPapers(BaseModel):
    paper_number: int
    title: str
    short_code: str
    duration_minutes: int
    total_marks: int
    syllabus_year: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Profiles(BaseModel):
    user_id: int
    name: str
    icai_enrollment_number: Optional[str]=None
    exam_attempt_date: Optional[str]=None
    subscription_tier: Optional[str]=None
    streak_count: Optional[Union[int, float]]=None
    last_active_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadProfiles(BaseModel):
    user_id: int
    name: str
    icai_enrollment_number: Optional[str]=None
    exam_attempt_date: Optional[str]=None
    subscription_tier: Optional[str]=None
    streak_count: Optional[Union[int, float]]=None
    last_active_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PyqAttempts(BaseModel):
    user_id: int
    question_id: int
    selected_answer: Optional[str]=None
    is_correct: Optional[Union[int, float]]=None
    time_spent_seconds: Optional[Union[int, float]]=None
    attempted_at_dt: Optional[Any]=None


class ReadPyqAttempts(BaseModel):
    user_id: int
    question_id: int
    selected_answer: Optional[str]=None
    is_correct: Optional[Union[int, float]]=None
    time_spent_seconds: Optional[Union[int, float]]=None
    attempted_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Questions(BaseModel):
    paper_id: int
    chapter_id: Optional[Union[int, float]]=None
    topic_id: Optional[Union[int, float]]=None
    chapter: Optional[str]=None
    topic: Optional[str]=None
    source_type: str
    question_format: str
    question_text: str
    options: Optional[str]=None
    correct_answer: str
    explanation: Optional[str]=None
    difficulty_level: Optional[str]=None
    marks: Optional[float]=None
    pyq_year: Optional[Union[int, float]]=None
    pyq_attempt: Optional[str]=None
    icai_source_reference: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadQuestions(BaseModel):
    paper_id: int
    chapter_id: Optional[Union[int, float]]=None
    topic_id: Optional[Union[int, float]]=None
    chapter: Optional[str]=None
    topic: Optional[str]=None
    source_type: str
    question_format: str
    question_text: str
    options: Optional[str]=None
    correct_answer: str
    explanation: Optional[str]=None
    difficulty_level: Optional[str]=None
    marks: Optional[float]=None
    pyq_year: Optional[Union[int, float]]=None
    pyq_attempt: Optional[str]=None
    icai_source_reference: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class StreakLogs(BaseModel):
    user_id: int
    activity_date: str
    activity_type: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadStreakLogs(BaseModel):
    user_id: int
    activity_date: str
    activity_type: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class StudyNotes(BaseModel):
    chapter_id: Optional[Union[int, float]]=None
    topic_id: Optional[Union[int, float]]=None
    title: str
    content: str
    note_type: str
    is_downloadable: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadStudyNotes(BaseModel):
    chapter_id: Optional[Union[int, float]]=None
    topic_id: Optional[Union[int, float]]=None
    title: str
    content: str
    note_type: str
    is_downloadable: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class StudyPlanTasks(BaseModel):
    study_plan_id: int
    scheduled_date: str
    task_type: str
    content_type: Optional[str]=None
    content_id: Optional[Union[int, float]]=None
    title: str
    estimated_minutes: Optional[Union[int, float]]=None
    is_completed: Optional[Union[int, float]]=None
    completed_at_dt: Optional[Any]=None
    sort_order: Optional[Union[int, float]]=None


class ReadStudyPlanTasks(BaseModel):
    study_plan_id: int
    scheduled_date: str
    task_type: str
    content_type: Optional[str]=None
    content_id: Optional[Union[int, float]]=None
    title: str
    estimated_minutes: Optional[Union[int, float]]=None
    is_completed: Optional[Union[int, float]]=None
    completed_at_dt: Optional[Any]=None
    sort_order: Optional[Union[int, float]]=None
    class Config:
        from_attributes = True


class StudyPlans(BaseModel):
    user_id: int
    plan_name: str
    exam_date: str
    daily_hours: float
    is_active: Optional[Union[int, float]]=None
    generated_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadStudyPlans(BaseModel):
    user_id: int
    plan_name: str
    exam_date: str
    daily_hours: float
    is_active: Optional[Union[int, float]]=None
    generated_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SubscriptionPlans(BaseModel):
    plan_key: str
    title: str
    price: float
    duration_days: int
    max_mtp_per_month: Optional[Union[int, float]]=None
    has_full_analytics: Optional[Union[int, float]]=None
    has_offline_access: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadSubscriptionPlans(BaseModel):
    plan_key: str
    title: str
    price: float
    duration_days: int
    max_mtp_per_month: Optional[Union[int, float]]=None
    has_full_analytics: Optional[Union[int, float]]=None
    has_offline_access: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SyllabusChapters(BaseModel):
    paper_id: int
    chapter_number: int
    title: str
    description: Optional[str]=None
    is_revised: Optional[Union[int, float]]=None
    sort_order: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadSyllabusChapters(BaseModel):
    paper_id: int
    chapter_number: int
    title: str
    description: Optional[str]=None
    is_revised: Optional[Union[int, float]]=None
    sort_order: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SyllabusTopics(BaseModel):
    chapter_id: int
    title: str
    description: Optional[str]=None
    sort_order: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadSyllabusTopics(BaseModel):
    chapter_id: int
    title: str
    description: Optional[str]=None
    sort_order: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class TopicCompletion(BaseModel):
    user_id: int
    topic_id: int
    is_completed: Optional[Union[int, float]]=None
    completed_at_dt: Optional[Any]=None


class ReadTopicCompletion(BaseModel):
    user_id: int
    topic_id: int
    is_completed: Optional[Union[int, float]]=None
    completed_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserBadges(BaseModel):
    user_id: int
    badge_id: int
    awarded_at_dt: Optional[Any]=None


class ReadUserBadges(BaseModel):
    user_id: int
    badge_id: int
    awarded_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserProgress(BaseModel):
    user_id: int
    content_type: str
    content_id: int
    status: Optional[str]=None
    score: Optional[float]=None
    accuracy_percent: Optional[float]=None
    time_spent_seconds: Optional[Union[int, float]]=None
    attempted_at_dt: Optional[Any]=None


class ReadUserProgress(BaseModel):
    user_id: int
    content_type: str
    content_id: int
    status: Optional[str]=None
    score: Optional[float]=None
    accuracy_percent: Optional[float]=None
    time_spent_seconds: Optional[Union[int, float]]=None
    attempted_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserSubscriptions(BaseModel):
    user_id: int
    plan_id: int
    started_at_dt: Any
    expires_at_dt: Optional[Any]=None
    is_active: Optional[Union[int, float]]=None
    payment_reference: Optional[str]=None


class ReadUserSubscriptions(BaseModel):
    user_id: int
    plan_id: int
    started_at_dt: Any
    expires_at_dt: Optional[Any]=None
    is_active: Optional[Union[int, float]]=None
    payment_reference: Optional[str]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostSubscriptionPlans(BaseModel):
    plan_key: str = Field(..., max_length=30)
    title: str = Field(..., max_length=100)
    price: Any = Field(...)
    duration_days: Union[int, float] = Field(...)
    max_mtp_per_month: Optional[Union[int, float]]=None
    has_full_analytics: Optional[Union[int, float]]=None
    has_offline_access: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSubscriptionPlansId(BaseModel):
    id: str = Field(..., max_length=100)
    plan_key: str = Field(..., max_length=30)
    title: str = Field(..., max_length=100)
    price: Any = Field(...)
    duration_days: Union[int, float] = Field(...)
    max_mtp_per_month: Optional[Union[int, float]]=None
    has_full_analytics: Optional[Union[int, float]]=None
    has_offline_access: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostMtpQuestions(BaseModel):
    mtp_id: Union[int, float] = Field(...)
    question_id: Union[int, float] = Field(...)
    section_label: Optional[str]=None
    sort_order: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PostMtpAttempts(BaseModel):
    user_id: Union[int, float] = Field(...)
    mtp_id: Union[int, float] = Field(...)
    started_at_dt: str = Field(..., max_length=100)
    submitted_at_dt: Optional[str]=None
    is_auto_submitted: Optional[Union[int, float]]=None
    total_score: Optional[Any]=None
    total_marks: Optional[Union[int, float]]=None
    accuracy_percent: Optional[Any]=None
    time_spent_seconds: Optional[Union[int, float]]=None
    status: str = Field(..., max_length=20)

    class Config:
        from_attributes = True



class PutMtpQuestionsId(BaseModel):
    id: str = Field(..., max_length=100)
    mtp_id: Union[int, float] = Field(...)
    question_id: Union[int, float] = Field(...)
    section_label: Optional[str]=None
    sort_order: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PutMtpAttemptsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    mtp_id: Union[int, float] = Field(...)
    started_at_dt: str = Field(..., max_length=100)
    submitted_at_dt: Optional[str]=None
    is_auto_submitted: Optional[Union[int, float]]=None
    total_score: Optional[Any]=None
    total_marks: Optional[Union[int, float]]=None
    accuracy_percent: Optional[Any]=None
    time_spent_seconds: Optional[Union[int, float]]=None
    status: str = Field(..., max_length=20)

    class Config:
        from_attributes = True



class PostPyqAttempts(BaseModel):
    user_id: Union[int, float] = Field(...)
    question_id: Union[int, float] = Field(...)
    selected_answer: Optional[str]=None
    is_correct: Optional[Union[int, float]]=None
    time_spent_seconds: Optional[Union[int, float]]=None
    attempted_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPyqAttemptsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    question_id: Union[int, float] = Field(...)
    selected_answer: Optional[str]=None
    is_correct: Optional[Union[int, float]]=None
    time_spent_seconds: Optional[Union[int, float]]=None
    attempted_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostQuestions(BaseModel):
    paper_id: Union[int, float] = Field(...)
    chapter_id: Optional[Union[int, float]]=None
    topic_id: Optional[Union[int, float]]=None
    chapter: Optional[str]=None
    topic: Optional[str]=None
    source_type: str = Field(..., max_length=10)
    question_format: str = Field(..., max_length=20)
    question_text: str = Field(..., max_length=100)
    options: Optional[str]=None
    correct_answer: str = Field(..., max_length=100)
    explanation: Optional[str]=None
    difficulty_level: Optional[str]=None
    marks: Optional[Any]=None
    pyq_year: Optional[Union[int, float]]=None
    pyq_attempt: Optional[str]=None
    icai_source_reference: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutQuestionsId(BaseModel):
    id: str = Field(..., max_length=100)
    paper_id: Union[int, float] = Field(...)
    chapter_id: Optional[Union[int, float]]=None
    topic_id: Optional[Union[int, float]]=None
    chapter: Optional[str]=None
    topic: Optional[str]=None
    source_type: str = Field(..., max_length=10)
    question_format: str = Field(..., max_length=20)
    question_text: str = Field(..., max_length=100)
    options: Optional[str]=None
    correct_answer: str = Field(..., max_length=100)
    explanation: Optional[str]=None
    difficulty_level: Optional[str]=None
    marks: Optional[Any]=None
    pyq_year: Optional[Union[int, float]]=None
    pyq_attempt: Optional[str]=None
    icai_source_reference: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostNotifications(BaseModel):
    user_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=255)
    body: Optional[str]=None
    notification_type: Optional[str]=None
    is_read: Optional[Union[int, float]]=None
    sent_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNotificationsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=255)
    body: Optional[str]=None
    notification_type: Optional[str]=None
    is_read: Optional[Union[int, float]]=None
    sent_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSyllabusChapters(BaseModel):
    paper_id: Union[int, float] = Field(...)
    chapter_number: Union[int, float] = Field(...)
    title: str = Field(..., max_length=255)
    description: Optional[str]=None
    is_revised: Optional[Union[int, float]]=None
    sort_order: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSyllabusChaptersId(BaseModel):
    id: str = Field(..., max_length=100)
    paper_id: Union[int, float] = Field(...)
    chapter_number: Union[int, float] = Field(...)
    title: str = Field(..., max_length=255)
    description: Optional[str]=None
    is_revised: Optional[Union[int, float]]=None
    sort_order: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostStudyPlanTasks(BaseModel):
    study_plan_id: Union[int, float] = Field(...)
    scheduled_date: str = Field(..., max_length=100)
    task_type: str = Field(..., max_length=20)
    content_type: Optional[str]=None
    content_id: Optional[Union[int, float]]=None
    title: str = Field(..., max_length=255)
    estimated_minutes: Optional[Union[int, float]]=None
    is_completed: Optional[Union[int, float]]=None
    completed_at_dt: Optional[str]=None
    sort_order: Optional[Union[int, float]]=None

    class Config:
        from_attributes = True



class PostPapers(BaseModel):
    paper_number: Union[int, float] = Field(...)
    title: str = Field(..., max_length=255)
    short_code: str = Field(..., max_length=20)
    duration_minutes: Union[int, float] = Field(...)
    total_marks: Union[int, float] = Field(...)
    syllabus_year: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPapersId(BaseModel):
    id: str = Field(..., max_length=100)
    paper_number: Union[int, float] = Field(...)
    title: str = Field(..., max_length=255)
    short_code: str = Field(..., max_length=20)
    duration_minutes: Union[int, float] = Field(...)
    total_marks: Union[int, float] = Field(...)
    syllabus_year: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStudyPlanTasksId(BaseModel):
    id: str = Field(..., max_length=100)
    study_plan_id: Union[int, float] = Field(...)
    scheduled_date: str = Field(..., max_length=100)
    task_type: str = Field(..., max_length=20)
    content_type: Optional[str]=None
    content_id: Optional[Union[int, float]]=None
    title: str = Field(..., max_length=255)
    estimated_minutes: Optional[Union[int, float]]=None
    is_completed: Optional[Union[int, float]]=None
    completed_at_dt: Optional[str]=None
    sort_order: Optional[Union[int, float]]=None

    class Config:
        from_attributes = True



class PostStreakLogs(BaseModel):
    user_id: Union[int, float] = Field(...)
    activity_date: str = Field(..., max_length=100)
    activity_type: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostOnboardingAssessments(BaseModel):
    user_id: Union[int, float] = Field(...)
    paper_id: Union[int, float] = Field(...)
    question_id: Union[int, float] = Field(...)
    selected_answer: Optional[str]=None
    is_correct: Optional[Union[int, float]]=None
    assessed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutOnboardingAssessmentsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    paper_id: Union[int, float] = Field(...)
    question_id: Union[int, float] = Field(...)
    selected_answer: Optional[str]=None
    is_correct: Optional[Union[int, float]]=None
    assessed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserProgress(BaseModel):
    user_id: Union[int, float] = Field(...)
    content_type: str = Field(..., max_length=20)
    content_id: Union[int, float] = Field(...)
    status: Optional[str]=None
    score: Optional[Any]=None
    accuracy_percent: Optional[Any]=None
    time_spent_seconds: Optional[Union[int, float]]=None
    attempted_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserProgressId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    content_type: str = Field(..., max_length=20)
    content_id: Union[int, float] = Field(...)
    status: Optional[str]=None
    score: Optional[Any]=None
    accuracy_percent: Optional[Any]=None
    time_spent_seconds: Optional[Union[int, float]]=None
    attempted_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostLeaderboardEntries(BaseModel):
    user_id: Union[int, float] = Field(...)
    period_type: str = Field(..., max_length=20)
    period_label: Optional[str]=None
    total_score: Optional[Any]=None
    mtp_attempts_count: Optional[Union[int, float]]=None
    pyq_accuracy_percent: Optional[Any]=None
    rank: Optional[Union[int, float]]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutLeaderboardEntriesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    period_type: str = Field(..., max_length=20)
    period_label: Optional[str]=None
    total_score: Optional[Any]=None
    mtp_attempts_count: Optional[Union[int, float]]=None
    pyq_accuracy_percent: Optional[Any]=None
    rank: Optional[Union[int, float]]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostChapterCompletion(BaseModel):
    user_id: Union[int, float] = Field(...)
    chapter_id: Union[int, float] = Field(...)
    is_completed: Optional[Union[int, float]]=None
    completion_percent: Optional[Any]=None
    completed_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutChapterCompletionId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    chapter_id: Union[int, float] = Field(...)
    is_completed: Optional[Union[int, float]]=None
    completion_percent: Optional[Any]=None
    completed_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostStudyPlans(BaseModel):
    user_id: Union[int, float] = Field(...)
    plan_name: str = Field(..., max_length=150)
    exam_date: str = Field(..., max_length=100)
    daily_hours: Any = Field(...)
    is_active: Optional[Union[int, float]]=None
    generated_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStudyPlansId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    plan_name: str = Field(..., max_length=150)
    exam_date: str = Field(..., max_length=100)
    daily_hours: Any = Field(...)
    is_active: Optional[Union[int, float]]=None
    generated_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStreakLogsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    activity_date: str = Field(..., max_length=100)
    activity_type: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostMockTestPapers(BaseModel):
    paper_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=200)
    release_month: Optional[str]=None
    release_year: Optional[Union[int, float]]=None
    duration_minutes: Union[int, float] = Field(...)
    total_marks: Union[int, float] = Field(...)
    is_official_icai: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMockTestPapersId(BaseModel):
    id: str = Field(..., max_length=100)
    paper_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=200)
    release_month: Optional[str]=None
    release_year: Optional[Union[int, float]]=None
    duration_minutes: Union[int, float] = Field(...)
    total_marks: Union[int, float] = Field(...)
    is_official_icai: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostMtpAttemptAnswers(BaseModel):
    mtp_attempt_id: Union[int, float] = Field(...)
    question_id: Union[int, float] = Field(...)
    selected_answer: Optional[str]=None
    is_correct: Optional[Union[int, float]]=None
    is_flagged: Optional[Union[int, float]]=None
    time_spent_seconds: Optional[Union[int, float]]=None
    marks_awarded: Optional[Any]=None

    class Config:
        from_attributes = True



class PostBadges(BaseModel):
    badge_key: str = Field(..., max_length=50)
    title: str = Field(..., max_length=100)
    description: Optional[str]=None
    icon_name: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutBadgesId(BaseModel):
    id: str = Field(..., max_length=100)
    badge_key: str = Field(..., max_length=50)
    title: str = Field(..., max_length=100)
    description: Optional[str]=None
    icon_name: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    icai_enrollment_number: Optional[str]=None
    exam_attempt_date: Optional[str]=None
    subscription_tier: Optional[str]=None
    streak_count: Optional[Union[int, float]]=None
    last_active_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    icai_enrollment_number: Optional[str]=None
    exam_attempt_date: Optional[str]=None
    subscription_tier: Optional[str]=None
    streak_count: Optional[Union[int, float]]=None
    last_active_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostStudyNotes(BaseModel):
    chapter_id: Optional[Union[int, float]]=None
    topic_id: Optional[Union[int, float]]=None
    title: str = Field(..., max_length=255)
    content: str = Field(..., max_length=100)
    note_type: str = Field(..., max_length=30)
    is_downloadable: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStudyNotesId(BaseModel):
    id: str = Field(..., max_length=100)
    chapter_id: Optional[Union[int, float]]=None
    topic_id: Optional[Union[int, float]]=None
    title: str = Field(..., max_length=255)
    content: str = Field(..., max_length=100)
    note_type: str = Field(..., max_length=30)
    is_downloadable: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMtpAttemptAnswersId(BaseModel):
    id: str = Field(..., max_length=100)
    mtp_attempt_id: Union[int, float] = Field(...)
    question_id: Union[int, float] = Field(...)
    selected_answer: Optional[str]=None
    is_correct: Optional[Union[int, float]]=None
    is_flagged: Optional[Union[int, float]]=None
    time_spent_seconds: Optional[Union[int, float]]=None
    marks_awarded: Optional[Any]=None

    class Config:
        from_attributes = True



class PostBookmarks(BaseModel):
    user_id: Union[int, float] = Field(...)
    content_type: str = Field(..., max_length=20)
    content_id: Union[int, float] = Field(...)
    personal_note: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutBookmarksId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    content_type: str = Field(..., max_length=20)
    content_id: Union[int, float] = Field(...)
    personal_note: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserSubscriptions(BaseModel):
    user_id: Union[int, float] = Field(...)
    plan_id: Union[int, float] = Field(...)
    started_at_dt: str = Field(..., max_length=100)
    expires_at_dt: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    payment_reference: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserSubscriptionsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    plan_id: Union[int, float] = Field(...)
    started_at_dt: str = Field(..., max_length=100)
    expires_at_dt: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    payment_reference: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserBadges(BaseModel):
    user_id: Union[int, float] = Field(...)
    badge_id: Union[int, float] = Field(...)
    awarded_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserBadgesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    badge_id: Union[int, float] = Field(...)
    awarded_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostTopicCompletion(BaseModel):
    user_id: Union[int, float] = Field(...)
    topic_id: Union[int, float] = Field(...)
    is_completed: Optional[Union[int, float]]=None
    completed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutTopicCompletionId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    topic_id: Union[int, float] = Field(...)
    is_completed: Optional[Union[int, float]]=None
    completed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSyllabusTopics(BaseModel):
    chapter_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=255)
    description: Optional[str]=None
    sort_order: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSyllabusTopicsId(BaseModel):
    id: str = Field(..., max_length=100)
    chapter_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=255)
    description: Optional[str]=None
    sort_order: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetSubscriptionPlansIdQueryParams(BaseModel):
    """Query parameter validation for get_subscription_plans_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSubscriptionPlansIdQueryParams(BaseModel):
    """Query parameter validation for delete_subscription_plans_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMtpAttemptsIdQueryParams(BaseModel):
    """Query parameter validation for get_mtp_attempts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMtpAttemptsIdQueryParams(BaseModel):
    """Query parameter validation for delete_mtp_attempts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPyqAttemptsIdQueryParams(BaseModel):
    """Query parameter validation for get_pyq_attempts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePyqAttemptsIdQueryParams(BaseModel):
    """Query parameter validation for delete_pyq_attempts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetQuestionsIdQueryParams(BaseModel):
    """Query parameter validation for get_questions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMtpQuestionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_mtp_questions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteQuestionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_questions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMtpQuestionsIdQueryParams(BaseModel):
    """Query parameter validation for get_mtp_questions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for get_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSyllabusChaptersIdQueryParams(BaseModel):
    """Query parameter validation for get_syllabus_chapters_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSyllabusChaptersIdQueryParams(BaseModel):
    """Query parameter validation for delete_syllabus_chapters_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetStudyPlanTasksIdQueryParams(BaseModel):
    """Query parameter validation for get_study_plan_tasks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPapersIdQueryParams(BaseModel):
    """Query parameter validation for get_papers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePapersIdQueryParams(BaseModel):
    """Query parameter validation for delete_papers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStudyPlanTasksIdQueryParams(BaseModel):
    """Query parameter validation for delete_study_plan_tasks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetStreakLogsIdQueryParams(BaseModel):
    """Query parameter validation for get_streak_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetOnboardingAssessmentsIdQueryParams(BaseModel):
    """Query parameter validation for get_onboarding_assessments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetLeaderboardEntriesIdQueryParams(BaseModel):
    """Query parameter validation for get_leaderboard_entries_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteOnboardingAssessmentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_onboarding_assessments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserProgressIdQueryParams(BaseModel):
    """Query parameter validation for get_user_progress_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteLeaderboardEntriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_leaderboard_entries_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetChapterCompletionIdQueryParams(BaseModel):
    """Query parameter validation for get_chapter_completion_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteChapterCompletionIdQueryParams(BaseModel):
    """Query parameter validation for delete_chapter_completion_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetStudyPlansIdQueryParams(BaseModel):
    """Query parameter validation for get_study_plans_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStudyPlansIdQueryParams(BaseModel):
    """Query parameter validation for delete_study_plans_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStreakLogsIdQueryParams(BaseModel):
    """Query parameter validation for delete_streak_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMockTestPapersIdQueryParams(BaseModel):
    """Query parameter validation for get_mock_test_papers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMockTestPapersIdQueryParams(BaseModel):
    """Query parameter validation for delete_mock_test_papers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetBadgesIdQueryParams(BaseModel):
    """Query parameter validation for get_badges_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBadgesIdQueryParams(BaseModel):
    """Query parameter validation for delete_badges_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMtpAttemptAnswersIdQueryParams(BaseModel):
    """Query parameter validation for get_mtp_attempt_answers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetStudyNotesIdQueryParams(BaseModel):
    """Query parameter validation for get_study_notes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStudyNotesIdQueryParams(BaseModel):
    """Query parameter validation for delete_study_notes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMtpAttemptAnswersIdQueryParams(BaseModel):
    """Query parameter validation for delete_mtp_attempt_answers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetBookmarksIdQueryParams(BaseModel):
    """Query parameter validation for get_bookmarks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBookmarksIdQueryParams(BaseModel):
    """Query parameter validation for delete_bookmarks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserSubscriptionsIdQueryParams(BaseModel):
    """Query parameter validation for get_user_subscriptions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserSubscriptionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_subscriptions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserBadgesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_badges_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserBadgesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_badges_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetTopicCompletionIdQueryParams(BaseModel):
    """Query parameter validation for get_topic_completion_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteTopicCompletionIdQueryParams(BaseModel):
    """Query parameter validation for delete_topic_completion_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserProgressIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_progress_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSyllabusTopicsIdQueryParams(BaseModel):
    """Query parameter validation for get_syllabus_topics_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSyllabusTopicsIdQueryParams(BaseModel):
    """Query parameter validation for delete_syllabus_topics_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
