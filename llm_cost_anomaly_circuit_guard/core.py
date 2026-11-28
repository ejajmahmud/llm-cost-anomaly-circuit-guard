"""Real-time EWMA + Z-score spend-velocity anomaly detector and circuit breaker."""
import math
import time
from dataclasses import dataclass
from typing import List, Optional, Tuple


@dataclass
class SpendCheckResult:
    allowed: bool
    circuit_open: bool
    z_score: float
    window_spend_cents: float
    reason: str


class CostAnomalyCircuitGuard:
    """Trips an OPEN circuit breaker when agent token spend spikes anomalously or breaches window caps."""

    def __init__(
        self,
        alpha: float = 0.25,
        z_threshold: float = 3.5,
        hard_window_cap_cents: float = 1000.0,
        window_seconds: float = 60.0,
        min_samples: int = 5,
    ):
        self.alpha = alpha
        self.z_threshold = z_threshold
        self.hard_window_cap_cents = hard_window_cap_cents
        self.window_seconds = window_seconds
        self.min_samples = min_samples
        self.ewma_mean = 0.0
        self.ewma_var = 0.0
        self.samples = 0
        self.circuit_open = False
        self._window_events: List[Tuple[float, float]] = []

    def reset(self) -> None:
        self.circuit_open = False

    def record_spend(self, cost_cents: float, now: Optional[float] = None) -> SpendCheckResult:
        if cost_cents < 0:
            raise ValueError("cost_cents must be non-negative")
        current = time.time() if now is None else now
        cutoff = current - self.window_seconds
        self._window_events = [(ts, c) for ts, c in self._window_events if ts >= cutoff]

        if self.circuit_open:
            win_sum = sum(c for _, c in self._window_events)
            return SpendCheckResult(False, True, 0.0, round(win_sum, 4), "Circuit breaker already OPEN")

        z_score = 0.0
        if self.samples >= self.min_samples:
            std = math.sqrt(max(1e-9, self.ewma_var))
            z_score = (cost_cents - self.ewma_mean) / std

        self._window_events.append((current, cost_cents))
        win_sum = sum(c for _, c in self._window_events)

        if win_sum > self.hard_window_cap_cents:
            self.circuit_open = True
            return SpendCheckResult(False, True, round(z_score, 3), round(win_sum, 4), "Hard window spend cap exceeded")

        if self.samples >= self.min_samples and z_score > self.z_threshold and cost_cents > self.ewma_mean * 2.0:
            self.circuit_open = True
            return SpendCheckResult(False, True, round(z_score, 3), round(win_sum, 4), f"Spend spike anomaly z={z_score:.2f}")

        if self.samples == 0:
            self.ewma_mean = cost_cents
            self.ewma_var = 0.0
        else:
            diff = cost_cents - self.ewma_mean
            self.ewma_mean = self.ewma_mean + self.alpha * diff
            self.ewma_var = (1.0 - self.alpha) * (self.ewma_var + self.alpha * (diff ** 2))
        self.samples += 1

        return SpendCheckResult(True, False, round(z_score, 3), round(win_sum, 4), "Within normal spend envelope")
