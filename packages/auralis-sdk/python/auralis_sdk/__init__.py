"""Zero-dependency Python client SDK for the Auralis OS Platform API."""

from .client import AuralisApiError, AuralisClient, TransportResponse

__all__ = [
    "AuralisApiError",
    "AuralisClient",
    "TransportResponse",
]
