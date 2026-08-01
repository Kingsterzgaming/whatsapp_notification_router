import React, { useState } from "react";
import { MessageItem } from "../types";
import { Search, Filter, MessageSquare, Image, Mic, User, Users, Building, ChevronRight, Sparkles } from "lucide-react";

interface MessageListProps {
  messages: MessageItem[];
  selectedMessageId: string | null;
  onSelectMessage: (id: string) => void;
}

export const MessageList: React.FC<MessageListProps> = ({
  messages,
  selectedMessageId,
  onSelectMessage,
}) => {
  const [searchTerm, setSearchTerm] = useState("");
  const [actionFilter, setActionFilter] = useState<string>("all");
  const [mediaFilter, setMediaFilter] = useState<string>("all");

  const filteredMessages = messages.filter((msg) => {
    const matchesSearch =
      msg.message_id.toLowerCase().includes(searchTerm.toLowerCase()) ||
      msg.sender_name.toLowerCase().includes(searchTerm.toLowerCase()) ||
      msg.content.toLowerCase().includes(searchTerm.toLowerCase());

    const matchesAction =
      actionFilter === "all" || msg.decision?.action?.toLowerCase() === actionFilter.toLowerCase();

    const matchesMedia = mediaFilter === "all" || msg.media_type.toLowerCase() === mediaFilter.toLowerCase();

    return matchesSearch && matchesAction && matchesMedia;
  });

  return (
    <div className="bg-slate-900 border border-slate-800 rounded-2xl p-5 shadow-xl space-y-4">
      {/* Header and Controls */}
      <div className="flex flex-col sm:flex-row items-stretch sm:items-center justify-between gap-3 pb-3 border-b border-slate-800">
        <div>
          <h2 className="text-base font-bold text-slate-100 flex items-center space-x-2">
            <MessageSquare className="w-5 h-5 text-emerald-400" />
            <span>Message Dataset Matrix ({filteredMessages.length})</span>
          </h2>
          <p className="text-xs text-slate-400">Select any message to trigger interactive 7-stage AI trace</p>
        </div>

        {/* Filters */}
        <div className="flex flex-wrap items-center gap-2">
          {/* Search Input */}
          <div className="relative flex-1 sm:w-48">
            <Search className="w-3.5 h-3.5 text-slate-400 absolute left-3 top-2.5" />
            <input
              type="text"
              placeholder="Search ID, sender, text..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="w-full bg-slate-950 border border-slate-800 rounded-lg pl-8 pr-3 py-1.5 text-xs text-slate-200 placeholder-slate-500 focus:outline-none focus:border-emerald-500"
            />
          </div>

          {/* Action Filter */}
          <select
            value={actionFilter}
            onChange={(e) => setActionFilter(e.target.value)}
            className="bg-slate-950 border border-slate-800 rounded-lg px-2.5 py-1.5 text-xs text-slate-300 font-semibold focus:outline-none focus:border-emerald-500"
          >
            <option value="all">All Actions</option>
            <option value="notify">Notify</option>
            <option value="digest">Digest</option>
            <option value="mute">Mute</option>
          </select>

          {/* Media Filter */}
          <select
            value={mediaFilter}
            onChange={(e) => setMediaFilter(e.target.value)}
            className="bg-slate-950 border border-slate-800 rounded-lg px-2.5 py-1.5 text-xs text-slate-300 font-semibold focus:outline-none focus:border-emerald-500"
          >
            <option value="all">All Media</option>
            <option value="text">Text</option>
            <option value="image">Image</option>
            <option value="voice">Voice</option>
          </select>
        </div>
      </div>

      {/* Message List Grid */}
      <div className="max-h-[600px] overflow-y-auto space-y-2 pr-1 custom-scrollbar">
        {filteredMessages.length === 0 ? (
          <div className="p-8 text-center text-slate-500 text-xs">
            No messages match the current filter criteria.
          </div>
        ) : (
          filteredMessages.map((msg) => {
            const isSelected = msg.message_id === selectedMessageId;
            const action = msg.decision?.action?.toLowerCase() || "digest";

            return (
              <div
                key={msg.message_id}
                onClick={() => onSelectMessage(msg.message_id)}
                className={`p-3.5 rounded-xl border transition-all cursor-pointer flex items-center justify-between gap-3 ${
                  isSelected
                    ? "bg-slate-800/90 border-emerald-500/60 shadow-md shadow-emerald-500/10"
                    : "bg-slate-950/60 border-slate-800 hover:bg-slate-850 hover:border-slate-700"
                }`}
              >
                <div className="flex items-start space-x-3 min-w-0 flex-1">
                  {/* Sender Icon Badge */}
                  <div className="p-2 rounded-lg bg-slate-900 border border-slate-800 text-slate-400 mt-0.5 shrink-0">
                    {msg.is_business ? (
                      <Building className="w-4 h-4 text-cyan-400" />
                    ) : msg.is_group ? (
                      <Users className="w-4 h-4 text-purple-400" />
                    ) : (
                      <User className="w-4 h-4 text-slate-300" />
                    )}
                  </div>

                  {/* Content Preview */}
                  <div className="min-w-0 flex-1 space-y-1">
                    <div className="flex items-center space-x-2">
                      <span className="text-xs font-mono font-bold text-emerald-400">{msg.message_id}</span>
                      <span className="text-xs font-semibold text-slate-200 truncate">{msg.sender_name}</span>
                      <span className="text-[10px] text-slate-500">• {msg.timestamp}</span>
                    </div>

                    <p className="text-xs text-slate-300 truncate font-normal">{msg.content || "(No text content)"}</p>

                    <div className="flex items-center space-x-2 pt-0.5">
                      <span className="text-[10px] px-1.5 py-0.5 rounded bg-slate-900 text-slate-400 border border-slate-800 uppercase font-mono">
                        {msg.media_type}
                      </span>
                      {msg.decision?.message_type && (
                        <span className="text-[10px] px-1.5 py-0.5 rounded bg-slate-900 text-slate-400 border border-slate-800 font-mono">
                          {msg.decision.message_type}
                        </span>
                      )}
                    </div>
                  </div>
                </div>

                {/* Routing Action Badge */}
                <div className="flex items-center space-x-2 shrink-0">
                  <span
                    className={`px-2.5 py-1 rounded-full text-[11px] font-extrabold uppercase tracking-wide border ${
                      action === "notify"
                        ? "bg-emerald-500/10 text-emerald-400 border-emerald-500/30"
                        : action === "digest"
                        ? "bg-amber-500/10 text-amber-400 border-amber-500/30"
                        : "bg-rose-500/10 text-rose-400 border-rose-500/30"
                    }`}
                  >
                    {action}
                  </span>
                  <ChevronRight className="w-4 h-4 text-slate-600" />
                </div>
              </div>
            );
          })
        )}
      </div>
    </div>
  );
};
