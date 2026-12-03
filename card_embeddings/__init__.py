"""EMB-1 Phase 0: offline, test-only card embedding pipeline."""

from .errors import (
    ArtifactMismatch,
    CardEmbeddingsError,
    GateClosed,
    Phase0Unavailable,
    SimulatedInterruption,
    TestArtifactRejected,
    ValidationError,
)

__all__ = [
    "ArtifactMismatch",
    "CardEmbeddingsError",
    "GateClosed",
    "Phase0Unavailable",
    "SimulatedInterruption",
    "TestArtifactRejected",
    "ValidationError",
]
