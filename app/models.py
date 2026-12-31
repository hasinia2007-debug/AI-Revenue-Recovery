from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


class PaymentStatus(str, Enum):
    paid = "paid"
    failed = "failed"
    pending = "pending"
    recovered = "recovered"


class PaymentCreate(BaseModel):
    id: str = Field(min_length=1, max_length=100)
    customer: str = Field(min_length=1, max_length=200)
    amount: float = Field(gt=0)
    currency: str = Field(default="USD", min_length=3, max_length=3)
    status: PaymentStatus = PaymentStatus.pending
    recovered_amount: float = Field(default=0, ge=0)
    recovery_attempts: int = Field(default=0, ge=0)
    payment_date: datetime | None = None
    failure_reason: str | None = Field(default=None, max_length=500)


class PaymentResponse(PaymentCreate):
    payment_date: datetime


class DashboardSummary(BaseModel):
    total_payments: int
    total_value: float
    paid_value: float
    recovered_value: float
    at_risk_value: float
    recovery_rate: float
    failed_or_pending_count: int
    recovered_count: int
    by_status: dict[str, int]
    recent_payments: list[PaymentResponse]


class RecoveryPrediction(BaseModel):
    payment_id: str
    recovery_probability: float = Field(ge=0, le=100)
    risk_level: str
    factors: list[str]


class RetryRecommendation(BaseModel):
    payment_id: str
    recommended: bool
    retry_score: float = Field(ge=0, le=100)
    recommended_at: datetime
    channel: str
    reason: str


class ReminderRequest(BaseModel):
    payment_id: str
    customer: str = Field(min_length=1, max_length=200)
    amount: float = Field(gt=0)
    currency: str = Field(default="USD", min_length=3, max_length=3)
    tone: str = Field(default="friendly")
    channel: str = Field(default="email")


class ReminderResponse(BaseModel):
    payment_id: str
    channel: str
    subject: str
    message: str


class RevenueAnalytics(BaseModel):
    gross_revenue: float
    recovered_revenue: float
    at_risk_revenue: float
    net_revenue: float
    recovery_rate: float
    status_breakdown: dict[str, float]
    daily_revenue: list[dict[str, object]]
