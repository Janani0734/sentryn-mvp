"""
Sentryn Core — Loop Detection Logic

Concept: An agent reports an action. We convert the action into a vector,
compare it to the agent's recent history, and flag it as "stuck in a loop"
if consecutive actions stop meaningfully changing.

This module has zero external dependencies on purpose.
"""

import math
import time


def vectorize(text: str, dims: int = 10) -> list:
    """Turn a string into a deterministic numeric vector."""
    chars = text[:dims]
    vector = [ord(c) / 100.0 for c in chars]
    vector += [0.0] * (dims - len(vector))
    return vector


def distance(vec_a: list, vec_b: list) -> float:
    """Euclidean distance between two vectors."""
    return math.sqrt(sum((a - b) ** 2 for a, b in zip(vec_a, vec_b)))


class AgentHistory:
    def __init__(self, max_length: int = 10):
        self.entries = []
        self.max_length = max_length

    def add(self, vector, timestamp):
        self.entries.append({"vector": vector, "timestamp": timestamp})
        if len(self.entries) > self.max_length:
            self.entries.pop(0)

    def last(self):
        return self.entries[-1] if self.entries else None

    def __len__(self):
        return len(self.entries)


class Verdict:
    PROCEED = "PROCEED"
    BLOCKED = "CIRCUIT_BREAKER_TRIPPED"


VELOCITY_THRESHOLD = 0.05
MIN_HISTORY_FOR_TRIP = 2


def evaluate(agent_id: str, action_text: str, history_store: dict) -> dict:
    now = time.time()
    vec = vectorize(action_text)

    if agent_id not in history_store:
        history_store[agent_id] = AgentHistory()

    history = history_store[agent_id]
    last = history.last()

    if last is None:
        history.add(vec, now)
        return {
            "verdict": Verdict.PROCEED,
            "reason": "first action, no history to compare",
            "velocity": None,
        }

    time_delta = max(0.001, now - last["timestamp"])
    dist = distance(vec, last["vector"])
    velocity = dist / time_delta

    history.add(vec, now)

    if velocity < VELOCITY_THRESHOLD and len(history) > MIN_HISTORY_FOR_TRIP:
        return {
            "verdict": Verdict.BLOCKED,
            "reason": "action barely changed from previous action — possible loop",
            "velocity": round(velocity, 5),
        }

    return {
        "verdict": Verdict.PROCEED,
        "reason": "action shows meaningful change from history",
        "velocity": round(velocity, 5),
    }