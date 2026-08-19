#!/usr/bin/env bun
/**
 * WebSocket relay between Cursor TalkToFigma MCP and the Figma plugin.
 * Keep this process running while reviewing copy.
 */

import type { Server, ServerWebSocket } from "bun";

const port = Number(process.env.PORT || 3055);
const channels = new Map<string, Set<ServerWebSocket<unknown>>>();

function handleConnection(ws: ServerWebSocket<unknown>) {
  console.log("New client connected");
  ws.send(
    JSON.stringify({
      type: "system",
      message: "Please join a channel to start chatting",
    }),
  );
}

const server = Bun.serve({
  port,
  fetch(req: Request, server: Server) {
    if (req.method === "OPTIONS") {
      return new Response(null, {
        headers: {
          "Access-Control-Allow-Origin": "*",
          "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
          "Access-Control-Allow-Headers": "Content-Type, Authorization",
        },
      });
    }

    const success = server.upgrade(req, {
      headers: { "Access-Control-Allow-Origin": "*" },
    });
    if (success) return undefined;

    return new Response("WebSocket server running", {
      headers: { "Access-Control-Allow-Origin": "*" },
    });
  },
  websocket: {
    open: handleConnection,
    message(ws, message) {
      try {
        const data = JSON.parse(String(message));
        if (data.type === "join") {
          const channelName = data.channel;
          if (!channelName || typeof channelName !== "string") {
            ws.send(JSON.stringify({ type: "error", message: "Channel name is required" }));
            return;
          }
          if (!channels.has(channelName)) channels.set(channelName, new Set());
          const channelClients = channels.get(channelName)!;
          channelClients.add(ws);
          console.log(`Client joined "${channelName}" (${channelClients.size} clients)`);
          ws.send(
            JSON.stringify({
              type: "system",
              message: `Joined channel: ${channelName}`,
              channel: channelName,
            }),
          );
          ws.send(
            JSON.stringify({
              type: "system",
              message: {
                id: data.id,
                result: "Connected to channel: " + channelName,
              },
              channel: channelName,
            }),
          );
          channelClients.forEach((client) => {
            if (client !== ws && client.readyState === WebSocket.OPEN) {
              client.send(
                JSON.stringify({
                  type: "system",
                  message: "A new user has joined the channel",
                  channel: channelName,
                }),
              );
            }
          });
          return;
        }

        if (data.type === "message" || data.type === "progress_update") {
          const channelName = data.channel;
          if (!channelName) return;
          const channelClients = channels.get(channelName);
          if (!channelClients || !channelClients.has(ws)) {
            if (data.type === "message") {
              ws.send(JSON.stringify({ type: "error", message: "You must join the channel first" }));
            }
            return;
          }
          channelClients.forEach((client) => {
            if (client !== ws && client.readyState === WebSocket.OPEN) {
              client.send(
                data.type === "message"
                  ? JSON.stringify({
                      type: "broadcast",
                      message: data.message,
                      sender: "peer",
                      channel: channelName,
                    })
                  : JSON.stringify(data),
              );
            }
          });
        }
      } catch (err) {
        console.error("Error handling message:", err);
      }
    },
    close(ws) {
      channels.forEach((clients) => clients.delete(ws));
      console.log("Client disconnected");
    },
  },
});

console.log(`WebSocket server running on port ${server.port}`);
