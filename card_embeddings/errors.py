"""Typed failures used by the offline Phase 0 pipeline."""


class CardEmbeddingsError(Exception):
    """Base class for pipeline failures."""


class ValidationError(CardEmbeddingsError):
    """An input, answer-key row, or artefact failed validation."""


class ArtifactMismatch(ValidationError):
    """A cache shard is incomplete or does not match its expected binding."""


class TestArtifactRejected(CardEmbeddingsError):
    """A production entry point was handed a test-only artefact."""


class GateClosed(CardEmbeddingsError):
    """A review or confirmation gate is not open."""


class SimulatedInterruption(CardEmbeddingsError):
    """The test-only interruption hook stopped a run between shard commits."""


class Phase0Unavailable(CardEmbeddingsError):
    """A Phase 1+ action was requested while only Phase 0 is implemented."""
