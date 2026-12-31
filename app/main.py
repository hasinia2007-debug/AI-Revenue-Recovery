from collections import defaultdict
from datetime import datetime, timedelta, timezone
from typing import Annotated

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import HTMLResponse

from app.models import (
    DashboardSummary,
    PaymentCreate,
    PaymentResponse,
    PaymentStatus,
    RecoveryPrediction,
    ReminderRequest,
    ReminderResponse,
    RetryRecommendation,
    RevenueAnalytics,
)

app = FastAPI(
    title="AI Revenue Recovery API",
    description="Payment recovery dashboard API",
    version="0.1.0",
)

_payments: dict[str, dict] = {}


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _seed_payments() -> None:
    if _payments:
        return

    seed_data = [
        {
            "id": "pay-1001",
            "customer": "Northstar Labs",
            "amount": 12500.0,
            "currency": "USD",
            "status": PaymentStatus.paid,
            "recovered_amount": 0.0,
            "recovery_attempts": 0,
            "payment_date": datetime.fromisoformat("2026-12-28T09:15:00+00:00"),
        },
        {
            "id": "pay-1002",
            "customer": "BrightWorks",
            "amount": 4800.0,
            "currency": "USD",
            "status": PaymentStatus.failed,
            "recovered_amount": 0.0,
            "recovery_attempts": 2,
            "payment_date": datetime.fromisoformat("2026-12-29T11:30:00+00:00"),
        },
        {
            "id": "pay-1003",
            "customer": "Vector Systems",
            "amount": 3200.0,
            "currency": "USD",
            "status": PaymentStatus.recovered,
            "recovered_amount": 3200.0,
            "recovery_attempts": 1,
            "payment_date": datetime.fromisoformat("2026-12-30T14:45:00+00:00"),
        },
        {
            "id": "pay-1004",
            "customer": "Harbor Data",
            "amount": 6700.0,
            "currency": "USD",
            "status": PaymentStatus.pending,
            "recovered_amount": 0.0,
            "recovery_attempts": 0,
            "payment_date": datetime.fromisoformat("2026-12-31T08:00:00+00:00"),
        },
    ]
    _payments.update({payment["id"]: payment for payment in seed_data})


_seed_payments()


@app.get("/", response_class=HTMLResponse)
def payment_dashboard() -> str:
    return """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>AI Revenue Recovery Dashboard</title>
  <style>
    :root { color-scheme: dark; --bg:#07111f; --panel:#101e32; --muted:#91a4bf; --green:#35d39a; --red:#ff6b7a; --blue:#5aa7ff; }
    * { box-sizing:border-box; }
    body { margin:0; font-family:Inter,Segoe UI,sans-serif; background:var(--bg); color:#eef5ff; }
    header { padding:28px 32px; border-bottom:1px solid #22334d; }
    h1 { margin:0 0 6px; font-size:28px; } p { margin:0; color:var(--muted); }
    main { max-width:1180px; margin:auto; padding:28px 32px 48px; }
    .cards { display:grid; grid-template-columns:repeat(auto-fit,minmax(210px,1fr)); gap:16px; margin-bottom:24px; }
    .card,.panel { background:var(--panel); border:1px solid #22334d; border-radius:14px; padding:20px; }
    .label { color:var(--muted); font-size:13px; text-transform:uppercase; letter-spacing:.08em; }
    .value { font-size:29px; font-weight:700; margin-top:8px; }
    .green { color:var(--green); } .red { color:var(--red); } .blue { color:var(--blue); }
    table { width:100%; border-collapse:collapse; }
    th,td { text-align:left; padding:14px 12px; border-bottom:1px solid #22334d; }
    th { color:var(--muted); font-size:12px; text-transform:uppercase; }
    .badge { padding:5px 9px; border-radius:20px; font-size:12px; background:#22334d; }
    .error { color:var(--red); }
  </style>
</head>
<body>
  <header><h1>AI Revenue Recovery</h1><p>Payment dashboard and recovery intelligence</p></header>
  <main>
    <section class="cards" id="cards"></section>
    <section class="panel">
      <h2>Recent payments</h2>
      <table>
        <thead><tr><th>Payment</th><th>Customer</th><th>Amount</th><th>Status</th><th>Attempts</th></tr></thead>
        <tbody id="payments"></tbody>
      </table>
    </section>
  </main>
  <script>
    const money = (n,c='USD') => new Intl.NumberFormat('en-US',{style:'currency',currency:c}).format(n);
    async function load() {
      try {
        const [dashboard,payments] = await Promise.all([fetch('/dashboard').then(r=>r.json()),fetch('/payments').then(r=>r.json())]);
        const cards = [
          ['Total payments',dashboard.total_payments,''],
          ['Total value',money(dashboard.total_value),'blue'],
          ['Recovered',money(dashboard.recovered_value),'green'],
          ['At risk',money(dashboard.at_risk_value),'red'],
          ['Recovery rate',dashboard.recovery_rate+'%','green']
        ];
        document.getElementById('cards').innerHTML = cards.map(([label,value,cls]) =>
          `<div class="card"><div class="label">${label}</div><div class="value ${cls}">${value}</div></div>`).join('');
        document.getElementById('payments').innerHTML = payments.map(p =>
          `<tr><td>${p.id}</td><td>${p.customer}</td><td>${money(p.amount,p.currency)}</td><td><span class="badge">${p.status}</span></td><td>${p.recovery_attempts}</td></tr>`).join('');
      } catch (error) {
        document.querySelector('main').innerHTML = '<p class="error">Unable to load dashboard data.</p>';
      }
    }
    load();
  </script>
</body>
</html>"""


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/payments", response_model=PaymentResponse, status_code=201)
def create_payment(payment: PaymentCreate) -> PaymentResponse:
    if payment.id in _payments:
        raise HTTPException(status_code=409, detail="Payment ID already exists")

    data = payment.model_dump()
    data["payment_date"] = data["payment_date"] or _utc_now()
    _payments[payment.id] = data
    return PaymentResponse(**data)


