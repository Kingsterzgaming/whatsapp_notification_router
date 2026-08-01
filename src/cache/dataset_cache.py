"""In-memory indexed dataset cache for high-performance relationship lookups."""

from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any

from src.models.records import (
    UserRecord,
    GroupRecord,
    GroupMemberRecord,
    BusinessAccountRecord,
    UserBusinessHistoryRecord,
    MessageHistoryRecord,
    MessageEventRecord,
    ImageRecord,
    VoiceNoteRecord,
    DailyNotificationSummaryRecord,
    MessageRecord,
)
from src.loaders.users_loader import UsersLoader
from src.loaders.groups_loader import GroupsLoader
from src.loaders.business_loader import BusinessLoader
from src.loaders.history_loader import HistoryLoader
from src.loaders.media_loader import MediaLoader
from src.loaders.messages_loader import MessagesLoader
from src.utils.logger import get_logger

logger = get_logger("DatasetCache")


class DatasetCache:
    """Indexed dataset cache storing pre-indexed records for O(1) relationship lookup."""

    def __init__(self, dataset_dir: Path):
        self.dataset_dir = Path(dataset_dir)

        # Primary entities
        self.users: Dict[str, UserRecord] = {}
        self.groups: Dict[str, GroupRecord] = {}
        self.businesses: Dict[str, BusinessAccountRecord] = {}
        self.images: Dict[str, ImageRecord] = {}
        self.voice_notes: Dict[str, VoiceNoteRecord] = {}

        # Relationships
        self.group_members: Dict[Tuple[str, str], GroupMemberRecord] = {}
        self.group_members_by_group: Dict[str, List[GroupMemberRecord]] = {}
        self.group_members_by_user: Dict[str, List[GroupMemberRecord]] = {}

        self.user_business_history: Dict[Tuple[str, str], UserBusinessHistoryRecord] = {}

        # History & Events
        self.message_history: List[MessageHistoryRecord] = []
        self.history_by_user: Dict[str, List[MessageHistoryRecord]] = {}
        self.history_by_group: Dict[str, List[MessageHistoryRecord]] = {}
        self.history_by_business: Dict[str, List[MessageHistoryRecord]] = {}
        self.history_by_sender: Dict[str, List[MessageHistoryRecord]] = {}

        self.events_by_message: Dict[str, List[MessageEventRecord]] = {}
        self.events_by_user: Dict[str, List[MessageEventRecord]] = {}

        self.daily_summary_by_user: Dict[str, List[DailyNotificationSummaryRecord]] = {}

        # Target messages
        self.messages: List[MessageRecord] = []
        self.sample_messages: List[MessageRecord] = []

        self._is_loaded: bool = False

    def load_all(self) -> None:
        """Load all competition dataset files and build in-memory indexes."""
        if self._is_loaded:
            logger.info("Dataset cache is already populated.")
            return

        logger.info(f"Initializing dataset cache indexing from {self.dataset_dir}")

        # Load users
        users_list = UsersLoader(self.dataset_dir).load_users()
        self.users = {u.user_id: u for u in users_list if u.user_id}

        # Load groups and members
        groups_loader = GroupsLoader(self.dataset_dir)
        groups_list = groups_loader.load_groups()
        self.groups = {g.group_id: g for g in groups_list if g.group_id}

        gm_list = groups_loader.load_group_members()
        for gm in gm_list:
            if gm.group_id and gm.user_id:
                self.group_members[(gm.group_id, gm.user_id)] = gm
                self.group_members_by_group.setdefault(gm.group_id, []).append(gm)
                self.group_members_by_user.setdefault(gm.user_id, []).append(gm)

        # Load business accounts and user history
        biz_loader = BusinessLoader(self.dataset_dir)
        biz_list = biz_loader.load_business_accounts()
        self.businesses = {b.business_id: b for b in biz_list if b.business_id}

        ubh_list = biz_loader.load_user_business_history()
        for ubh in ubh_list:
            if ubh.user_id and ubh.business_id:
                self.user_business_history[(ubh.user_id, ubh.business_id)] = ubh

        # Load media metadata
        media_loader = MediaLoader(self.dataset_dir)
        img_list = media_loader.load_images()
        self.images = {img.image_id: img for img in img_list if img.image_id}

        vn_list = media_loader.load_voice_notes()
        self.voice_notes = {vn.voice_note_id: vn for vn in vn_list if vn.voice_note_id}

        # Load history, events, summaries
        hist_loader = HistoryLoader(self.dataset_dir)
        self.message_history = hist_loader.load_message_history()
        for mh in self.message_history:
            if mh.user_id:
                self.history_by_user.setdefault(mh.user_id, []).append(mh)
            if mh.group_id:
                self.history_by_group.setdefault(mh.group_id, []).append(mh)
            if mh.business_id:
                self.history_by_business.setdefault(mh.business_id, []).append(mh)
            if mh.sender_user_id:
                self.history_by_sender.setdefault(mh.sender_user_id, []).append(mh)

        events_list = hist_loader.load_message_events()
        for ev in events_list:
            if ev.message_id:
                self.events_by_message.setdefault(ev.message_id, []).append(ev)
            if ev.user_id:
                self.events_by_user.setdefault(ev.user_id, []).append(ev)

        dns_list = hist_loader.load_daily_notification_summary()
        for dns in dns_list:
            if dns.user_id:
                self.daily_summary_by_user.setdefault(dns.user_id, []).append(dns)

        # Load incoming messages & sample messages
        msg_loader = MessagesLoader(self.dataset_dir)
        self.messages = msg_loader.load_messages()
        try:
            self.sample_messages = msg_loader.load_sample_messages()
        except Exception as e:
            logger.warning(f"Could not load sample_messages.csv: {str(e)}")

        self._is_loaded = True
        logger.info(
            f"DatasetCache loaded successfully. "
            f"Users: {len(self.users)}, Groups: {len(self.groups)}, Businesses: {len(self.businesses)}, "
            f"History: {len(self.message_history)}, Messages: {len(self.messages)}"
        )

    def get_user(self, user_id: str) -> Optional[UserRecord]:
        return self.users.get(user_id)

    def get_group(self, group_id: str) -> Optional[GroupRecord]:
        return self.groups.get(group_id)

    def get_group_member(self, group_id: str, user_id: str) -> Optional[GroupMemberRecord]:
        return self.group_members.get((group_id, user_id))

    def get_business(self, business_id: str) -> Optional[BusinessAccountRecord]:
        return self.businesses.get(business_id)

    def get_user_business_history(self, user_id: str, business_id: str) -> Optional[UserBusinessHistoryRecord]:
        return self.user_business_history.get((user_id, business_id))

    def get_image(self, image_id: str) -> Optional[ImageRecord]:
        return self.images.get(image_id)

    def get_voice_note(self, voice_note_id: str) -> Optional[VoiceNoteRecord]:
        return self.voice_notes.get(voice_note_id)

    def get_user_history(self, user_id: str) -> List[MessageHistoryRecord]:
        return self.history_by_user.get(user_id, [])

    def get_group_history(self, group_id: str) -> List[MessageHistoryRecord]:
        return self.history_by_group.get(group_id, [])

    def get_business_history(self, business_id: str) -> List[MessageHistoryRecord]:
        return self.history_by_business.get(business_id, [])

    def get_message_events(self, message_id: str) -> List[MessageEventRecord]:
        return self.events_by_message.get(message_id, [])

    def get_user_daily_summary(self, user_id: str) -> List[DailyNotificationSummaryRecord]:
        return self.daily_summary_by_user.get(user_id, [])
