import random
import time
import heapq
from collections import deque

#System Configuration

SIMULATION_STEPS = 200
EVENT_SIZE_BYTES = 300       #Assumed metadata size
BANDWIDTH_PROFILES = {       # 5G performance values 
    "high": 10_000_000,      # 10 Mbps
    "medium": 2_000_000,     # 2 Mbps
    "low": 500_000,          # 0.5 Mbps
    "offline": 0
}

# Generation of an event and its type 
def generate_event(step):
    classifications = ["hostile", "unknown", "friendly", "noise"]
    classification = random.choice(classifications)
    confidence = round(random.uniform(0.3, 0.99), 2)

    return {                                          #'Labels' the event and assigns variables to said event
        "timestamp": step,
        "frequency": random.randint(100, 6000),       # MHz
        "classification": classification,
        "confidence": confidence,
        "signal_power": round(random.uniform(-90, -30), 1),
        "duration": round(random.uniform(0.01, 2.0), 3)
    }

# Which events are prioritised over others

def assign_priority(event):
    if event["classification"] == "hostile":
        return 1
    elif event["classification"] == "unknown":
        return 2
    elif event["classification"] == "friendly":
        return 3
    else:
        return 4

# How the confidence threshold varies dependning on bandwidth

def get_confidence_threshold(bandwidth):
    if bandwidth >= 5_000_000:
        return 0.5
    elif bandwidth >= 1_000_000:
        return 0.7
    else:
        return 0.85

# Simulation using the above info

def run_simulation():
    queue = []
    local_buffer = deque()
    transmitted = 0
    dropped = 0

    for step in range(SIMULATION_STEPS):

        # Simulate changing network conditions
        bandwidth_mode = random.choice(list(BANDWIDTH_PROFILES.keys()))
        bandwidth = BANDWIDTH_PROFILES[bandwidth_mode]

        threshold = get_confidence_threshold(bandwidth)

        event = generate_event(step)

        # Filter by confidence
        if event["confidence"] >= threshold:
            priority = assign_priority(event)
            heapq.heappush(queue, (priority, event))
        else:
            dropped += 1

        # Transmission phase
        if bandwidth > 0:
            max_events = bandwidth // (EVENT_SIZE_BYTES * 8)
            sent_this_step = 0

            while queue and sent_this_step < max_events:
                priority, event = heapq.heappop(queue)
                transmitted += 1
                sent_this_step += 1
        else:
            # Store locally if offline
            if queue:
                local_buffer.extend(queue)
                queue.clear()

    print("Simulation Results:")
    print(f"Transmitted Events: {transmitted}")
    print(f"Disregarded Events (Low Confidence): {dropped}")
    print(f"Buffered During Offline: {len(local_buffer)}")

if __name__ == "__main__":
    run_simulation()
