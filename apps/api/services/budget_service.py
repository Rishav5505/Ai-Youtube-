"""Budget tracking and enforcement service."""

from datetime import datetime, timedelta
from decimal import Decimal
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from apps.api.models import Episode, GenerationJob
from apps.api.config import get_settings


class BudgetService:
    """Track costs and enforce budget limits."""

    def __init__(self, db: Session):
        self.db = db
        self.settings = get_settings()

    def get_episode_cost(self, episode_id: str) -> float:
        """Get total cost for episode (all jobs)."""
        episode = self.db.scalar(
            select(Episode).filter_by(episode_id=episode_id)
        )
        if not episode:
            return 0.0

        total = self.db.scalar(
            select(func.sum(GenerationJob.actual_cost_usd)).filter_by(
                episode_id=episode.id
            )
        ) or 0.0

        return float(total)

    def get_daily_cost(self) -> float:
        """Get total cost for today."""
        today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
        today_end = today_start + timedelta(days=1)

        total = self.db.scalar(
            select(func.sum(GenerationJob.actual_cost_usd)).filter(
                GenerationJob.created_at >= today_start,
                GenerationJob.created_at < today_end,
            )
        ) or 0.0

        return float(total)

    def get_monthly_cost(self) -> float:
        """Get total cost for current month."""
        now = datetime.utcnow()
        month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

        # Calculate next month start
        if now.month == 12:
            month_end = now.replace(year=now.year + 1, month=1, day=1)
        else:
            month_end = now.replace(month=now.month + 1, day=1)

        total = self.db.scalar(
            select(func.sum(GenerationJob.actual_cost_usd)).filter(
                GenerationJob.created_at >= month_start,
                GenerationJob.created_at < month_end,
            )
        ) or 0.0

        return float(total)

    def check_budget_available(self, estimated_cost: float) -> dict:
        """Check if estimated cost can be charged against budget."""
        daily_cost = self.get_daily_cost()
        monthly_cost = self.get_monthly_cost()

        daily_limit = float(self.settings.max_daily_cost_usd)
        monthly_limit = float(self.settings.max_monthly_cost_usd)
        episode_limit = float(self.settings.max_episode_cost_usd)

        # If limits are 0 (disabled), reject any non-zero cost
        if daily_limit == 0 and estimated_cost > 0:
            return {
                "allowed": False,
                "reason": "Daily budget limit disabled (MAX_DAILY_COST_USD=0)",
                "current_daily": daily_cost,
                "daily_limit": daily_limit,
            }

        if monthly_limit == 0 and estimated_cost > 0:
            return {
                "allowed": False,
                "reason": "Monthly budget limit disabled (MAX_MONTHLY_COST_USD=0)",
                "current_monthly": monthly_cost,
                "monthly_limit": monthly_limit,
            }

        # Check daily limit
        if daily_limit > 0 and (daily_cost + estimated_cost) > daily_limit:
            return {
                "allowed": False,
                "reason": "Daily budget exceeded",
                "current_daily": daily_cost,
                "estimated": estimated_cost,
                "daily_limit": daily_limit,
            }

        # Check monthly limit
        if monthly_limit > 0 and (monthly_cost + estimated_cost) > monthly_limit:
            return {
                "allowed": False,
                "reason": "Monthly budget exceeded",
                "current_monthly": monthly_cost,
                "estimated": estimated_cost,
                "monthly_limit": monthly_limit,
            }

        # Check episode limit
        if episode_limit > 0 and estimated_cost > episode_limit:
            return {
                "allowed": False,
                "reason": "Episode cost exceeds limit",
                "estimated": estimated_cost,
                "episode_limit": episode_limit,
            }

        return {
            "allowed": True,
            "reason": "Budget available",
            "current_daily": daily_cost,
            "current_monthly": monthly_cost,
            "daily_limit": daily_limit,
            "monthly_limit": monthly_limit,
        }

    def record_cost(
        self,
        job_id: int,
        provider: str,
        cost: float,
    ) -> None:
        """Record actual cost for a generation job."""
        job = self.db.scalar(
            select(GenerationJob).filter_by(id=job_id)
        )
        if job:
            job.actual_cost_usd = cost
            job.provider = provider
            self.db.commit()

    def get_budget_status(self) -> dict:
        """Get current budget status."""
        daily_cost = self.get_daily_cost()
        monthly_cost = self.get_monthly_cost()

        daily_limit = float(self.settings.max_daily_cost_usd)
        monthly_limit = float(self.settings.max_monthly_cost_usd)

        return {
            "daily": {
                "spent": daily_cost,
                "limit": daily_limit,
                "remaining": max(0, daily_limit - daily_cost) if daily_limit > 0 else None,
                "enabled": daily_limit > 0,
            },
            "monthly": {
                "spent": monthly_cost,
                "limit": monthly_limit,
                "remaining": max(0, monthly_limit - monthly_cost) if monthly_limit > 0 else None,
                "enabled": monthly_limit > 0,
            },
            "episode_limit": float(self.settings.max_episode_cost_usd),
        }
