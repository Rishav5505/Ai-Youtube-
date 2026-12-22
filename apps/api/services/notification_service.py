"""Notification service for email and Telegram."""

from datetime import datetime
from sqlalchemy.orm import Session
import uuid


class NotificationService:
    """Send notifications via email and Telegram."""

    def __init__(self, db: Session):
        self.db = db

    def send_email(
        self,
        recipient: str,
        subject: str,
        body: str,
        episode_id: str | None = None,
    ) -> dict:
        """Send email notification."""
        # Mock implementation - in production would use SMTP
        return {
            "success": True,
            "notification_type": "email",
            "recipient": recipient,
            "subject": subject,
            "timestamp": datetime.utcnow().isoformat(),
            "mode": "mock",
        }

    def send_telegram_message(
        self,
        chat_id: str,
        message: str,
        episode_id: str | None = None,
    ) -> dict:
        """Send Telegram notification."""
        # Mock implementation - in production would use Telegram Bot API
        return {
            "success": True,
            "notification_type": "telegram",
            "chat_id": chat_id,
            "message": message,
            "timestamp": datetime.utcnow().isoformat(),
            "mode": "mock",
        }

    def notify_approval_pending(
        self,
        episode_id: str,
        episode_title: str,
        reviewer_emails: list[str],
    ) -> dict:
        """Notify that episode is pending approval."""
        subject = f"ToonNova: Episode Ready for Review - {episode_title}"
        body = f"""
Hello,

A new episode is ready for your review:

Title: {episode_title}
Episode ID: {episode_id}

Please log in to review the storyboard, script, and media before approving for publication.

Link: https://localhost:3000/episodes/{episode_id}

Best regards,
ToonNova AI Studio
        """

        results = []
        for email in reviewer_emails:
            result = self.send_email(email, subject, body, episode_id)
            results.append(result)

        return {
            "notification_type": "approval_pending",
            "episode_id": episode_id,
            "recipients": len(results),
            "results": results,
        }

    def notify_episode_published(
        self,
        episode_id: str,
        episode_title: str,
        youtube_url: str,
        reviewer_emails: list[str],
        telegram_chat_id: str | None = None,
    ) -> dict:
        """Notify that episode has been published."""
        email_subject = f"ToonNova: Episode Published! - {episode_title}"
        email_body = f"""
Hello,

Your episode has been published to YouTube!

Title: {episode_title}
YouTube: {youtube_url}
Episode ID: {episode_id}

Thank you for your review and approval!

Best regards,
ToonNova AI Studio
        """

        email_results = []
        for email in reviewer_emails:
            result = self.send_email(email, email_subject, email_body, episode_id)
            email_results.append(result)

        # Send Telegram notification if configured
        telegram_result = None
        if telegram_chat_id:
            message = f"🎬 Episode Published!\n\n{episode_title}\n\n🔗 {youtube_url}"
            telegram_result = self.send_telegram_message(telegram_chat_id, message, episode_id)

        return {
            "notification_type": "episode_published",
            "episode_id": episode_id,
            "youtube_url": youtube_url,
            "email_recipients": len(email_results),
            "telegram_sent": telegram_result is not None,
            "results": {
                "emails": email_results,
                "telegram": telegram_result,
            },
        }

    def notify_generation_error(
        self,
        episode_id: str,
        error_message: str,
        admin_emails: list[str],
    ) -> dict:
        """Notify of generation error."""
        subject = "ToonNova: Generation Error - Admin Attention Required"
        body = f"""
ALERT: Generation Error

Episode ID: {episode_id}
Error: {error_message}
Time: {datetime.utcnow().isoformat()}

Please investigate and take corrective action.

ToonNova System
        """

        results = []
        for email in admin_emails:
            result = self.send_email(email, subject, body, episode_id)
            results.append(result)

        return {
            "notification_type": "generation_error",
            "episode_id": episode_id,
            "admin_notified": len(results),
            "results": results,
        }

    def get_notification_preferences(self, user_id: int) -> dict:
        """Get user's notification preferences."""
        # Mock implementation
        return {
            "user_id": user_id,
            "email_enabled": True,
            "telegram_enabled": True,
            "email_digest": "daily",
            "notification_types": {
                "approval_pending": True,
                "episode_published": True,
                "generation_error": True,
                "daily_digest": True,
            },
        }

    def set_notification_preferences(
        self,
        user_id: int,
        preferences: dict,
    ) -> dict:
        """Update user's notification preferences."""
        return {
            "user_id": user_id,
            "preferences_updated": True,
            "preferences": preferences,
        }
