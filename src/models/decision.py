"""Data models for Step 4 Decision Engine & Notification Router."""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class DecisionTrace:
    """Internal explainable trace capturing intermediate metrics and strategy evaluations."""

    semantic_urgency: float = 0.0
    personal_importance: float = 0.0
    group_importance: float = 0.0
    business_trust: float = 0.0
    spam_risk: float = 0.0
    scam_risk: float = 0.0
    overall_risk: float = 0.0
    notification_fatigue: float = 0.0
    in_dnd_window: bool = False
    evidence_score: float = 0.0
    strategy_decisions: Dict[str, str] = field(default_factory=dict)
    strategy_scores: Dict[str, float] = field(default_factory=dict)
    reasoning_steps: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        """Serialize DecisionTrace to dictionary for internal inspection/debugging."""
        return {
            "semantic_urgency": round(self.semantic_urgency, 4),
            "personal_importance": round(self.personal_importance, 4),
            "group_importance": round(self.group_importance, 4),
            "business_trust": round(self.business_trust, 4),
            "spam_risk": round(self.spam_risk, 4),
            "scam_risk": round(self.scam_risk, 4),
            "overall_risk": round(self.overall_risk, 4),
            "notification_fatigue": round(self.notification_fatigue, 4),
            "in_dnd_window": self.in_dnd_window,
            "evidence_score": round(self.evidence_score, 4),
            "strategy_decisions": self.strategy_decisions,
            "strategy_scores": {k: round(v, 4) for k, v in self.strategy_scores.items()},
            "reasoning_steps": self.reasoning_steps,
        }


@dataclass
class DecisionObject:
    """Unified output object representing the final routing decision for a message."""

    message_id: str
    action: str  # "notify" | "digest" | "mute"
    message_type: str  # "personal" | "urgent" | "event" | "payment" | "business_update" | "promotion" | "greeting" | "forward" | "spam" | "scam" | "unknown"
    reason: str
    confidence: float
    evidence_message_ids: str  # Semicolon-separated IDs e.g. "msg_001;msg_002" or "none"
    priority_score: float
    risk_score: float
    importance_score: float
    decision_trace: DecisionTrace = field(default_factory=DecisionTrace)
    execution_time_ms: float = 0.0
    warnings: List[str] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        """Serialize DecisionObject to dictionary format ready for downstream consumption."""
        return {
            "message_id": self.message_id,
            "action": self.action,
            "message_type": self.message_type,
            "reason": self.reason,
            "confidence": round(self.confidence, 4),
            "evidence_message_ids": self.evidence_message_ids,
            "priority_score": round(self.priority_score, 4),
            "risk_score": round(self.risk_score, 4),
            "importance_score": round(self.importance_score, 4),
            "decision_trace": self.decision_trace.to_dict(),
            "execution_time_ms": round(self.execution_time_ms, 2),
            "warnings": self.warnings,
            "errors": self.errors,
        }
