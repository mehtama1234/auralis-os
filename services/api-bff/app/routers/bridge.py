"""Product 04: Auralis Bridge (Multilingual & Accent-Fairness)."""

from __future__ import annotations

from auralis_schemas import BridgeCurationRequest, BridgeCurationResponse
from fastapi import APIRouter, Depends

from ..container import ServiceContainer, get_container

router = APIRouter(tags=["bridge"])


@router.post("/api/v1/bridge/curation-audit", response_model=BridgeCurationResponse)
def bridge_curation_audit(
    req: BridgeCurationRequest,
    container: ServiceContainer = Depends(get_container),
) -> BridgeCurationResponse:
    return container.bridge.curation_audit(req)
