import os

import sqlite3
import uuid

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from langgraph.checkpoint.sqlite import SqliteSaver

from app.graph import build_graph
from app.data import APPLICATIONS


app = FastAPI(title="Time Travel Debugging Clinic")

DATABASE_PATH = os.getenv("DATABASE_PATH", "checkpoints.db")

connection = sqlite3.connect(
    DATABASE_PATH,
    check_same_thread=False
)

checkpointer = SqliteSaver(connection)
checkpointer.setup()

graph = build_graph(checkpointer)


class RunRequest(BaseModel):
    application: dict


class ReplayRequest(BaseModel):
    checkpoint_id: str
    state_edit: dict = {}


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/")
def home():
    return {
        "project": "Time Travel Debugging Clinic",
        "description": "Loan screening agent with checkpoint history and replay",
        "endpoints": [
            "/health",
            "/run",
            "/run-all",
            "/threads/{id}/history",
            "/threads/{id}/replay",
        ],
    }


@app.post("/run")
def run_application(request: RunRequest):
    thread_id = str(uuid.uuid4())

    config = {
        "configurable": {
            "thread_id": thread_id
        }
    }

    try:
        result = graph.invoke(
            {
                "application": request.application,
                "findings": [],
            },
            config
        )

        return {
            "thread_id": thread_id,
            "applicant": result["applicant_name"],
            "decision": result["decision"],
            "risk_score": result["risk_score"],
            "findings": result["findings"],
            "rationale": result["rationale"],
        }

    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.get("/run-all")
def run_all():
    results = []

    for application in APPLICATIONS:
        thread_id = str(uuid.uuid4())

        config = {
            "configurable": {
                "thread_id": thread_id
            }
        }

        result = graph.invoke(
            {
                "application": application,
                "findings": [],
            },
            config
        )

        results.append({
            "id": application["id"],
            "name": application["name"],
            "thread_id": thread_id,
            "decision": result["decision"],
            "risk_score": result["risk_score"],
        })

    return {"total": len(results), "results": results}



@app.get("/threads/{thread_id}/history")
def history(thread_id: str):
    config = {
        "configurable": {
            "thread_id": thread_id
        }
    }

    try:
        snapshots = list(graph.get_state_history(config))
        history_items = []

        for i, snapshot in enumerate(snapshots):
            values = snapshot.values or {}
            metadata = snapshot.metadata or {}
            writes = metadata.get("writes") or {}

            # Identify the nodes that produced this checkpoint.
            if isinstance(writes, dict) and writes:
                node = ", ".join(writes.keys())
            elif i + 1 < len(snapshots):
                previous_next = snapshots[i + 1].next
                node = ", ".join(previous_next) if previous_next else "START"
            else:
                node = "START"

            checkpoint_id = snapshot.config[
                "configurable"
            ].get("checkpoint_id")

            history_items.append({
                "checkpoint_id": checkpoint_id,
                "node": node,
                "step": metadata.get("step"),
                "summary": {
                    "applicant": values.get("applicant_name"),
                    "credit_score": values.get("credit_score"),
                    "risk_score": values.get("risk_score"),
                    "decision": values.get("decision"),
                    "findings": values.get("findings", []),
                },
            })

        return {
            "thread_id": thread_id,
            "total_checkpoints": len(history_items),
            "history": history_items,
        }

    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))

    try:
        snapshots = list(graph.get_state_history(config))

        history_items = []

        for snapshot in snapshots:
            metadata = snapshot.metadata or {}
            writes = metadata.get("writes") or {}

            node = (
                next(iter(writes.keys()), None)
                if isinstance(writes, dict)
                else None
            )

            checkpoint_id = snapshot.config[
                "configurable"
            ].get("checkpoint_id")

            values = snapshot.values or {}

            history_items.append({
                "checkpoint_id": checkpoint_id,
                "node": node or "unknown",
                "step": metadata.get("step"),
                "summary": {
                    "applicant": values.get("applicant_name"),
                    "credit_score": values.get("credit_score"),
                    "risk_score": values.get("risk_score"),
                    "decision": values.get("decision"),
                    "findings": values.get("findings", []),
                },
            })

        return {
            "thread_id": thread_id,
            "total_checkpoints": len(history_items),
            "history": history_items,
        }

    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))



@app.post("/threads/{thread_id}/replay")
def replay(thread_id: str, request: ReplayRequest):
    config = {
        "configurable": {
            "thread_id": thread_id,
            "checkpoint_id": request.checkpoint_id,
            "checkpoint_ns": "",
        }
    }

    try:
        snapshot = graph.get_state(config)

        if not snapshot.values:
            raise HTTPException(404, "Checkpoint not found")

        if not snapshot.next:
            raise HTTPException(400, "No remaining nodes")

        next_nodes = list(snapshot.next)

        if "approve" in next_nodes or "review" in next_nodes or "reject" in next_nodes:
            as_node = "aggregate"

        elif "explanation" in next_nodes:
            decision = snapshot.values.get("decision", "")
            as_node = {
                "APPROVED": "approve",
                "MANUAL_REVIEW": "review",
                "REJECTED": "reject",
            }.get(decision)

        elif "aggregate" in next_nodes:
            as_node = "credit_check"

        elif "credit_check" in next_nodes or "affordability_check" in next_nodes:
            as_node = "intake"

        else:
            raise HTTPException(400, "Unknown checkpoint position")

        if not as_node:
            raise HTTPException(400, "Could not identify previous node")

        updated_config = graph.update_state(
            snapshot.config,
            request.state_edit,
            as_node=as_node,
        )

        updated_config["configurable"].setdefault("checkpoint_ns", "")

        result = graph.invoke(None, updated_config)

        return {
            "thread_id": thread_id,
            "replayed_from": request.checkpoint_id,
            "decision": result.get("decision"),
            "risk_score": result.get("risk_score"),
            "findings": result.get("findings"),
            "rationale": result.get("rationale"),
        }

    except HTTPException:
        raise

    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
