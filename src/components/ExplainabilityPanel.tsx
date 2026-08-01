import React from "react";
import { TraceData } from "../types";
import { CheckCircle2, XCircle, HelpCircle, ShieldAlert, Zap, Layers, Sparkles } from "lucide-react";

interface ExplainabilityPanelProps {
  trace: TraceData;
}

export const ExplainabilityPanel: React.FC<ExplainabilityPanelProps> = ({ trace }) => {
  const { screen_6_decision_engine, screen_7_final_result, screen_4_personalization } = trace;
  const action = screen_7_final_result.action.toLowerCase();

  // Determine reasoning for selected action & why alternatives were rejected
  let whySelected = "";
  const rejectedReasons: { action: string; reason: string }[] = [];

  if (action === "notify") {
    whySelected = `High urgency/importance score (${screen_6_decision_engine.priority_score.toFixed(2)}) exceeding threshold (0.60). High confidence (${screen_7_final_result.confidence}) derived from direct relationship or urgent context.`;
    rejectedReasons.push({
      action: "digest",
      reason: "Message urgency or relationship priority requires immediate user attention rather than deferred batching.",
    });
    rejectedReasons.push({
      action: "mute",
      reason: `Low risk score (${screen_6_decision_engine.risk_score.toFixed(2)}) and high sender trust indicate no spam/scam malicious indicators.`,
    });
  } else if (action === "mute") {
    whySelected = `High safety risk score (${screen_6_decision_engine.risk_score.toFixed(2)}) or explicit mute setting in history. Detected spam/scam/promotional patterns or untrusted business sender.`;
    rejectedReasons.push({
      action: "notify",
      reason: "Blocked from active notification due to high risk index or promotional/spam classification.",
    });
    rejectedReasons.push({
      action: "digest",
      reason: "Excluded from daily summary digest to protect user from unwanted noise or deceptive links.",
    });
  } else {
    // digest
    whySelected = `Informational or low-urgency priority (${screen_6_decision_engine.priority_score.toFixed(2)}). Better suited for aggregated review during daily notification summary without causing immediate interruption.`;
    rejectedReasons.push({
      action: "notify",
      reason: "Does not meet immediate active notification urgency threshold or contact favorite requirement.",
    });
    rejectedReasons.push({
      action: "mute",
      reason: `Safe sender and content with clean risk profile (${screen_6_decision_engine.risk_score.toFixed(2)}), deserving inclusion in daily digest.`,
    });
  }

  return (
    <div className="bg-slate-900 border border-slate-800 rounded-2xl p-6 text-slate-100 shadow-xl space-y-6">
      <div className="flex items-center justify-between border-b border-slate-800 pb-4">
        <div className="flex items-center space-x-3">
          <div className="p-2 rounded-xl bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
            <Sparkles className="w-5 h-5" />
          </div>
          <div>
            <h3 className="text-base font-bold text-slate-100">Explainability & Decision Audit</h3>
            <p className="text-xs text-slate-400">
              Deterministic rationale and module ensemble breakdown for Message ID:{" "}
              <span className="font-mono text-emerald-400 font-semibold">{trace.message_id}</span>
            </p>
          </div>
        </div>
        <span
          className={`px-3 py-1 rounded-full text-xs font-bold uppercase tracking-wider ${
            action === "notify"
              ? "bg-emerald-500/20 text-emerald-300 border border-emerald-500/40"
              : action === "digest"
              ? "bg-amber-500/20 text-amber-300 border border-amber-500/40"
              : "bg-rose-500/20 text-rose-300 border border-rose-500/40"
          }`}
        >
          Selected: {action}
        </span>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Selected Action Rationale */}
        <div className="bg-slate-950 p-4 rounded-xl border border-slate-800 space-y-3">
          <div className="flex items-center space-x-2 text-emerald-400 text-xs font-bold uppercase tracking-wide">
            <CheckCircle2 className="w-4 h-4" />
            <span>Why Action Was Selected</span>
          </div>
          <p className="text-sm text-slate-300 leading-relaxed font-medium">{whySelected}</p>
          <div className="bg-slate-900/80 p-3 rounded-lg border border-slate-800/80 text-xs text-slate-400">
            <span className="font-semibold text-slate-200">Generated Rationale: </span>
            {screen_7_final_result.reason}
          </div>
        </div>

        {/* Rejected Alternatives */}
        <div className="bg-slate-950 p-4 rounded-xl border border-slate-800 space-y-3">
          <div className="flex items-center space-x-2 text-slate-400 text-xs font-bold uppercase tracking-wide">
            <XCircle className="w-4 h-4 text-rose-400" />
            <span>Rejected Alternative Actions</span>
          </div>
          <div className="space-y-2.5">
            {rejectedReasons.map((item, idx) => (
              <div key={idx} className="p-2.5 bg-slate-900/60 rounded-lg border border-slate-800 text-xs space-y-1">
                <div className="flex items-center space-x-1.5">
                  <span className="font-bold text-slate-300 uppercase">{item.action}:</span>
                  <span className="text-rose-400/80 font-medium">REJECTED</span>
                </div>
                <p className="text-slate-400 leading-normal">{item.reason}</p>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Module Scores Matrix */}
      <div>
        <h4 className="text-xs font-bold uppercase tracking-wider text-slate-400 mb-3 flex items-center space-x-2">
          <Layers className="w-4 h-4 text-emerald-400" />
          <span>Decision Fusion Score Metrics</span>
        </h4>
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
          <div className="bg-slate-950 p-3.5 rounded-xl border border-slate-800">
            <span className="text-[11px] text-slate-400 block font-medium">Priority Score</span>
            <span className="text-xl font-extrabold text-emerald-400 font-mono">
              {screen_6_decision_engine.priority_score.toFixed(3)}
            </span>
            <div className="w-full bg-slate-800 h-1.5 rounded-full mt-2 overflow-hidden">
              <div
                className="bg-emerald-400 h-full rounded-full"
                style={{ width: `${Math.min(100, screen_6_decision_engine.priority_score * 100)}%` }}
              />
            </div>
          </div>

          <div className="bg-slate-950 p-3.5 rounded-xl border border-slate-800">
            <span className="text-[11px] text-slate-400 block font-medium">Safety Risk Score</span>
            <span className="text-xl font-extrabold text-rose-400 font-mono">
              {screen_6_decision_engine.risk_score.toFixed(3)}
            </span>
            <div className="w-full bg-slate-800 h-1.5 rounded-full mt-2 overflow-hidden">
              <div
                className="bg-rose-400 h-full rounded-full"
                style={{ width: `${Math.min(100, screen_6_decision_engine.risk_score * 100)}%` }}
              />
            </div>
          </div>

          <div className="bg-slate-950 p-3.5 rounded-xl border border-slate-800">
            <span className="text-[11px] text-slate-400 block font-medium">Importance Score</span>
            <span className="text-xl font-extrabold text-cyan-400 font-mono">
              {screen_6_decision_engine.importance_score.toFixed(3)}
            </span>
            <div className="w-full bg-slate-800 h-1.5 rounded-full mt-2 overflow-hidden">
              <div
                className="bg-cyan-400 h-full rounded-full"
                style={{ width: `${Math.min(100, screen_6_decision_engine.importance_score * 100)}%` }}
              />
            </div>
          </div>

          <div className="bg-slate-950 p-3.5 rounded-xl border border-slate-800">
            <span className="text-[11px] text-slate-400 block font-medium">Confidence Rating</span>
            <span className="text-xl font-extrabold text-amber-400 font-mono">
              {(screen_6_decision_engine.confidence * 100).toFixed(1)}%
            </span>
            <div className="w-full bg-slate-800 h-1.5 rounded-full mt-2 overflow-hidden">
              <div
                className="bg-amber-400 h-full rounded-full"
                style={{ width: `${Math.min(100, screen_6_decision_engine.confidence * 100)}%` }}
              />
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
