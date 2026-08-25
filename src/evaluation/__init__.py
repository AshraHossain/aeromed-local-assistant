"""
Evaluation layer - benchmarking, testing, and system assessment.

This layer provides abstraction for evaluating AeroMed's performance across
different models and configurations without exposing lower-layer implementations.

Modules:
  - coordinator: EvaluationCoordinator for unified task execution
"""

from src.evaluation.coordinator import EvaluationCoordinator

__all__ = ["EvaluationCoordinator"]
