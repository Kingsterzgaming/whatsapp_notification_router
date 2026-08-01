"""Constants module for the application."""

from enum import Enum


class DatasetFileName(str, Enum):
    """Dataset file names expected in the dataset directory."""

    MESSAGES = "messages.csv"
    SAMPLE_MESSAGES = "sample_messages.csv"
    USERS = "users.csv"
    GROUPS = "groups.csv"
    GROUP_MEMBERS = "group_members.csv"
    BUSINESS_ACCOUNTS = "business_accounts.csv"
    USER_BUSINESS_HISTORY = "user_business_history.csv"
    MESSAGE_HISTORY = "message_history.csv"
    MESSAGE_EVENTS = "message_events.csv"
    IMAGES = "images.csv"
    VOICE_NOTES = "voice_notes.csv"
    DAILY_NOTIFICATION_SUMMARY = "daily_notification_summary.csv"
    OUTPUT = "output.csv"


class AppConstant(str, Enum):
    """Application-wide constants."""

    APP_NAME = "WhatsApp Message Notification Router"
    DEFAULT_CONFIG_PATH = "configs/config.yaml"
    LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    DATE_FORMAT = "%Y-%m-%d %H:%M:%S"
