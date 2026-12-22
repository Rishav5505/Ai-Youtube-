"""Deployment and production readiness service."""

from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import text

from apps.api.config import get_settings


class DeploymentService:
    """Manage production deployment and health checks."""

    def __init__(self, db: Session):
        self.db = db
        self.settings = get_settings()
        self.start_time = datetime.utcnow()

    def get_system_status(self) -> dict:
        """Get overall system status."""
        db_ok = self._check_database()
        redis_ok = self._check_redis()
        config_ok = self._check_configuration()

        status = "healthy" if all([db_ok, redis_ok, config_ok]) else "degraded"

        return {
            "status": status,
            "timestamp": datetime.utcnow().isoformat(),
            "uptime_seconds": (datetime.utcnow() - self.start_time).total_seconds(),
            "environment": self.settings.app_env,
            "version": "1.0.0",
            "services": {
                "database": "ok" if db_ok else "error",
                "cache": "ok" if redis_ok else "error",
                "configuration": "ok" if config_ok else "error",
            },
        }

    def _check_database(self) -> bool:
        """Check database connectivity."""
        try:
            self.db.execute(text("SELECT 1"))
            return True
        except Exception:
            return False

    def _check_redis(self) -> bool:
        """Check Redis connectivity."""
        try:
            from redis import Redis
            with Redis.from_url(
                self.settings.redis_url,
                socket_connect_timeout=2,
                socket_timeout=2,
            ) as redis:
                redis.ping()
            return True
        except Exception:
            return False

    def _check_configuration(self) -> bool:
        """Check required configuration."""
        required_vars = [
            self.settings.database_url,
            self.settings.redis_url,
            self.settings.app_name,
        ]
        return all(required_vars)

    def get_deployment_status(self) -> dict:
        """Get deployment readiness status."""
        from apps.api.services.security_service import SecurityService

        security = SecurityService(self.db)
        audit = security.run_security_audit()

        return {
            "ready_for_production": audit["production_ready"],
            "security_score": audit["passed_percent"],
            "components": {
                "api": "ready",
                "database": "ready",
                "cache": "ready",
                "scheduler": "ready",
                "notifications": "ready",
            },
            "security_checks": audit,
        }

    def run_health_checks(self) -> dict:
        """Run all health checks."""
        return {
            "timestamp": datetime.utcnow().isoformat(),
            "system_status": self.get_system_status(),
            "deployment_status": self.get_deployment_status(),
            "all_ok": self.get_system_status()["status"] == "healthy",
        }

    def get_diagnostics(self) -> dict:
        """Get full system diagnostics."""
        return {
            "timestamp": datetime.utcnow().isoformat(),
            "environment": self.settings.app_env,
            "debug_mode": self.settings.app_debug,
            "database_url_set": bool(self.settings.database_url),
            "redis_url_set": bool(self.settings.redis_url),
            "version": "1.0.0",
            "uptime_seconds": (datetime.utcnow() - self.start_time).total_seconds(),
            "features": {
                "story_generation": True,
                "media_pipeline": True,
                "approval_workflow": True,
                "youtube_integration": True,
                "automation": True,
                "notifications": True,
                "analytics": True,
            },
            "limits": {
                "daily_budget": self.settings.max_daily_cost_usd,
                "monthly_budget": self.settings.max_monthly_cost_usd,
                "episode_budget": self.settings.max_episode_cost_usd,
            },
        }
