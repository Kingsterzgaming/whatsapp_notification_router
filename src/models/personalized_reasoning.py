"""Data models for Step 3 User Personalization & Historical Reasoning."""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class UserProfileResult:
    """Structured user profile metrics and behavioral statistics."""

    user_id: str
    messages_opened_30d: int = 0
    messages_replied_30d: int = 0
    notifications_dismissed_30d: int = 0
    messages_reported_30d: int = 0
    open_rate: float = 0.0
    reply_rate: float = 0.0
    dismissal_rate: float = 0.0
    report_rate: float = 0.0
    engagement_score: float = 0.0
    do_not_disturb_window: Optional[str] = None
    in_dnd_window: bool = False
    active_hours: List[int] = field(default_factory=list)
    quiet_hours: List[int] = field(default_factory=list)
    notification_fatigue_index: float = 0.0
    preferred_conversations: List[str] = field(default_factory=list)
    ignored_conversations: List[str] = field(default_factory=list)
    business_interaction_summary: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Serialize UserProfileResult to clean dictionary."""
        return {
            "user_id": self.user_id,
            "messages_opened_30d": self.messages_opened_30d,
            "messages_replied_30d": self.messages_replied_30d,
            "notifications_dismissed_30d": self.notifications_dismissed_30d,
            "messages_reported_30d": self.messages_reported_30d,
            "open_rate": round(self.open_rate, 4),
            "reply_rate": round(self.reply_rate, 4),
            "dismissal_rate": round(self.dismissal_rate, 4),
            "report_rate": round(self.report_rate, 4),
            "engagement_score": round(self.engagement_score, 4),
            "do_not_disturb_window": self.do_not_disturb_window,
            "in_dnd_window": self.in_dnd_window,
            "active_hours": self.active_hours,
            "quiet_hours": self.quiet_hours,
            "notification_fatigue_index": round(self.notification_fatigue_index, 4),
            "preferred_conversations": self.preferred_conversations,
            "ignored_conversations": self.ignored_conversations,
            "business_interaction_summary": self.business_interaction_summary,
        }


@dataclass
class GroupAnalysisResult:
    """Structured group importance analysis result."""

    group_id: str
    group_name: str
    group_type: Optional[str] = None
    member_count: int = 0
    admin_count: int = 0
    user_role: str = "member"
    is_admin: bool = False
    group_muted_by_user: bool = False
    read_frequency: float = 0.0
    reply_frequency: float = 0.0
    dismiss_frequency: float = 0.0
    has_user_mention: bool = False
    has_pinned_message: bool = False
    recent_activity_level: float = 0.0
    group_importance_score: float = 0.0

    def to_dict(self) -> Dict[str, Any]:
        """Serialize GroupAnalysisResult to clean dictionary."""
        return {
            "group_id": self.group_id,
            "group_name": self.group_name,
            "group_type": self.group_type,
            "member_count": self.member_count,
            "admin_count": self.admin_count,
            "user_role": self.user_role,
            "is_admin": self.is_admin,
            "group_muted_by_user": self.group_muted_by_user,
            "read_frequency": round(self.read_frequency, 4),
            "reply_frequency": round(self.reply_frequency, 4),
            "dismiss_frequency": round(self.dismiss_frequency, 4),
            "has_user_mention": self.has_user_mention,
            "has_pinned_message": self.has_pinned_message,
            "recent_activity_level": round(self.recent_activity_level, 4),
            "group_importance_score": round(self.group_importance_score, 4),
        }


@dataclass
class BusinessAnalysisResult:
    """Structured business account trust and relationship analysis result."""

    business_id: str
    display_name: str
    brand_name: Optional[str] = None
    category: Optional[str] = None
    verified: bool = False
    official_domain: Optional[str] = None
    domain_used_by_sender: Optional[str] = None
    domain_match: bool = False
    account_age_days: int = 0
    user_reports_30d: int = 0
    why_user_knows_account: Optional[str] = None
    allows_promotions: bool = True
    promotions_opted_out_at: Optional[str] = None
    trust_score: float = 0.0
    relationship_strength: float = 0.0
    interaction_probability: float = 0.0
    business_importance_score: float = 0.0

    def to_dict(self) -> Dict[str, Any]:
        """Serialize BusinessAnalysisResult to clean dictionary."""
        return {
            "business_id": self.business_id,
            "display_name": self.display_name,
            "brand_name": self.brand_name,
            "category": self.category,
            "verified": self.verified,
            "official_domain": self.official_domain,
            "domain_used_by_sender": self.domain_used_by_sender,
            "domain_match": self.domain_match,
            "account_age_days": self.account_age_days,
            "user_reports_30d": self.user_reports_30d,
            "why_user_knows_account": self.why_user_knows_account,
            "allows_promotions": self.allows_promotions,
            "promotions_opted_out_at": self.promotions_opted_out_at,
            "trust_score": round(self.trust_score, 4),
            "relationship_strength": round(self.relationship_strength, 4),
            "interaction_probability": round(self.interaction_probability, 4),
            "business_importance_score": round(self.business_importance_score, 4),
        }


@dataclass
class EvidenceResult:
    """Evidence selection result identifying top historical message matches."""

    evidence_message_ids: List[str] = field(default_factory=list)
    evidence_score: float = 0.0
    evidence_explanation: str = "No supporting evidence found in message history."
    supporting_messages: List[Dict[str, Any]] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        """Serialize EvidenceResult to clean dictionary."""
        return {
            "evidence_message_ids": self.evidence_message_ids,
            "evidence_score": round(self.evidence_score, 4),
            "evidence_explanation": self.evidence_explanation,
            "supporting_messages": self.supporting_messages,
        }


@dataclass
class PersonalizedReasoningScores:
    """Multidimensional personalized relevance and importance scores."""

    user_importance_score: float = 0.0
    business_importance_score: float = 0.0
    group_importance_score: float = 0.0
    personal_relevance_score: float = 0.0
    urgency_adjustment: float = 0.0
    historical_relevance: float = 0.0
    notification_fatigue: float = 0.0
    repetition_score: float = 0.0
    expected_engagement: float = 0.0
    overall_personalized_importance: float = 0.0

    def to_dict(self) -> Dict[str, Any]:
        """Serialize PersonalizedReasoningScores to clean dictionary."""
        return {
            "user_importance_score": round(self.user_importance_score, 4),
            "business_importance_score": round(self.business_importance_score, 4),
            "group_importance_score": round(self.group_importance_score, 4),
            "personal_relevance_score": round(self.personal_relevance_score, 4),
            "urgency_adjustment": round(self.urgency_adjustment, 4),
            "historical_relevance": round(self.historical_relevance, 4),
            "notification_fatigue": round(self.notification_fatigue, 4),
            "repetition_score": round(self.repetition_score, 4),
            "expected_engagement": round(self.expected_engagement, 4),
            "overall_personalized_importance": round(self.overall_personalized_importance, 4),
        }


@dataclass
class PersonalizedReasoningObject:
    """Unified container encapsulating all Step 3 personalization and reasoning outputs."""

    message_id: str
    user_id: str
    user_profile: UserProfileResult
    group_analysis: Optional[GroupAnalysisResult] = None
    business_analysis: Optional[BusinessAnalysisResult] = None
    evidence: EvidenceResult = field(default_factory=EvidenceResult)
    scores: PersonalizedReasoningScores = field(default_factory=PersonalizedReasoningScores)
    strategy_scores: Dict[str, float] = field(default_factory=dict)
    reasoning_explanations: List[str] = field(default_factory=list)
    execution_time_ms: float = 0.0
    warnings: List[str] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        """Serialize PersonalizedReasoningObject to comprehensive dictionary for Decision Engine consumption."""
        return {
            "message_id": self.message_id,
            "user_id": self.user_id,
            "user_profile": self.user_profile.to_dict(),
            "group_analysis": self.group_analysis.to_dict() if self.group_analysis else None,
            "business_analysis": self.business_analysis.to_dict() if self.business_analysis else None,
            "evidence": self.evidence.to_dict(),
            "scores": self.scores.to_dict(),
            "strategy_scores": {k: round(v, 4) for k, v in self.strategy_scores.items()},
            "reasoning_explanations": self.reasoning_explanations,
            "execution_time_ms": round(self.execution_time_ms, 2),
            "warnings": self.warnings,
            "errors": self.errors,
        }
