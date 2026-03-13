"""
Discrete Event Simulation — Multi-Channel Customer Service Centre
Module: Simulation Techniques
Degree: BSc Computer Science and Digitization

Simulates a service centre with three channels (phone, email, live chat)
under three scenarios: Baseline, Peak Demand, and Improvement.

Requirements: pip install simpy numpy pandas matplotlib
Run on Google Colab: https://colab.research.google.com/drive/1snhbMvXGC-5_6GZSKfj_Aqde24BhlSRo
"""

import simpy
import random
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# ── Configuration ────────────────────────────────────────────

RANDOM_SEED   = 42
SIM_TIME      = 480       # 8-hour shift in minutes
WARMUP        = 30        # Warm-up period (minutes)
REPLICATIONS  = 10        # Number of independent replications

CHANNELS = ["phone", "email", "chat"]

# Mean inter-arrival times (minutes) per channel
INTERARRIVAL_TIME = {
    "phone": 3.0,
    "email": 5.0,
    "chat":  4.0,
}

# Mean service times (minutes) per channel
SERVICE_TIME = {
    "phone": 6.0,
    "email": 8.0,
    "chat":  4.0,
}

# Maximum wait time before abandonment (minutes)
MAX_WAIT = {
    "phone": 5.0,
    "email": 10.0,
    "chat":  3.0,
}

# Agent capacities per scenario
SCENARIOS = {
    "baseline": {
        "phone_agents":   2,
        "digital_agents": 2,
        "omni_agents":    1,
    },
    "peak": {
        "phone_agents":   2,
        "digital_agents": 2,
        "omni_agents":    1,
        "arrival_multiplier": 1.5,   # 50% more arrivals
    },
    "improvement": {
        "phone_agents":   2,
        "digital_agents": 3,         # +1 digital agent
        "omni_agents":    1,
        "arrival_multiplier": 1.5,
    },
}


# ── Service Centre Class ─────────────────────────────────────

class ServiceCentre:
    def __init__(self, env, phone_agents, digital_agents, omni_agents):
        self.env           = env
        self.phone_res     = simpy.Resource(env, capacity=phone_agents)
        self.digital_res   = simpy.Resource(env, capacity=digital_agents)
        self.omni_res      = simpy.Resource(env, capacity=omni_agents)

        self.wait_times    = []
        self.system_times  = []
        self.served        = 0
        self.abandoned     = 0

    def request_agent(self, channel):
        """Return the appropriate resource for a given channel."""
        if channel == "phone":
            return self.phone_res.request()
        else:
            return self.digital_res.request()

    def handle_customer(self, channel, arrival_multiplier=1.0):
        """Process a single customer request."""
        arrival_time = self.env.now

        req = self.request_agent(channel)
        result = yield req | self.env.timeout(MAX_WAIT[channel])

        if req in result:
            # Customer is served
            wait = self.env.now - arrival_time
            if self.env.now >= WARMUP:
                self.wait_times.append(wait)

            service_duration = random.expovariate(1.0 / SERVICE_TIME[channel])
            yield self.env.timeout(service_duration)

            if self.env.now >= WARMUP:
                self.system_times.append(wait + service_duration)
                self.served += 1

            self.request_agent(channel).cancel = req
        else:
            # Customer abandons
            req.cancel()
            if self.env.now >= WARMUP:
                self.abandoned += 1


# ── Arrival Generator ─────────────────────────────────────────

def arrival_generator(env, centre, channel, rate):
    """
    Generates arriving customers for a given channel
    using an exponential inter-arrival distribution.
    """
    while True:
        yield env.timeout(random.expovariate(rate))
        env.process(centre.handle_customer(channel))


# ── Run Single Replication ────────────────────────────────────

