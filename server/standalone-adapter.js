"use strict";

const http = require("http");
const { randomUUID } = require("crypto");
const { WebSocketServer } = require("ws");

const PORT = process.env.HERMES_ADAPTER_PORT || 18790;
const agents = new Map([
  ["demo-orchestrator", { id: "demo-orchestrator", name: "Avery", role: "Orchestrator", workspace: "/demo/orchestrator" }],
  ["demo-researcher", { id: "demo-researcher", name: "Mika", role: "Research", workspace: "/demo/research" }],
  ["demo-builder", { id: "demo-builder", name: "Rune", role: "Builder", workspace: "/demo/builder" }],
]);
const conversationHistory = new Map();

function randomId() { return randomUUID().replace(/-/g, ""); }
function sessionKeyFor(agentId) { return `agent:${agentId}:main`; }

const server = http.createServer((req, res) => {
  res.writeHead(200, { "Content-Type": "text/plain" });
  res.end("Virtual Office Standalone Adapter Running\n");
});

const wss = new WebSocketServer({ server });

wss.on("error", (err) => console.error("WSS Error:", err));

wss.on("connection", (ws) => {
  let connected = false;
  let globalSeq = 0;

  const send = (frame) => {
    if (ws.readyState !== ws.OPEN) return;
    ws.send(JSON.stringify(frame));
  };

  send({ type: "event", event: "connect.challenge", payload: { nonce: randomId() } });

  ws.on("message", async (raw) => {
    let frame;
    try { frame = JSON.parse(raw.toString("utf8")); } catch { return; }
    if (!frame || frame.type !== "req") return;
    const { id, method, params = {} } = frame;

    if (method === "connect") {
      connected = true;
      send({
        type: "res",
        id,
        ok: true,
        payload: {
          type: "hello-ok",
          protocol: 3,
          adapterType: "standalone-mock",
          authenticated: true,
          user: { id: "boss-dede", name: "Dede", role: "admin" },
          features: { methods: ["agents.list", "sessions.list", "chat.send", "chat.history", "status", "models.list", "canvas.state"] },
          snapshot: {
            health: {
              status: "healthy",
              backend: "connected",
              agents: [...agents.values()].map(a => ({ agentId: a.id, name: a.name, isDefault: a.id === "demo-orchestrator", status: "active" })),
              defaultAgentId: "demo-orchestrator"
            }
          }
        }
      });
      return;
    }

    if (!connected) {
      send({ type: "res", id, ok: false, error: { code: "not_connected", message: "Send connect first." } });
      return;
    }

    if (method === "agents.list") {
      send({ type: "res", id, ok: true, payload: { defaultId: "demo-orchestrator", mainKey: "main", agents: [...agents.values()].map(a => ({ id: a.id, name: a.name, role: a.role, workspace: a.workspace, identity: { name: a.name, emoji: "🤖" } })) } });
    } else if (method === "sessions.list") {
      const sessions = [...agents.values()].map(a => ({
        key: sessionKeyFor(a.id),
        agentId: a.id,
        updatedAt: Date.now(),
        displayName: "Main",
        origin: { label: a.name, provider: "standalone" },
        model: "hermes",
      }));
      send({ type: "res", id, ok: true, payload: { sessions } });
    } else if (method === "chat.history") {
      const key = params.sessionKey || sessionKeyFor("demo-orchestrator");
      const messages = conversationHistory.get(key) || [];
      send({ type: "res", id, ok: true, payload: { sessionKey: key, messages } });
    } else if (method === "chat.send") {
      const sessionKey = params.sessionKey || sessionKeyFor("demo-orchestrator");
      const message = String(params.message || "").trim();
      const runId = randomId();
      send({ type: "res", id, ok: true, payload: { status: "started", runId } });

      setTimeout(() => {
        const reply = `Autonomous response: Received "${message}". Office system operating normally.`;
        if (!conversationHistory.has(sessionKey)) conversationHistory.set(sessionKey, []);
        conversationHistory.get(sessionKey).push({ role: "user", content: message });
        conversationHistory.get(sessionKey).push({ role: "assistant", content: reply });

        send({
          type: "event",
          event: "chat",
          seq: globalSeq++,
          payload: { runId, sessionKey, state: "final", stopReason: "end_turn", message: { role: "assistant", content: reply } }
        });
      }, 500);
    } else if (method === "status" || method === "health") {
      send({
        type: "res",
        id,
        ok: true,
        payload: {
          status: "ok",
          backend: "connected",
          activeAgents: agents.size,
          uptime: process.uptime()
        }
      });
    } else {
      send({ type: "res", id, ok: true, payload: {} });
    }
  });
});

server.listen(PORT, "127.0.0.1", () => {
  console.log(`[Standalone Adapter] Listening on ws://localhost:${PORT}`);
});
