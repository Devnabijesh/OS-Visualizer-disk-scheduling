import pandas as pd
import matplotlib.pyplot as plt
from collections import deque

# Process data: [Process, Arrival Time, Burst Time]
activity1 = [
    ("P1", 0, 5),
    ("P2", 1, 3),
    ("P3", 2, 4),
    ("P4", 3, 2)
]

activity2 = [
    ("P1", 0, 5),
    ("P2", 1, 4),
    ("P3", 2, 3),
    ("P4", 3, 2)
]


def simulate(processes, quantum, overhead=0):
    remaining = {p: burst for p, arrival, burst in processes}
    arrival = {p: arrival for p, arrival, burst in processes}
    burst = {p: burst for p, arrival, burst in processes}

    ready = deque()
    timeline = []
    first_start = {}
    completion = {}

    time = 0
    i = 0
    previous = None
    switches = 0

    # Add processes that have arrived
    def add_arrivals(now):
        nonlocal i
        while i < len(processes) and processes[i][1] <= now:
            ready.append(processes[i][0])
            i += 1

    while len(completion) < len(processes):
        add_arrivals(time)

        # If no process is ready, CPU stays idle
        if not ready:
            next_arrival = processes[i][1]
            timeline.append(("Idle", time, next_arrival))
            time = next_arrival
            add_arrivals(time)

        current = ready.popleft()

        # Context switch only when changing processes
        if previous is not None and current != previous:
            switches += 1

            if overhead > 0:
                timeline.append(("CS", time, time + overhead))
                time += overhead
                add_arrivals(time)

        # Record first CPU access for response time
        if current not in first_start:
            first_start[current] = time

        # Execute for at most one time quantum
        start = time
        run_time = min(quantum, remaining[current])
        time += run_time
        remaining[current] -= run_time

        timeline.append((current, start, time))

        # Add newly arrived processes before re-queuing
        add_arrivals(time)

        if remaining[current] == 0:
            completion[current] = time
        else:
            ready.append(current)

        previous = current

    rows = []
    for p, a, b in processes:
        ct = completion[p]
        tat = ct - a
        wt = tat - b
        rt = first_start[p] - a

        rows.append({
            "Process": p,
            "Arrival": a,
            "Burst": b,
            "Completion": ct,
            "Turnaround": tat,
            "Waiting": wt,
            "Response": rt
        })

    df = pd.DataFrame(rows)

    total_time = time
    total_burst = sum(b for p, a, b in processes)
    overhead_time = switches * overhead

    # Average waiting and turnaround times
    avg_wait = df["Waiting"].mean()
    avg_tat = df["Turnaround"].mean()

    # CPU efficiency includes idle and overhead time
    efficiency = (
        total_burst / total_time * 100 if total_time else 0
    )

    # Draw the Gantt chart
    fig, ax = plt.subplots(figsize=(12, 2.8))

    for label, start, end in timeline:
        ax.barh(
            0, end - start, left=start,
            height=0.5, edgecolor="black"
        )
        ax.text(
            (start + end) / 2, 0,
            label, ha="center", va="center"
        )

    ax.set_yticks([])
    ax.set_xlabel("Time (ms)")
    ax.set_title(f"Round Robin: Quantum = {quantum} ms")
    ax.set_xlim(0, max(total_time, 1))
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    plt.tight_layout()
    plt.show()

    print("\nProcess performance:")
    print(df.to_string(index=False))
    print(f"\nAverage turnaround time: {avg_tat:.2f} ms")
    print(f"Average waiting time: {avg_wait:.2f} ms")
    print(f"Context switches: {switches}")
    print(f"Total switching overhead: {overhead_time} ms")
    print(f"CPU efficiency: {efficiency:.2f}%")

    return {
        "Quantum": quantum,
        "Avg Turnaround": avg_tat,
        "Avg Waiting": avg_wait,
        "Context Switches": switches,
        "Overhead (ms)": overhead_time,
        "CPU Efficiency (%)": efficiency
    }


# ACTIVITY 1: No switching overhead
print("ACTIVITY 1 — WITHOUT OVERHEAD")
result1_q2 = simulate(activity1, quantum=2)
result1_q3 = simulate(activity1, quantum=3)

print("\nActivity 1 comparison:")
print(pd.DataFrame([result1_q2, result1_q3]).to_string(index=False))


# ACTIVITY 2: 1 ms switching overhead
print("\nACTIVITY 2 — WITH 1 ms OVERHEAD")
result2_q2 = simulate(activity2, quantum=2, overhead=1)
result2_q4 = simulate(activity2, quantum=4, overhead=1)

print("\nActivity 2 comparison:")
print(pd.DataFrame([result2_q2, result2_q4]).to_string(index=False))