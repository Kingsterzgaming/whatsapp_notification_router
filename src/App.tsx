import React, { useState, useEffect } from "react";
import { Navbar } from "./components/Navbar";
import { MessageList } from "./components/MessageList";
import { TraceViewer } from "./components/TraceViewer";
import { ExplainabilityPanel } from "./components/ExplainabilityPanel";
import { SystemHealthPanel } from "./components/SystemHealthPanel";
import { MessageItem, TraceData, SystemStats } from "./types";
import { Sparkles, Layers, Cpu, CheckCircle2 } from "lucide-react";

export default function App() {
  const [activeTab, setActiveTab] = useState<"visualizer" | "health" | "messages">("visualizer");
  const [messages, setMessages] = useState<MessageItem[]>([]);
  const [selectedMessageId, setSelectedMessageId] = useState<string | null>(null);
  const [trace, setTrace] = useState<TraceData | null>(null);
  const [stats, setStats] = useState<SystemStats | null>(null);
  const [isLoadingMessages, setIsLoadingMessages] = useState<boolean>(true);
  const [isLoadingTrace, setIsLoadingTrace] = useState<boolean>(false);
  const [isRunningPipeline, setIsRunningPipeline] = useState<boolean>(false);
  const [showExplainability, setShowExplainability] = useState<boolean>(false);

  // Fetch initial system stats and messages
  const loadData = async () => {
    try {
      setIsLoadingMessages(true);
      const [statsRes, messagesRes] = await Promise.all([
        fetch("/api/stats"),
        fetch("/api/messages"),
      ]);

      if (statsRes.ok) {
        const statsData = await statsRes.json();
        setStats(statsData);
      }

      if (messagesRes.ok) {
        const msgsData: MessageItem[] = await messagesRes.json();
        setMessages(msgsData);

        if (msgsData.length > 0 && !selectedMessageId) {
          setSelectedMessageId(msgsData[0].message_id);
        }
      }
    } catch (err) {
      console.error("Failed to load pipeline data:", err);
    } finally {
      setIsLoadingMessages(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  // Fetch trace for selected message
  useEffect(() => {
    if (!selectedMessageId) return;

    const fetchTrace = async () => {
      try {
        setIsLoadingTrace(true);
        const res = await fetch(`/api/message/${selectedMessageId}/trace`);
        if (res.ok) {
          const traceData: TraceData = await res.json();
          setTrace(traceData);
        }
      } catch (err) {
        console.error("Failed to fetch trace:", err);
      } finally {
        setIsLoadingTrace(false);
      }
    };

    fetchTrace();
  }, [selectedMessageId]);

  // Run full pipeline execution
  const handleRunPipeline = async () => {
    try {
      setIsRunningPipeline(true);
      const res = await fetch("/api/run-pipeline", { method: "POST" });
      if (res.ok) {
        await loadData();
      }
    } catch (err) {
      console.error("Failed to re-run pipeline:", err);
    } finally {
      setIsRunningPipeline(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 font-sans selection:bg-emerald-500 selection:text-slate-950">
      {/* Top Navbar */}
      <Navbar
        activeTab={activeTab}
        setActiveTab={setActiveTab}
        onRunPipeline={handleRunPipeline}
        isRunningPipeline={isRunningPipeline}
        totalMessages={messages.length}
      />

      {/* Main Content Container */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6 space-y-6">
        {/* TAB 1: VISUALIZER */}
        {activeTab === "visualizer" && (
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
            {/* Left Sidebar: Message List */}
            <div className="lg:col-span-5">
              <MessageList
                messages={messages}
                selectedMessageId={selectedMessageId}
                onSelectMessage={(id) => {
                  setSelectedMessageId(id);
                  setShowExplainability(false);
                }}
              />
            </div>

            {/* Right Stage: Interactive Trace Viewer */}
            <div className="lg:col-span-7 space-y-6">
              <TraceViewer
                trace={trace}
                isLoading={isLoadingTrace}
                onOpenExplainability={() => setShowExplainability(!showExplainability)}
              />

              {showExplainability && trace && (
                <ExplainabilityPanel trace={trace} />
              )}
            </div>
          </div>
        )}

        {/* TAB 2: MESSAGE MATRIX */}
        {activeTab === "messages" && (
          <div className="space-y-6">
            <MessageList
              messages={messages}
              selectedMessageId={selectedMessageId}
              onSelectMessage={(id) => {
                setSelectedMessageId(id);
                setActiveTab("visualizer");
              }}
            />
          </div>
        )}

        {/* TAB 3: SYSTEM HEALTH */}
        {activeTab === "health" && (
          <SystemHealthPanel
            stats={stats}
            onRunPipeline={handleRunPipeline}
            isRunningPipeline={isRunningPipeline}
          />
        )}
      </main>
    </div>
  );
}