@app.get("/payments", response_model=list[PaymentResponse])
def list_payments(
    status: Annotated[PaymentStatus | None, Query()] = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
) -> list[PaymentResponse]:
    payments = list(_payments.values())
    if status:
        payments = [payment for payment in payments if payment["status"] == status]
    payments.sort(key=lambda payment: payment["payment_date"], reverse=True)
    return [PaymentResponse(**payment) for payment in payments[:limit]]


@app.get("/dashboard", response_model=DashboardSummary)
def dashboard() -> DashboardSummary:
    payments = list(_payments.values())
    total_value = sum(float(payment["amount"]) for payment in payments)
    recovered_value = sum(
        float(payment["recovered_amount"]) for payment in payments
    )
    failed_value = sum(
        float(payment["amount"])
        for payment in payments
        if payment["status"] in {PaymentStatus.failed, PaymentStatus.pending}
    )
    paid_value = sum(
        float(payment["amount"])
        for payment in payments
        if payment["status"] == PaymentStatus.paid
    )
    recovered_count = sum(
        1 for payment in payments if payment["status"] == PaymentStatus.recovered
    )
    failed_count = sum(
        1
        for payment in payments
        if payment["status"] in {PaymentStatus.failed, PaymentStatus.pending}
    )
    recovery_rate = (
        recovered_value / (failed_value + recovered_value) * 100
        if failed_value + recovered_value
        else 0.0
    )

    by_status: dict[str, int] = defaultdict(int)
    for payment in payments:
        by_status[payment["status"].value] += 1

    recent = sorted(
        payments, key=lambda payment: payment["payment_date"], reverse=True
    )[:5]
    return DashboardSummary(
        total_payments=len(payments),
        total_value=round(total_value, 2),
        paid_value=round(paid_value, 2),
        recovered_value=round(recovered_value, 2),
        at_risk_value=round(failed_value, 2),
        recovery_rate=round(recovery_rate, 2),
        failed_or_pending_count=failed_count,
        recovered_count=recovered_count,
        by_status=dict(by_status),
        recent_payments=[PaymentResponse(**payment) for payment in recent],
    )


def _get_payment(payment_id: str) -> dict:
    try:
        return _payments[payment_id]
    except KeyError:
        raise HTTPException(status_code=404, detail="Payment not found")


def _recovery_probability(payment: dict) -> tuple[float, list[str]]:
    probability = 55.0
    factors: list[str] = []

    status = payment["status"]
    attempts = int(payment["recovery_attempts"])
    amount = float(payment["amount"])
    failure_reason = (payment.get("failure_reason") or "").lower()

    if status == PaymentStatus.recovered:
        probability = 100.0
        factors.append("Payment is already recovered")
    elif status == PaymentStatus.paid:
        probability = 100.0
        factors.append("Payment is already paid")
    else:
        if attempts == 0:
            probability += 15
            factors.append("No retry attempts have been made")
        elif attempts >= 4:
            probability -= 25
            factors.append("Multiple retry attempts reduce recovery likelihood")

        if "card" in failure_reason or "insufficient" in failure_reason:
            probability += 12
            factors.append("The failure reason is typically recoverable")
        if "fraud" in failure_reason or "closed" in failure_reason:
            probability -= 30
            factors.append("The failure reason is difficult to recover")

        if amount < 100:
            probability += 5
            factors.append("Low-value payment has lower collection friction")
        elif amount > 10000:
            probability -= 10
            factors.append("High-value payment may need manual outreach")

    return round(max(0.0, min(100.0, probability)), 2), factors


