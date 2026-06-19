from typing import Dict, Any
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from app.services.validation_service import validation_service
from app.services.simulation_service import simulation_service
from app.services.remediation_service import remediation_service
from app.core.security import get_current_user

router = APIRouter(prefix="/engine", tags=["Intelligence Engine"])

class ValidateRequest(BaseModel):
    device_state: Dict[str, Any]

class SimulateRequest(BaseModel):
    current_state: Dict[str, Any]
    target_state: Dict[str, Any]

class RemediateRequest(BaseModel):
    current_state: Dict[str, Any]
    target_state: Dict[str, Any]
    rca_context: str

@router.post("/validate")
async def validate_state(
    req: ValidateRequest,
    current_user: dict = Depends(get_current_user),
):
    """Validate device state and return compliance and RCA."""
    result = await validation_service.validate_device(req.device_state)
    return result

@router.post("/simulate")
async def simulate_upgrade(
    req: SimulateRequest,
    current_user: dict = Depends(get_current_user),
):
    """Simulate upgrade impact."""
    result = await simulation_service.run_simulation(req.current_state, req.target_state)
    return result

@router.post("/remediate")
async def generate_remediation(
    req: RemediateRequest,
    current_user: dict = Depends(get_current_user),
):
    """Generate remediation plan."""
    result = await remediation_service.generate_remediation_plan(req.current_state, req.target_state, req.rca_context)
    return result
