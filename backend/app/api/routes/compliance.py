# ═══════════════════════════════════════════════════════════
# Dell Compatibility Engine — Compliance & Validation Routes
# ═══════════════════════════════════════════════════════════

from __future__ import annotations

import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.sql_models import (
    Device,
    DeviceState,
    CompatibilityRule,
    Violation,
    SeverityLevel,
)
from app.schemas.schemas import (
    ValidateRequest,
    ValidationResponse,
    ValidationResult,
    ViolationResponse,
    PaginatedResponse,
    CompatibilityRuleResponse,
)

router = APIRouter(tags=["Compliance"])


# ─── Validation ──────────────────────────────────────────

@router.post("/validate", response_model=ValidationResponse)
async def validate_devices(
    request: ValidateRequest,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    """Validate device compliance against compatibility rules."""
    if request.validate_all:
        device_result = await db.execute(select(Device).where(Device.status == "active"))
        devices = device_result.scalars().all()
    elif request.device_ids:
        device_result = await db.execute(
            select(Device).where(Device.id.in_(request.device_ids))
        )
        devices = device_result.scalars().all()
    else:
        raise HTTPException(status_code=400, detail="Provide device_ids or set validate_all=true")

    rules_result = await db.execute(
        select(CompatibilityRule).where(CompatibilityRule.is_active == True)
    )
    rules = rules_result.scalars().all()

    results = []
    total_compliant = 0
    total_non_compliant = 0
    total_warnings = 0

    for device in devices:
        state_result = await db.execute(
            select(DeviceState).where(
                and_(DeviceState.device_id == device.id, DeviceState.is_current == True)
            )
        )
        current_state = state_result.scalar_one_or_none()

        violations = []
        critical_count = 0
        high_count = 0

        if current_state:
            for rule in rules:
                violation = _check_rule(device, current_state, rule)
                if violation:
                    v = Violation(
                        device_id=device.id,
                        rule_id=rule.id,
                        device_state_id=current_state.id,
                        severity=violation["severity"],
                        title=violation["title"],
                        description=violation["description"],
                        current_value=violation.get("current_value"),
                        expected_value=violation.get("expected_value"),
                        affected_components=violation.get("affected_components", []),
                        risk_score=violation.get("risk_score", 0.0),
                    )
                    db.add(v)
                    await db.flush()
                    await db.refresh(v)
                    violations.append(v)

                    if violation["severity"] == "critical":
                        critical_count += 1
                    elif violation["severity"] == "high":
                        high_count += 1

        violation_count = len(violations)
        compliance_score = max(0, 100 - (critical_count * 25 + high_count * 15 + (violation_count - critical_count - high_count) * 5))

        if critical_count > 0:
            comp_status = "non_compliant"
            total_non_compliant += 1
        elif violation_count > 0:
            comp_status = "warning"
            total_warnings += 1
        else:
            comp_status = "compliant"
            total_compliant += 1

        device.compliance_status = comp_status
        device.compliance_score = compliance_score
        device.last_scanned = datetime.now(timezone.utc)

        results.append(ValidationResult(
            device_id=device.id,
            device_model=device.device_model,
            compliance_status=comp_status,
            compliance_score=compliance_score,
            violations_count=violation_count,
            critical_count=critical_count,
            high_count=high_count,
            violations=[ViolationResponse.model_validate(v) for v in violations],
        ))

    return ValidationResponse(
        total_devices=len(devices),
        compliant=total_compliant,
        non_compliant=total_non_compliant,
        warnings=total_warnings,
        results=results,
        validated_at=datetime.now(timezone.utc),
    )


def _check_rule(device: Device, state: DeviceState, rule: CompatibilityRule) -> dict | None:
    """Check a single compatibility rule against a device state."""
    source_matches = False
    if rule.source_type.lower() == "device":
        source_matches = (
            rule.source_component.lower() in device.device_model.lower()
            or rule.source_component.lower() in (device.device_family or "").lower()
        )
    elif rule.source_type.lower() == "bios":
        source_matches = state.bios_version is not None
    elif rule.source_type.lower() == "os":
        source_matches = state.os_name is not None

    if not source_matches:
        return None

    # Check version requirements
    if rule.relationship.value == "requires" and rule.target_version_min:
        current_value = None
        target_type = rule.target_type.lower()

        if target_type == "bios":
            current_value = state.bios_version
        elif target_type == "firmware":
            current_value = state.firmware_version
        elif target_type == "os":
            current_value = state.os_version
        elif target_type == "driver":
            driver_versions = state.driver_versions or {}
            current_value = driver_versions.get(rule.target_component)

        if current_value and rule.target_version_min:
            try:
                from semver import Version
                current_v = Version.parse(current_value.replace("_", "."))
                min_v = Version.parse(rule.target_version_min.replace("_", "."))
                if current_v < min_v:
                    return {
                        "severity": rule.severity.value,
                        "title": f"{rule.target_component} version below minimum requirement",
                        "description": f"{rule.source_component} requires {rule.target_component} >= {rule.target_version_min}, but found {current_value}",
                        "current_value": current_value,
                        "expected_value": f">= {rule.target_version_min}",
                        "affected_components": [
                            {"type": rule.source_type, "name": rule.source_component},
                            {"type": rule.target_type, "name": rule.target_component},
                        ],
                        "risk_score": {"critical": 0.95, "high": 0.75, "medium": 0.5, "low": 0.25, "info": 0.1}.get(rule.severity.value, 0.5),
                    }
            except (ValueError, TypeError):
                pass

    if rule.relationship.value == "conflicts_with":
        return {
            "severity": rule.severity.value,
            "title": f"Conflict detected: {rule.source_component} conflicts with {rule.target_component}",
            "description": f"{rule.source_component} ({rule.source_version}) has a known conflict with {rule.target_component} ({rule.target_version})",
            "current_value": rule.source_version,
            "expected_value": "Resolve conflict",
            "affected_components": [
                {"type": rule.source_type, "name": rule.source_component},
                {"type": rule.target_type, "name": rule.target_component},
            ],
            "risk_score": 0.85,
        }

    return None


# ─── Violations ──────────────────────────────────────────

@router.get("/violations", response_model=PaginatedResponse)
async def list_violations(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    severity: str | None = None,
    status: str | None = None,
    device_id: uuid.UUID | None = None,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    """List violations with filtering."""
    query = select(Violation)
    count_query = select(func.count(Violation.id))

    if severity:
        query = query.where(Violation.severity == severity)
        count_query = count_query.where(Violation.severity == severity)
    if status:
        query = query.where(Violation.status == status)
        count_query = count_query.where(Violation.status == status)
    if device_id:
        query = query.where(Violation.device_id == device_id)
        count_query = count_query.where(Violation.device_id == device_id)

    total = (await db.execute(count_query)).scalar() or 0
    total_pages = (total + page_size - 1) // page_size

    result = await db.execute(
        query.order_by(Violation.detected_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    violations = result.scalars().all()

    return PaginatedResponse(
        items=[ViolationResponse.model_validate(v) for v in violations],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )


@router.get("/violations/{violation_id}", response_model=ViolationResponse)
async def get_violation(
    violation_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    """Get violation details."""
    result = await db.execute(select(Violation).where(Violation.id == violation_id))
    violation = result.scalar_one_or_none()
    if not violation:
        raise HTTPException(status_code=404, detail="Violation not found")
    return violation


# ─── Rules ───────────────────────────────────────────────

@router.get("/rules", response_model=PaginatedResponse)
async def list_rules(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    relationship: str | None = None,
    severity: str | None = None,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    """List compatibility rules."""
    query = select(CompatibilityRule).where(CompatibilityRule.is_active == True)
    count_query = select(func.count(CompatibilityRule.id)).where(CompatibilityRule.is_active == True)

    if relationship:
        query = query.where(CompatibilityRule.relationship == relationship)
        count_query = count_query.where(CompatibilityRule.relationship == relationship)
    if severity:
        query = query.where(CompatibilityRule.severity == severity)
        count_query = count_query.where(CompatibilityRule.severity == severity)

    total = (await db.execute(count_query)).scalar() or 0
    total_pages = (total + page_size - 1) // page_size

    result = await db.execute(
        query.order_by(CompatibilityRule.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    rules = result.scalars().all()

    return PaginatedResponse(
        items=[CompatibilityRuleResponse.model_validate(r) for r in rules],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )
