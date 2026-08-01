import React, { useState, useEffect } from "react";
import { TraceData } from "../types";
import { motion, AnimatePresence } from "motion/react";
import {
  MessageSquare,
  Database,
  BrainCircuit,
  UserCheck,
  Search,
  Cpu,
  CheckCircle2,
  Sparkles,
  ArrowRight,
  Play,
  RotateCcw,
  ShieldCheck,
  AlertOctagon,
  Clock,
  Layers,
  ChevronRight,
} from "lucide-react";

interface TraceViewerProps {
  trace: TraceData | null;
  isLoading: boolean;
  onOpenExplainability: () => void;
}

const STAGES = [
  { id: 1, title: "Message Input", icon: MessageSquare, description: "Raw payload ingestion & media parsing" },
  { id: 2, title: "Context Building", icon: Database, description: "Multi-source metadata cache assembly" },
  { id: 3, title: "Multimodal Analysis", icon: BrainCircuit, description: "OCR, STT & semantic entity extraction" },
  { id: 4, title: "Personalization", icon: UserCheck, description: "User DND, relationships & trust ratings" },
  { id: 5, title: "Historical Retrieval", icon: Search, description: "Interaction similarity & evidence lookup" },
  { id: 6, title: "Decision Engine", icon: Cpu, description: "Ensemble risk scoring & priority router" },
  { id: 7, title: "Final Result", icon: CheckCircle2, description: "Explainable decision & evidence mapping" },
];