@app.get("/ai/recovery-prediction/{payment_id}", response_model=RecoveryPrediction)
def recovery_prediction(payment_id: str) -> RecoveryPrediction:
    payment = _get_payment(payment_id)
    probability, factors = _recovery_probability(payment)
    risk_level = (
        "low" if probability >= 70 else "medium" if probability >= 40 else "high"
    )
    return RecoveryPrediction(
        payment_id=payment_id,
        recovery_probability=probability,
        risk_level=risk_level,
        factors=factors,
    )


@app.get("/ai/retry-recommendation/{payment_id}", response_model=RetryRecommendation)
def retry_recommendation(payment_id: str) -> RetryRecommendation:
    payment = _get_payment(payment_id)
    probability, factors = _recovery_probability(payment)
    attempts = int(payment["recovery_attempts"])
    status = payment["status"]

    recommended = status not in {PaymentStatus.paid, PaymentStatus.recovered} and attempts < 5
    retry_score = probability if recommended else 0.0
    delay_hours = 4 if attempts == 0 else min(72, 12 * (attempts + 1))
    recommended_at = datetime.now(timezone.utc) + timedelta(hours=delay_hours)

    reason = (
        "Retry after the predicted recovery window; " + "; ".join(factors)
        if recommended
        else "Payment is settled or has reached the retry limit"
    )
    return RetryRecommendation(
        payment_id=payment_id,
        recommended=recommended,
        retry_score=round(retry_score, 2),
        recommended_at=recommended_at,
        channel="card_network" if attempts < 2 else "customer_outreach",
        reason=reason,
    )


@app.post("/ai/reminder", response_model=ReminderResponse)
def generate_reminder(request: ReminderRequest) -> ReminderResponse:
    _get_payment(request.payment_id)
    tone = request.tone.lower()
    channel = request.channel.lower()
    amount = f"{request.amount:,.2f} {request.currency}"

    if tone == "urgent":
        subject = "Action required: payment update"
        message = (
            f"Hi {request.customer}, a payment of {amount} requires immediate attention. "
            "Please update your payment details or contact support today."
        )
    else:
        subject = "Friendly reminder: payment update"
        message = (
            f"Hi {request.customer}, we noticed a payment of {amount} needs attention. "
            "Please update your payment method when convenient."
        )

    if channel == "sms":
        message = message[:160]
    return ReminderResponse(
        payment_id=request.payment_id,
        channel=channel,
        subject=subject,
        message=message,
    )


@app.get("/analytics/revenue", response_model=RevenueAnalytics)
def revenue_analytics() -> RevenueAnalytics:
    payments = list(_payments.values())
    gross = sum(float(payment["amount"]) for payment in payments)
    recovered = sum(float(payment["recovered_amount"]) for payment in payments)
    at_risk = sum(
        float(payment["amount"])
        for payment in payments
        if payment["status"] in {PaymentStatus.failed, PaymentStatus.pending}
    )
    paid = sum(
        float(payment["amount"])
        for payment in payments
        if payment["status"] == PaymentStatus.paid
    )

    status_breakdown: dict[str, float] = defaultdict(float)
    daily: dict[str, float] = defaultdict(float)
    for payment in payments:
        status = payment["status"].value
        amount = float(payment["amount"])
        status_breakdown[status] += amount
        payment_date = payment["payment_date"]
        daily[payment_date.date().isoformat()] += amount

    recovery_base = at_risk + recovered
    recovery_rate = recovered / recovery_base * 100 if recovery_base else 0.0
    daily_revenue = [
        {"date": date, "revenue": round(amount, 2)}
        for date, amount in sorted(daily.items())
    ]
    return RevenueAnalytics(
        gross_revenue=round(gross, 2),
        recovered_revenue=round(recovered, 2),
        at_risk_revenue=round(at_risk, 2),
        net_revenue=round(paid + recovered, 2),
        recovery_rate=round(recovery_rate, 2),
        status_breakdown={
            status: round(amount, 2) for status, amount in status_breakdown.items()
        },
        daily_revenue=daily_revenue,
    )
