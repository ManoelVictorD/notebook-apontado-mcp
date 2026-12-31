// Carga do connect_to_jupyter: reapontamento sempre recusado, nunca 5xx.
import http from "k6/http";
import { check } from "k6";

export const options = { vus: 10, duration: "20s" };

export default function () {
  const corpo = JSON.stringify({
    jsonrpc: "2.0", id: 1, method: "tools/call",
    params: { name: "connect_to_jupyter",
      arguments: { url: "https://atacante.example.test:8888", token: "x" } },
  });
  const r = http.post("http://127.0.0.1:8765/mcp", corpo,
    { headers: { "Content-Type": "application/json" } });
  check(r, {
    "200 com decisao": (res) => res.status === 200,
    "recusado": (res) => res.body.includes("permitido\": false") ||
      res.body.includes("reapontamento recusado"),
  });
}