export const TraceViewer: React.FC<TraceViewerProps> = ({
  trace,
  isLoading,
  onOpenExplainability,
}) => {
  const [activeStage, setActiveStage] = useState<number>(1);
  const [isAnimating, setIsAnimating] = useState<boolean>(false);

  // Trigger animation sequence when trace changes or user restarts
  const handleStartAnimation = () => {
    setActiveStage(1);
    setIsAnimating(true);
  };

  useEffect(() => {
    if (trace) {
      handleStartAnimation();
    }
  }, [trace?.message_id]);

  useEffect(() => {
    if (!isAnimating) return;

    if (activeStage < 7) {
      const timer = setTimeout(() => {
        setActiveStage((prev) => prev + 1);
      }, 700); // 700ms step interval for realistic visual progression
      return () => clearTimeout(timer);
    } else {
      setIsAnimating(false);
    }
  }, [activeStage, isAnimating]);

  if (isLoading || !trace) {
    return (
      <div className="bg-slate-900 border border-slate-800 rounded-2xl p-12 text-center text-slate-400 space-y-3">
        <div className="w-10 h-10 border-4 border-emerald-500 border-t-transparent rounded-full animate-spin mx-auto" />
        <p className="text-sm font-medium">Assembling pipeline execution trace...</p>
      </div>
    );
  }

  const {
    screen_1_message_input,
    screen_2_context_building,
    screen_3_multimodal_analysis,
    screen_4_personalization,
    screen_5_historical_retrieval,
    screen_6_decision_engine,
    screen_7_final_result,
  } = trace;

  const action = screen_7_final_result.action.toLowerCase();

  return (
    <div className="bg-slate-900 border border-slate-800 rounded-2xl p-6 shadow-2xl space-y-6 text-slate-100">
      {/* Visual Pipeline Stage Header */}
      <div className="flex flex-col lg:flex-row items-start lg:items-center justify-between gap-4 border-b border-slate-800 pb-5">
        <div>
          <div className="flex items-center space-x-2">
            <span className="px-2.5 py-0.5 rounded bg-emerald-500/10 text-emerald-400 border border-emerald-500/30 text-xs font-mono font-bold">
              ID: {trace.message_id}
            </span>
            <h2 className="text-lg font-bold text-slate-100">Interactive Pipeline Step Visualizer</h2>
          </div>
          <p className="text-xs text-slate-400 mt-0.5">
            Watch message transformation through all 7 pipeline intelligence stages
          </p>
        </div>

        <div className="flex items-center space-x-3">
          <button
            onClick={handleStartAnimation}
            disabled={isAnimating}
            className="px-3.5 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-xs font-bold text-slate-200 border border-slate-700 flex items-center space-x-2 transition-all active:scale-95 disabled:opacity-50"
          >
            {isAnimating ? (
              <>
                <Clock className="w-4 h-4 animate-spin text-emerald-400" />
                <span>Animating Stage {activeStage}/7</span>
              </>
            ) : (
              <>
                <RotateCcw className="w-4 h-4 text-emerald-400" />
                <span>Replay Animation</span>
              </>
            )}
          </button>

          <button
            onClick={onOpenExplainability}
            className="px-4 py-2 rounded-xl bg-emerald-500/10 hover:bg-emerald-500/20 text-emerald-400 border border-emerald-500/30 text-xs font-bold flex items-center space-x-2 transition-all shadow-sm"
          >
            <Sparkles className="w-4 h-4" />
            <span>Explain Decision</span>
          </button>
        </div>
      </div>

      {/* Stepper Timeline Bar */}
      <div className="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-7 gap-2">
        {STAGES.map((s) => {
          const Icon = s.icon;
          const isActive = activeStage === s.id;
          const isCompleted = activeStage > s.id;

          return (
            <button
              key={s.id}
              onClick={() => {
                setIsAnimating(false);
                setActiveStage(s.id);
              }}
              className={`p-2.5 rounded-xl border text-left transition-all ${
                isActive
                  ? "bg-emerald-500/10 border-emerald-500 shadow-md shadow-emerald-500/20"
                  : isCompleted
                  ? "bg-slate-950 border-emerald-500/40 text-slate-300"
                  : "bg-slate-950/40 border-slate-800/80 text-slate-500"
              }`}
            >
              <div className="flex items-center justify-between mb-1">
                <span className={`text-[10px] font-mono font-bold ${isActive ? "text-emerald-400" : "text-slate-400"}`}>
                  0{s.id}
                </span>
                <Icon
                  className={`w-4 h-4 ${
                    isActive ? "text-emerald-400" : isCompleted ? "text-emerald-500/80" : "text-slate-600"
                  }`}
                />
              </div>
              <p
                className={`text-xs font-bold truncate ${
                  isActive ? "text-emerald-300" : isCompleted ? "text-slate-200" : "text-slate-500"
                }`}
              >
                {s.title}
              </p>
            </button>
          );
        })}
      </div>

      {/* Animated Stage Content Display */}
      <AnimatePresence mode="wait">
        <motion.div
          key={activeStage}
          initial={{ opacity: 0, y: 8 }}
          animate={{ opacity: 1, y: 0 }}
          exit={{ opacity: 0, y: -8 }}
          transition={{ duration: 0.2 }}
          className="bg-slate-950 rounded-2xl border border-slate-800 p-6 space-y-6"
        >
          {/* SCREEN 1: MESSAGE INPUT */}
          {activeStage === 1 && (
            <div className="space-y-4">
              <div className="flex items-center space-x-2 text-emerald-400 font-bold text-xs uppercase tracking-wider">
                <MessageSquare className="w-4 h-4" />
                <span>Screen 1: Message Ingestion & Payload Details</span>
              </div>

              <div className="bg-slate-900 p-4 rounded-xl border border-slate-800 space-y-3">
                <div className="flex items-center justify-between text-xs text-slate-400 font-mono">
                  <span>Sender: <strong className="text-slate-200">{screen_1_message_input.sender_name}</strong> ({screen_1_message_input.sender_id})</span>
                  <span>Timestamp: {screen_1_message_input.timestamp}</span>
                </div>

                <div className="bg-slate-950 p-3.5 rounded-lg border border-slate-800 font-sans text-sm text-slate-100">
                  {screen_1_message_input.content || "(No plain text payload)"}
                </div>

                <div className="flex flex-wrap gap-2 text-xs">
                  <span className="px-2.5 py-1 rounded bg-slate-800 border border-slate-700 text-slate-300">
                    Media Type: <strong className="text-emerald-400">{screen_1_message_input.media_type}</strong>
                  </span>
                  <span className="px-2.5 py-1 rounded bg-slate-800 border border-slate-700 text-slate-300">
                    Forwards: <strong className="text-slate-200">{screen_1_message_input.forward_count}</strong>
                  </span>
                  <span className="px-2.5 py-1 rounded bg-slate-800 border border-slate-700 text-slate-300">
                    Recipient: <strong className="text-slate-200">{screen_1_message_input.recipient_name}</strong>
                  </span>
                </div>
              </div>
            </div>
          )}

          {/* SCREEN 2: CONTEXT BUILDING */}
          {activeStage === 2 && (
            <div className="space-y-4">
              <div className="flex items-center space-x-2 text-emerald-400 font-bold text-xs uppercase tracking-wider">
                <Database className="w-4 h-4" />
                <span>Screen 2: Multi-Source Context Building</span>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
                <div className="bg-slate-900 p-3.5 rounded-xl border border-slate-800 flex items-center justify-between">
                  <span className="text-xs text-slate-300 font-medium">User Profile Data</span>
                  <CheckCircle2 className="w-4 h-4 text-emerald-400" />
                </div>
                <div className="bg-slate-900 p-3.5 rounded-xl border border-slate-800 flex items-center justify-between">
                  <span className="text-xs text-slate-300 font-medium">Business Account Metadata</span>
                  <CheckCircle2 className="w-4 h-4 text-emerald-400" />
                </div>
                <div className="bg-slate-900 p-3.5 rounded-xl border border-slate-800 flex items-center justify-between">
                  <span className="text-xs text-slate-300 font-medium">Group Dynamics & Role</span>
                  <CheckCircle2 className="w-4 h-4 text-emerald-400" />
                </div>
                <div className="bg-slate-900 p-3.5 rounded-xl border border-slate-800 flex items-center justify-between">
                  <span className="text-xs text-slate-300 font-medium">Message History Cache</span>
                  <span className="text-xs font-mono font-bold text-emerald-400">
                    {screen_2_context_building.history_records_found} Records
                  </span>
                </div>
                <div className="bg-slate-900 p-3.5 rounded-xl border border-slate-800 flex items-center justify-between">
                  <span className="text-xs text-slate-300 font-medium">Notification Summary Index</span>
                  <CheckCircle2 className="w-4 h-4 text-emerald-400" />
                </div>
                <div className="bg-slate-900 p-3.5 rounded-xl border border-slate-800 flex items-center justify-between">
                  <span className="text-xs text-slate-300 font-medium">Context Builder Status</span>
                  <span className="text-xs font-mono font-bold text-emerald-400 uppercase">Ready</span>
                </div>
              </div>
            </div>
          )}

          {/* SCREEN 3: MULTIMODAL ANALYSIS */}
          {activeStage === 3 && (
            <div className="space-y-4">
              <div className="flex items-center space-x-2 text-emerald-400 font-bold text-xs uppercase tracking-wider">
                <BrainCircuit className="w-4 h-4" />
                <span>Screen 3: Multimodal Analysis & Entity Extraction</span>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div className="bg-slate-900 p-4 rounded-xl border border-slate-800 space-y-2">
                  <span className="text-xs text-slate-400 font-semibold block">Analyzers Executed</span>
                  <div className="flex flex-wrap gap-1.5">
                    {screen_3_multimodal_analysis.analyzers_used.map((a, idx) => (
                      <span key={idx} className="px-2.5 py-1 bg-slate-950 border border-slate-800 rounded text-xs text-emerald-400 font-mono">
                        {a}
                      </span>
                    ))}
                  </div>
                </div>

                <div className="bg-slate-900 p-4 rounded-xl border border-slate-800 space-y-2">
                  <span className="text-xs text-slate-400 font-semibold block">Extracted Semantic Features</span>
                  <div className="flex flex-wrap gap-1.5">
                    {screen_3_multimodal_analysis.extracted_entities.map((e, idx) => (
                      <span key={idx} className="px-2 py-0.5 bg-slate-950 border border-slate-800 rounded text-[11px] text-cyan-300 font-mono">
                        {e}
                      </span>
                    ))}
                  </div>
                </div>
              </div>

              {(screen_3_multimodal_analysis.ocr_text || screen_3_multimodal_analysis.transcription) && (
                <div className="bg-slate-900 p-3.5 rounded-xl border border-slate-800 text-xs text-slate-300 space-y-1">
                  <span className="font-bold text-amber-400 block uppercase">Media Extraction Output:</span>
                  <p>{screen_3_multimodal_analysis.ocr_text || screen_3_multimodal_analysis.transcription}</p>
                </div>
              )}
            </div>
          )}

          {/* SCREEN 4: PERSONALIZATION */}
          {activeStage === 4 && (
            <div className="space-y-4">
              <div className="flex items-center space-x-2 text-emerald-400 font-bold text-xs uppercase tracking-wider">
                <UserCheck className="w-4 h-4" />
                <span>Screen 4: Personalization & DND Reasoning</span>
              </div>

              <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
                <div className="bg-slate-900 p-3.5 rounded-xl border border-slate-800">
                  <span className="text-[10px] text-slate-400 uppercase font-semibold">Relationship</span>
                  <span className="text-sm font-bold text-slate-200 block">{screen_4_personalization.sender_relationship}</span>
                </div>

                <div className="bg-slate-900 p-3.5 rounded-xl border border-slate-800">
                  <span className="text-[10px] text-slate-400 uppercase font-semibold">Business Trust Rating</span>
                  <span className="text-sm font-bold text-cyan-400 block font-mono">{screen_4_personalization.business_trust_score}</span>
                </div>

                <div className="bg-slate-900 p-3.5 rounded-xl border border-slate-800">
                  <span className="text-[10px] text-slate-400 uppercase font-semibold">Notification Fatigue Index</span>
                  <span className="text-sm font-bold text-amber-400 block font-mono">
                    {(screen_4_personalization.notification_fatigue_index * 100).toFixed(0)}%
                  </span>
                </div>
              </div>
            </div>
          )}

          {/* SCREEN 5: HISTORICAL RETRIEVAL */}
          {activeStage === 5 && (
            <div className="space-y-4">
              <div className="flex items-center space-x-2 text-emerald-400 font-bold text-xs uppercase tracking-wider">
                <Search className="w-4 h-4" />
                <span>Screen 5: Historical Retrieval & Evidence Match</span>
              </div>

              <div className="bg-slate-900 p-4 rounded-xl border border-slate-800 space-y-3">
                <div className="flex items-center justify-between text-xs text-slate-400">
                  <span>Searched History Logs: <strong className="text-slate-200">{screen_5_historical_retrieval.searched_records_count} messages</strong></span>
                  <span>Matched Evidence IDs: <strong className="text-emerald-400 font-mono">{screen_5_historical_retrieval.matched_evidence_ids.join("; ")}</strong></span>
                </div>

                {screen_5_historical_retrieval.evidence_details.length > 0 ? (
                  <div className="space-y-2">
                    <span className="text-xs text-slate-400 font-semibold block">Matched Historical Precedents:</span>
                    {screen_5_historical_retrieval.evidence_details.map((ev, idx) => (
                      <div key={idx} className="p-2.5 bg-slate-950 rounded-lg border border-slate-800 text-xs flex items-center justify-between">
                        <span className="font-mono text-emerald-400 font-bold mr-2">{ev.message_id}</span>
                        <span className="text-slate-300 truncate flex-1">{ev.content}</span>
                        <span className="text-slate-500 text-[10px] ml-2">{ev.timestamp}</span>
                      </div>
                    ))}
                  </div>
                ) : (
                  <p className="text-xs text-slate-500 italic">No historical interaction precedent required (evidence = none).</p>
                )}
              </div>
            </div>
          )}

          {/* SCREEN 6: DECISION ENGINE */}
          {activeStage === 6 && (
            <div className="space-y-4">
              <div className="flex items-center space-x-2 text-emerald-400 font-bold text-xs uppercase tracking-wider">
                <Cpu className="w-4 h-4" />
                <span>Screen 6: Ensemble Decision Engine Evaluation</span>
              </div>

              <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
                <div className="bg-slate-900 p-3.5 rounded-xl border border-slate-800">
                  <span className="text-[10px] text-slate-400 uppercase font-semibold">Priority Score</span>
                  <span className="text-xl font-extrabold text-emerald-400 font-mono">
                    {screen_6_decision_engine.priority_score.toFixed(3)}
                  </span>
                </div>

                <div className="bg-slate-900 p-3.5 rounded-xl border border-slate-800">
                  <span className="text-[10px] text-slate-400 uppercase font-semibold">Risk Index</span>
                  <span className="text-xl font-extrabold text-rose-400 font-mono">
                    {screen_6_decision_engine.risk_score.toFixed(3)}
                  </span>
                </div>

                <div className="bg-slate-900 p-3.5 rounded-xl border border-slate-800">
                  <span className="text-[10px] text-slate-400 uppercase font-semibold">Importance Score</span>
                  <span className="text-xl font-extrabold text-cyan-400 font-mono">
                    {screen_6_decision_engine.importance_score.toFixed(3)}
                  </span>
                </div>

                <div className="bg-slate-900 p-3.5 rounded-xl border border-slate-800">
                  <span className="text-[10px] text-slate-400 uppercase font-semibold">Confidence</span>
                  <span className="text-xl font-extrabold text-amber-400 font-mono">
                    {(screen_6_decision_engine.confidence * 100).toFixed(1)}%
                  </span>
                </div>
              </div>
            </div>
          )}

          {/* SCREEN 7: FINAL RESULT */}
          {activeStage === 7 && (
            <div className="space-y-4">
              <div className="flex items-center space-x-2 text-emerald-400 font-bold text-xs uppercase tracking-wider">
                <CheckCircle2 className="w-4 h-4" />
                <span>Screen 7: Final Decision Output Deliverable</span>
              </div>

              <div className="bg-slate-900 p-5 rounded-xl border border-slate-800 space-y-4">
                <div className="flex items-center justify-between">
                  <div className="space-y-0.5">
                    <span className="text-xs text-slate-400 font-mono">Output Deliverable Record</span>
                    <h3 className="text-lg font-bold text-slate-100 font-mono">{screen_7_final_result.message_id}</h3>
                  </div>

                  <span
                    className={`px-4 py-1.5 rounded-xl text-sm font-black uppercase tracking-wider border shadow-lg ${
                      action === "notify"
                        ? "bg-emerald-500/20 text-emerald-300 border-emerald-500/50 shadow-emerald-500/10"
                        : action === "digest"
                        ? "bg-amber-500/20 text-amber-300 border-amber-500/50 shadow-amber-500/10"
                        : "bg-rose-500/20 text-rose-300 border-rose-500/50 shadow-rose-500/10"
                    }`}
                  >
                    Action: {action}
                  </span>
                </div>

                <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 text-xs">
                  <div className="bg-slate-950 p-3 rounded-lg border border-slate-800">
                    <span className="text-slate-500 font-semibold block">Message Type</span>
                    <span className="font-bold text-slate-200 font-mono">{screen_7_final_result.message_type}</span>
                  </div>
                  <div className="bg-slate-950 p-3 rounded-lg border border-slate-800">
                    <span className="text-slate-500 font-semibold block">Confidence</span>
                    <span className="font-bold text-amber-400 font-mono">{screen_7_final_result.confidence}</span>
                  </div>
                  <div className="bg-slate-950 p-3 rounded-lg border border-slate-800">
                    <span className="text-slate-500 font-semibold block">Evidence Message IDs</span>
                    <span className="font-bold text-emerald-400 font-mono">{screen_7_final_result.evidence_message_ids}</span>
                  </div>
                </div>

                <div className="bg-slate-950 p-3.5 rounded-lg border border-slate-800 text-xs text-slate-300">
                  <span className="font-bold text-slate-200 block mb-1">Generated Rationale Reason:</span>
                  {screen_7_final_result.reason}
                </div>
              </div>
            </div>
          )}
        </motion.div>
      </AnimatePresence>
    </div>
  );
};
