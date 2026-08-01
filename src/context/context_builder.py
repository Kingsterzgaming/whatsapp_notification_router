"""Context Builder constructing complete MessageContext objects from dataset cache."""

from pathlib import Path
from typing import Optional, List

from src.models.records import MessageRecord
from src.cache.dataset_cache import DatasetCache
from src.context.message_context import MessageContext
from src.utils.media_resolver import MediaResolver
from src.utils.logger import get_logger

logger = get_logger("ContextBuilder")


class ContextBuilder:
    """Builder service constructing unified MessageContext objects from pre-indexed DatasetCache."""

    def __init__(self, cache: DatasetCache, media_resolver: Optional[MediaResolver] = None):
        self.cache = cache
        if not self.cache._is_loaded:
            self.cache.load_all()

        self.media_resolver = media_resolver or MediaResolver(cache.dataset_dir)

    def build_context(self, message: MessageRecord) -> MessageContext:
        """Build full MessageContext for an incoming message."""
        # 1. Receiver profile
        receiver = self.cache.get_user(message.user_id)

        # 2. Sender profile (if present)
        sender = self.cache.get_user(message.sender_user_id) if message.sender_user_id else None

        # 3. Group details & members
        group = self.cache.get_group(message.group_id) if message.group_id else None
        receiver_gm = (
            self.cache.get_group_member(message.group_id, message.user_id)
            if message.group_id and message.user_id
            else None
        )
        sender_gm = (
            self.cache.get_group_member(message.group_id, message.sender_user_id)
            if message.group_id and message.sender_user_id
            else None
        )

        # 4. Business details & user interaction history
        business = self.cache.get_business(message.business_id) if message.business_id else None
        ubh = (
            self.cache.get_user_business_history(message.user_id, message.business_id)
            if message.business_id and message.user_id
            else None
        )

        # 5. Media attachment resolution
        media_info = None
        if message.media_id and message.media_type:
            if message.media_type == "image":
                img_record = self.cache.get_image(message.media_id)
                if img_record:
                    media_info = self.media_resolver.resolve_image(img_record)
            elif message.media_type in ("voice_note", "audio"):
                vn_record = self.cache.get_voice_note(message.media_id)
                if vn_record:
                    media_info = self.media_resolver.resolve_voice_note(vn_record)

        # 6. Relevant historical messages
        conv_history = []
        if message.group_id:
            conv_history = self.cache.get_group_history(message.group_id)
        elif message.business_id:
            conv_history = [
                m for m in self.cache.get_business_history(message.business_id) if m.user_id == message.user_id
            ]
        elif message.sender_user_id:
            conv_history = [
                m
                for m in self.cache.get_user_history(message.user_id)
                if m.sender_user_id == message.sender_user_id
            ]

        # 7. Historical events & daily summaries
        user_events = self.cache.get_message_events(message.message_id) or self.cache.get_message_events(
            message.user_id
        )
        daily_summaries = self.cache.get_user_daily_summary(message.user_id)

        ctx = MessageContext(
            message=message,
            receiver=receiver,
            sender=sender,
            group=group,
            receiver_group_member=receiver_gm,
            sender_group_member=sender_gm,
            business=business,
            user_business_history=ubh,
            media_info=media_info,
            conversation_history=conv_history,
            user_events_history=user_events,
            receiver_daily_summaries=daily_summaries,
        )

        logger.debug(f"Successfully constructed MessageContext for message_id '{message.message_id}'")
        return ctx

    def build_all_contexts(self, messages: Optional[List[MessageRecord]] = None) -> List[MessageContext]:
        """Build MessageContext objects for all loaded or supplied messages."""
        target_messages = messages if messages is not None else self.cache.messages
        contexts = [self.build_context(msg) for msg in target_messages]
        logger.info(f"Built {len(contexts)} MessageContext objects.")
        return contexts