def run_replication(scenario_name, seed):
    random.seed(seed)
    np.random.seed(seed)

    scenario = SCENARIOS[scenario_name]
    multiplier = scenario.get("arrival_multiplier", 1.0)

    env = simpy.Environment()
    centre = ServiceCentre(
        env,
        phone_agents   = scenario["phone_agents"],
        digital_agents = scenario["digital_agents"],
        omni_agents    = scenario["omni_agents"],
    )

    for channel in CHANNELS:
        base_rate = 1.0 / INTERARRIVAL_TIME[channel]
        env.process(arrival_generator(env, centre, channel, base_rate * multiplier))

    env.run(until=SIM_TIME)

    total = centre.served + centre.abandoned
    abandonment_rate = (centre.abandoned / total * 100) if total > 0 else 0

    return {
        "avg_wait":    np.mean(centre.wait_times)    if centre.wait_times    else 0,
        "p95_wait":    np.percentile(centre.wait_times, 95) if centre.wait_times else 0,
        "avg_system":  np.mean(centre.system_times)  if centre.system_times  else 0,
        "abandonment": abandonment_rate,
    }


# ── Run All Scenarios ─────────────────────────────────────────

def run_all_scenarios():
    results = {}

    for scenario_name in SCENARIOS:
        rep_results = [
            run_replication(scenario_name, seed=RANDOM_SEED + i)
            for i in range(REPLICATIONS)
        ]
        results[scenario_name] = {
            "avg_wait":    np.mean([r["avg_wait"]    for r in rep_results]),
            "p95_wait":    np.mean([r["p95_wait"]    for r in rep_results]),
            "avg_system":  np.mean([r["avg_system"]  for r in rep_results]),
            "abandonment": np.mean([r["abandonment"] for r in rep_results]),
        }

    return results


# ── Results Table ─────────────────────────────────────────────

def print_results(results):
    df = pd.DataFrame(results).T.round(2)
    df.index.name = "Scenario"
    df.columns = [
        "Avg Wait (min)",
        "95th Pct Wait (min)",
        "Avg System Time (min)",
        "Abandonment Rate (%)"
    ]
    print("\nTable 1: KPI Summary Across Scenarios")
    print(df.to_string())
    df.to_csv("kpis_summary.csv")
    print("\nSaved to kpis_summary.csv")
    return df


# ── Visualizations ────────────────────────────────────────────

def plot_results(results):
    scenarios    = list(results.keys())
    avg_waits    = [results[s]["avg_wait"]    for s in scenarios]
    abandon_rates = [results[s]["abandonment"] for s in scenarios]

    fig, axes = plt.subplots(1, 2, figsize=(12, 5))

    # Figure 1: Average Waiting Time
    axes[0].bar(scenarios, avg_waits, color="#2E86AB", alpha=0.85)
    axes[0].set_title("Figure 1: Average Waiting Time by Scenario")
    axes[0].set_xlabel("Scenario")
    axes[0].set_ylabel("Minutes")
    for i, v in enumerate(avg_waits):
        axes[0].text(i, v + 0.05, f"{v:.2f}", ha="center", fontsize=10)

    # Figure 2: Abandonment Rate
    axes[1].bar(scenarios, abandon_rates, color="#E84855", alpha=0.85)
    axes[1].set_title("Figure 2: Abandonment Rate by Scenario")
    axes[1].set_xlabel("Scenario")
    axes[1].set_ylabel("Rate (%)")
    for i, v in enumerate(abandon_rates):
        axes[1].text(i, v + 0.5, f"{v:.1f}%", ha="center", fontsize=10)

    plt.tight_layout()
    plt.savefig("scenario_comparison.png", dpi=150)
    plt.show()
    print("Saved to scenario_comparison.png")


# ── Main ──────────────────────────────────────────────────────

if __name__ == "__main__":
    print("Running DES — Multi-Channel Service Centre Simulation")
    print(f"Replications: {REPLICATIONS} | Sim time: {SIM_TIME} min | Warmup: {WARMUP} min\n")

    results = run_all_scenarios()
    df      = print_results(results)
    plot_results(results)
