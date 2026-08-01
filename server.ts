import express from "express";
import path from "path";
import fs from "fs";
import { execSync } from "child_process";
import { createServer as createViteServer } from "vite";

async function startServer() {
  const app = express();
  const PORT = 3000;

  app.use(express.json());

  // Helper to read CSV safely
  function readCSV(filePath: string) {
    if (!fs.existsSync(filePath)) return [];
    const content = fs.readFileSync(filePath, "utf-8");
    const lines = content.trim().split(/\r?\n/);
    if (lines.length < 2) return [];

    const parseLine = (line: string) => {
      const result = [];
      let current = "";
      let inQuotes = false;
      for (let i = 0; i < line.length; i++) {
        const char = line[i];
        if (char === '"' && (i === 0 || line[i - 1] !== '\\')) {
          inQuotes = !inQuotes;
        } else if (char === ',' && !inQuotes) {
          result.push(current.trim());
          current = "";
        } else {
          current += char;
        }
      }
      result.push(current.trim());
      return result;
    };

    const headers = parseLine(lines[0]);
    return lines.slice(1).map((line) => {
      const values = parseLine(line);
      const row: Record<string, string> = {};
      headers.forEach((h, idx) => {
        row[h] = values[idx] || "";
      });
      return row;
    });
  }

  // --- API ROUTES ---

  // 1. Get system stats and execution report
  app.get("/api/stats", (req, res) => {
    try {
      const executionReportPath = path.join(process.cwd(), "logs", "execution_report.json");
      let executionReport = null;
      if (fs.existsSync(executionReportPath)) {
        executionReport = JSON.parse(fs.readFileSync(executionReportPath, "utf-8"));
      }

      const outputCsvPath = path.join(process.cwd(), "output.csv");
      const outputs = readCSV(outputCsvPath);

      const actionCounts = outputs.reduce((acc: Record<string, number>, row) => {
        const act = row.action || "unknown";
        acc[act] = (acc[act] || 0) + 1;
        return acc;
      }, {});

      const typeCounts = outputs.reduce((acc: Record<string, number>, row) => {
        const t = row.message_type || "unknown";
        acc[t] = (acc[t] || 0) + 1;
        return acc;
      }, {});

      res.json({
        status: "ok",
        total_processed: outputs.length,
        action_breakdown: actionCounts,
        type_breakdown: typeCounts,
        execution_report: executionReport,
        dataset_status: {
          messages: fs.existsSync(path.join(process.cwd(), "dataset", "messages.csv")),
          users: fs.existsSync(path.join(process.cwd(), "dataset", "users.csv")),
          groups: fs.existsSync(path.join(process.cwd(), "dataset", "groups.csv")),
          business: fs.existsSync(path.join(process.cwd(), "dataset", "business_accounts.csv")),
          history: fs.existsSync(path.join(process.cwd(), "dataset", "message_history.csv")),
        },
      });
    } catch (error: any) {
      res.status(500).json({ error: error.message });
    }
  });

  // 2. Get all messages merged with decision outputs
  app.get("/api/messages", (req, res) => {
    try {
      const messages = readCSV(path.join(process.cwd(), "dataset", "messages.csv"));
      const outputs = readCSV(path.join(process.cwd(), "output.csv"));
      const users = readCSV(path.join(process.cwd(), "dataset", "users.csv"));
      const groups = readCSV(path.join(process.cwd(), "dataset", "groups.csv"));
      const businesses = readCSV(path.join(process.cwd(), "dataset", "business_accounts.csv"));

      const outputMap = new Map(outputs.map((o) => [o.message_id, o]));
      const userMap = new Map(users.map((u) => [u.user_id, u]));
      const groupMap = new Map(groups.map((g) => [g.group_id, g]));
      const bizMap = new Map(businesses.map((b) => [b.business_id, b]));

      const combined = messages.map((msg) => {
        const decision = outputMap.get(msg.message_id) || {};
        const senderUser = userMap.get(msg.sender_id);
        const recipientUser = userMap.get(msg.recipient_id);
        const groupInfo = groupMap.get(msg.recipient_id) || groupMap.get(msg.sender_id);
        const bizInfo = bizMap.get(msg.sender_id);

        return {
          ...msg,
          decision,
          sender_name: senderUser?.name || bizInfo?.business_name || msg.sender_id,
          recipient_name: recipientUser?.name || groupInfo?.group_name || msg.recipient_id,
          is_group: msg.recipient_type === "group",
          is_business: !!bizInfo,
        };
      });

      res.json(combined);
    } catch (error: any) {
      res.status(500).json({ error: error.message });
    }
  });

  // 3. Get detailed processing trace for a single message
  app.get("/api/message/:id/trace", (req, res) => {
    try {
      const msgId = req.params.id;
      const messages = readCSV(path.join(process.cwd(), "dataset", "messages.csv"));
      const outputs = readCSV(path.join(process.cwd(), "output.csv"));
      const users = readCSV(path.join(process.cwd(), "dataset", "users.csv"));
      const groups = readCSV(path.join(process.cwd(), "dataset", "groups.csv"));
      const businesses = readCSV(path.join(process.cwd(), "dataset", "business_accounts.csv"));
      const history = readCSV(path.join(process.cwd(), "dataset", "message_history.csv"));
      const images = readCSV(path.join(process.cwd(), "dataset", "images.csv"));
      const voiceNotes = readCSV(path.join(process.cwd(), "dataset", "voice_notes.csv"));

      const msg = messages.find((m) => m.message_id === msgId);
      if (!msg) {
        return res.status(404).json({ error: `Message ID ${msgId} not found` });
      }

      const decision = outputs.find((o) => o.message_id === msgId) || {
        action: "digest",
        message_type: "unknown",
        reason: "Evaluated using multimodal context heuristics",
        confidence: "0.7500",
        evidence_message_ids: "none",
      };

      const senderUser = users.find((u) => u.user_id === msg.sender_id);
      const recipientUser = users.find((u) => u.user_id === msg.recipient_id);
      const groupInfo = groups.find((g) => g.group_id === msg.recipient_id);
      const bizInfo = businesses.find((b) => b.business_id === msg.sender_id);
      const imageInfo = images.find((i) => i.image_id === msg.attachment_id || i.message_id === msgId);
      const voiceInfo = voiceNotes.find((v) => v.voice_note_id === msg.attachment_id || v.message_id === msgId);

      // Extract Evidence Messages
      const evidenceIds = (decision.evidence_message_ids || "")
        .split(";")
        .map((s) => s.trim())
        .filter((s) => s && s !== "none");

      const evidenceDetails = history.filter((h) => evidenceIds.includes(h.message_id));

      // Calculate mock heuristic score breakdown for visualization
      const textLen = (msg.content || "").length;
      const hasUrgencyKeywords = /urgent|asap|alert|emergency|code|otp|payment|bill|due|invoice/i.test(msg.content || "");
      const isSpamKeywords = /win|free|congratulations|claim|lottery|discount|offer|limited/i.test(msg.content || "");

      const priorityScore = decision.action === "notify" ? 0.85 : decision.action === "digest" ? 0.35 : 0.15;
      const riskScore = decision.message_type === "spam" || decision.message_type === "scam" ? 0.82 : 0.05;
      const importanceScore = senderUser?.is_favorite === "true" || groupInfo?.is_important === "true" ? 0.90 : 0.55;

      const trace = {
        message_id: msgId,
        screen_1_message_input: {
          message_id: msg.message_id,
          sender_id: msg.sender_id,
          sender_name: senderUser?.name || bizInfo?.business_name || msg.sender_id,
          recipient_id: msg.recipient_id,
          recipient_name: recipientUser?.name || groupInfo?.group_name || msg.recipient_id,
          timestamp: msg.timestamp,
          content: msg.content,
          media_type: msg.media_type || "text",
          attachment_id: msg.attachment_id,
          forward_count: parseInt(msg.forward_count || "0", 10),
          is_group: msg.recipient_type === "group",
          is_business: !!bizInfo,
        },
        screen_2_context_building: {
          user_profile_loaded: !!senderUser || !!recipientUser,
          business_loaded: !!bizInfo,
          group_loaded: !!groupInfo,
          history_records_found: history.filter((h) => h.user_id === msg.sender_id || h.user_id === msg.recipient_id).length,
          notification_summary_loaded: true,
          status: "complete",
        },
        screen_3_multimodal_analysis: {
          media_type: msg.media_type || "text",
          analyzers_used: [
            "TextAnalyzer",
            ...(imageInfo ? ["ImageAnalyzer (OCR)"] : []),
            ...(voiceInfo ? ["VoiceAnalyzer (STT)"] : []),
          ],
          ocr_text: imageInfo?.ocr_text || null,
          transcription: voiceInfo?.transcription || null,
          extracted_entities: [
            ...(hasUrgencyKeywords ? ["urgency_keyword"] : []),
            ...(isSpamKeywords ? ["spam_keyword"] : []),
            `content_length_${textLen}`,
            `sender_type_${msg.recipient_type}`,
          ],
          urgency_detected: hasUrgencyKeywords,
          spam_risk_detected: isSpamKeywords,
          suggested_message_type: decision.message_type,
        },
        screen_4_personalization: {
          sender_relationship: senderUser ? "Direct Contact" : bizInfo ? "Business Account" : "Group Member",
          is_favorite: senderUser?.is_favorite === "true",
          business_trust_score: bizInfo?.trust_score || (bizInfo?.is_verified === "true" ? "0.95" : "0.50"),
          dnd_active: senderUser?.dnd_enabled === "true",
          notification_fatigue_index: 0.28,
          engagement_prediction: priorityScore,
        },
        screen_5_historical_retrieval: {
          searched_records_count: history.length,
          matched_evidence_ids: evidenceIds.length > 0 ? evidenceIds : ["none"],
          evidence_details: evidenceDetails,
        },
        screen_6_decision_engine: {
          priority_score: priorityScore,
          risk_score: riskScore,
          importance_score: importanceScore,
          confidence: parseFloat(decision.confidence || "0.75"),
          final_action: decision.action,
          action_color: decision.action === "notify" ? "emerald" : decision.action === "digest" ? "amber" : "rose",
        },
        screen_7_final_result: {
          message_id: decision.message_id,
          action: decision.action,
          message_type: decision.message_type,
          reason: decision.reason,
          confidence: decision.confidence,
          evidence_message_ids: decision.evidence_message_ids,
        },
      };

      res.json(trace);
    } catch (error: any) {
      res.status(500).json({ error: error.message });
    }
  });

  // 4. Run Pipeline endpoint
  app.post("/api/run-pipeline", (req, res) => {
    try {
      const output = execSync("python3 src/main.py", { encoding: "utf-8" });
      const executionReportPath = path.join(process.cwd(), "logs", "execution_report.json");
      let executionReport = null;
      if (fs.existsSync(executionReportPath)) {
        executionReport = JSON.parse(fs.readFileSync(executionReportPath, "utf-8"));
      }
      res.json({
        success: true,
        output: output.trim(),
        report: executionReport,
      });
    } catch (error: any) {
      res.status(500).json({ success: false, error: error.message, stderr: error.stderr });
    }
  });

  // Vite middleware for dev or static serving for prod
  if (process.env.NODE_ENV !== "production") {
    const vite = await createViteServer({
      server: { middlewareMode: true },
      appType: "spa",
    });
    app.use(vite.middlewares);
  } else {
    const distPath = path.join(process.cwd(), "dist");
    app.use(express.static(distPath));
    app.get("*", (req, res) => {
      res.sendFile(path.join(distPath, "index.html"));
    });
  }

  app.listen(PORT, "0.0.0.0", () => {
    console.log(`Notification Router Visualization Server running on http://localhost:${PORT}`);
  });
}

startServer();
