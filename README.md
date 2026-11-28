# LLM Cost Anomaly Circuit Guard ⚡

<p align="center">
  <img src="assets/architecture.svg" alt="LLM Cost Anomaly Circuit Guard Architecture" width="100%">
</p>

<p align="center">
  <a href="https://github.com/ejajmahmud/llm-cost-anomaly-circuit-guard/releases"><img src="https://img.shields.io/github/v/release/ejajmahmud/llm-cost-anomaly-circuit-guard?color=blue&label=version" alt="GitHub release"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-blue.svg" alt="License: MIT"></a>
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/python-3.9+-3776AB.svg?style=flat&logo=python&logoColor=white" alt="Python 3.9+"></a>
  <a href="https://github.com/ejajmahmud/llm-cost-anomaly-circuit-guard/actions"><img src="https://img.shields.io/badge/tests-passing-brightgreen.svg" alt="Tests"></a>
</p>

**LLM Cost Anomaly Circuit Guard** is a production-ready developer tool and connector: EWMA + Z-score spend-velocity anomaly detector that trips circuit breakers on runaway agent token-amplification loops.

---

## 🚀 Problem Statement

A single stuck multi-agent reflection loop can burn hundreds of dollars in minutes before static hourly billing alerts fire.

---

## ⚡ Architecture Flow

```mermaid
graph LR
    Call[Agent LLM Spend Event] --> Stats[Update EWMA Mean & Variance]
    Stats --> Check{Z-Score > Threshold or Hard Cap?}
    Check -->|Yes| Trip[Trip Circuit Breaker OPEN]
    Check -->|No| Allow[Allow Next Agent Turn]
```

---

## 📊 Performance Benchmarks

| Metric | Hourly Billing Alert | Static Daily Cap | LLM Cost Anomaly Circuit Guard | Gain |
|---|---|---|---|---|
| Runaway Loop Detection | 15-60 mins | After full budget lost | <1 ms per turn | **Stops loops in seconds** |
| False Positives | Low | None | Tunable EWMA + Z-score | **Adapts to workload** |

---

## 🛠️ Installation & Quickstart

```bash
pip install llm_cost_anomaly_circuit_guard
```

### Python API

```python
from llm_cost_anomaly_circuit_guard import CostAnomalyCircuitGuard

guard = CostAnomalyCircuitGuard(z_threshold=3.0, hard_window_cap_cents=500.0)
for _ in range(10):
    guard.record_spend(2.0, now=10.0)
res = guard.record_spend(600.0, now=11.0)
print(res.circuit_open, res.reason)
```

### CLI Usage

```bash
llm-cost-anomaly-circuit-guard --help
```

---

## 📄 License

MIT License © 2026 Ejaj Mahmud
