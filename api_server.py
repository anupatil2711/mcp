"""
MCPDischarge Premium API Server with WebSocket Support
Real-time agent execution dashboard with live trace streaming
"""

from fastapi import FastAPI, WebSocket, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
import json
import asyncio
import sys
from pathlib import Path
from datetime import datetime
import uuid

# Add src to path
SRC = Path(__file__).parent / "src"
sys.path.insert(0, str(SRC / "servers"))
sys.path.insert(0, str(SRC / "agents"))

from discharge_agent import DischargeCoordinationAgent

app = FastAPI(title="MCPDischarge API")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

PATIENTS = {
    "PAT-001": {"name": "Arjun Mehta", "age": 67, "condition": "Heart Failure (HFrEF)", "ward": "Cardiology"},
    "PAT-002": {"name": "Fatima Sheikh", "age": 68, "condition": "Acute Kidney Injury", "ward": "Nephrology"},
    "PAT-003": {"name": "Meera Krishnan", "age": 48, "condition": "Rheumatoid Arthritis", "ward": "Rheumatology"},
    "PAT-004": {"name": "Vinod Rao", "age": 65, "condition": "Cardiac Amyloidosis", "ward": "Cardiology"},
    "PAT-005": {"name": "Sanjay Patel", "age": 62, "condition": "Lung Cancer (NSCLC)", "ward": "Oncology"},
    "PAT-006": {"name": "Sunita Rao", "age": 38, "condition": "Multiple Sclerosis", "ward": "Neurology"},
}

# Active WebSocket connections
active_connections = {}

@app.get("/api/patients")
async def get_patients():
    """Get list of patients"""
    return PATIENTS

@app.websocket("/ws/discharge/{patient_id}")
async def websocket_discharge(websocket: WebSocket, patient_id: str):
    """WebSocket endpoint for real-time discharge execution"""
    await websocket.accept()
    session_id = str(uuid.uuid4())
    active_connections[session_id] = websocket

    try:
        agent = DischargeCoordinationAgent()

        # Monkey-patch agent to emit events
        original_dispatch = agent._dispatch
        trace_log = []

        async def send_event(event_type, data):
            """Send event to client"""
            message = {
                "type": event_type,
                "timestamp": datetime.now().isoformat(),
                "data": data
            }
            await websocket.send_json(message)

        def traced_dispatch(server, tool, **kwargs):
            """Wrapper to trace each MCP call"""
            import time

            call_id = str(uuid.uuid4())[:8]
            start_time = time.time()

            # Send "executing" event
            import threading
            threading.Thread(
                target=lambda: asyncio.run_coroutine_threadsafe(
                    send_event("trace_step", {
                        "id": call_id,
                        "status": "executing",
                        "server": server,
                        "tool": tool,
                        "timestamp": datetime.now().isoformat(),
                        "arguments": str(kwargs)
                    }),
                    asyncio.get_event_loop()
                )
            ).start()

            try:
                result = original_dispatch(server, tool, **kwargs)
                duration = (time.time() - start_time) * 1000

                trace_log.append({
                    "id": call_id,
                    "server": server,
                    "tool": tool,
                    "status": "success",
                    "duration": duration,
                    "timestamp": datetime.now().isoformat()
                })

                # Send success event
                asyncio.run_coroutine_threadsafe(
                    send_event("trace_step", {
                        "id": call_id,
                        "status": "success",
                        "server": server,
                        "tool": tool,
                        "duration": duration,
                        "timestamp": datetime.now().isoformat()
                    }),
                    asyncio.get_event_loop()
                ).result()

                return result

            except Exception as e:
                duration = (time.time() - start_time) * 1000

                # Check if out-of-stock error
                is_oos = "out of stock" in str(e).lower()

                trace_log.append({
                    "id": call_id,
                    "server": server,
                    "tool": tool,
                    "status": "failed",
                    "error": str(e),
                    "duration": duration,
                    "timestamp": datetime.now().isoformat()
                })

                asyncio.run_coroutine_threadsafe(
                    send_event("trace_step", {
                        "id": call_id,
                        "status": "failed",
                        "server": server,
                        "tool": tool,
                        "error": str(e),
                        "duration": duration,
                        "timestamp": datetime.now().isoformat(),
                        "suggestion": "Use alternative drug" if is_oos else None
                    }),
                    asyncio.get_event_loop()
                ).result()

                raise

        agent._dispatch = traced_dispatch

        # Run discharge
        await send_event("status", {"message": "Starting discharge orchestration...", "status": "processing"})

        result = agent.orchestrate_discharge(patient_id)

        # Send final results
        await send_event("complete", {
            "success": True,
            "data": result,
            "timestamp": datetime.now().isoformat()
        })

    except Exception as e:
        await send_event("error", {
            "message": str(e),
            "timestamp": datetime.now().isoformat()
        })
    finally:
        del active_connections[session_id]
        await websocket.close()

@app.post("/api/discharge/{patient_id}")
async def start_discharge_http(patient_id: str):
    """HTTP endpoint for discharge (non-WebSocket fallback)"""
    try:
        agent = DischargeCoordinationAgent()
        result = agent.orchestrate_discharge(patient_id)
        return {"success": True, "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/")
async def root():
    """Serve HTML dashboard"""
    return FileResponse("web/index.html", media_type="text/html")

if __name__ == "__main__":
    import uvicorn
    print("""
╔════════════════════════════════════════════════════════════════╗
║            🏥 MCPDischarge Premium Dashboard                   ║
╚════════════════════════════════════════════════════════════════╝

✅ API Server starting...

📊 Dashboard: http://localhost:8000
🔌 WebSocket: ws://localhost:8000/ws/discharge/{patient_id}
📚 API Docs: http://localhost:8000/docs

Press Ctrl+C to stop.
    """)
    uvicorn.run(app, host="0.0.0.0", port=8000)
