export interface MessageDecision {
  message_id: string;
  action: "notify" | "digest" | "mute" | string;
  message_type: string;
  reason: string;
  confidence: string;
  evidence_message_ids: string;
}

export interface MessageItem {
  message_id: string;
  sender_id: string;
  sender_name: string;
  recipient_id: string;
  recipient_name: string;
  recipient_type: string;
  timestamp: string;
  content: string;
  media_type: string;
  attachment_id: string;
  forward_count: string | number;
  is_group: boolean;
  is_business: boolean;
  decision?: MessageDecision;
}

export interface TraceData {
  message_id: string;
  screen_1_message_input: {
    message_id: string;
    sender_id: string;
    sender_name: string;
    recipient_id: string;
    recipient_name: string;
    timestamp: string;
    content: string;
    media_type: string;
    attachment_id: string;
    forward_count: number;
    is_group: boolean;
    is_business: boolean;
  };
  screen_2_context_building: {
    user_profile_loaded: boolean;
    business_loaded: boolean;
    group_loaded: boolean;
    history_records_found: number;
    notification_summary_loaded: boolean;
    status: string;
  };
  screen_3_multimodal_analysis: {
    media_type: string;
    analyzers_used: string[];
    ocr_text: string | null;
    transcription: string | null;
    extracted_entities: string[];
    urgency_detected: boolean;
    spam_risk_detected: boolean;
    suggested_message_type: string;
  };
  screen_4_personalization: {
    sender_relationship: string;
    is_favorite: boolean;
    business_trust_score: string;
    dnd_active: boolean;
    notification_fatigue_index: number;
    engagement_prediction: number;
  };
  screen_5_historical_retrieval: {
    searched_records_count: number;
    matched_evidence_ids: string[];
    evidence_details: Array<{
      message_id: string;
      content: string;
      timestamp: string;
    }>;
  };
  screen_6_decision_engine: {
    priority_score: number;
    risk_score: number;
    importance_score: number;
    confidence: number;
    final_action: string;
    action_color: string;
  };
  screen_7_final_result: {
    message_id: string;
    action: string;
    message_type: string;
    reason: string;
    confidence: string;
    evidence_message_ids: string;
  };
}

export interface SystemStats {
  status: string;
  total_processed: number;
  action_breakdown: Record<string, number>;
  type_breakdown: Record<string, number>;
  execution_report: {
    run_id: string;
    start_time: string;
    end_time: string;
    duration_seconds: number;
    total_messages_processed: number;
    validation_passed: boolean;
    written_files: string[];
    warnings: string[];
    errors: string[];
  } | null;
  dataset_status: Record<string, boolean>;
}
