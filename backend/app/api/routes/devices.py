# ═══════════════════════════════════════════════════════════
# Dell Compatibility Engine — Device Routes
# ═══════════════════════════════════════════════════════════

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, func, and_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.sql_models import Device, DeviceState, DeviceStatus, ComplianceStatus
from app.schemas.schemas import (
    DeviceCreate,
    DeviceUpdate,
    DeviceResponse,
    DeviceStateCreate,
    DeviceStateResponse,
    PaginatedResponse,
)

router = APIRouter(prefix="/devices", tags=["Devices"])


@router.get("", response_model=PaginatedResponse)
async def list_devices(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: str | None = None,
    compliance: str | None = None,
    family: str | None = None,
    search: str | None = None,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    """List devices with filtering and pagination."""
    query = select(Device)
    count_query = select(func.count(Device.id))

    if status:
        query = query.where(Device.status == status)
        count_query = count_query.where(Device.status == status)
    if compliance:
        query = query.where(Device.compliance_status == compliance)
        count_query = count_query.where(Device.compliance_status == compliance)
    if family:
        query = query.where(Device.device_family == family)
        count_query = count_query.where(Device.device_family == family)
    if search:
        search_filter = f"%{search}%"
        search_condition = (
            Device.device_model.ilike(search_filter)
            | Device.hostname.ilike(search_filter)
            | Device.asset_tag.ilike(search_filter)
        )
        query = query.where(search_condition)
        count_query = count_query.where(search_condition)

    total = (await db.execute(count_query)).scalar() or 0
    total_pages = (total + page_size - 1) // page_size

    query = query.order_by(Device.created_at.desc())
    query = query.offset((page - 1) * page_size).limit(page_size)

    result = await db.execute(query)
    devices = result.scalars().all()

    return PaginatedResponse(
        items=[DeviceResponse.model_validate(d) for d in devices],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )


@router.get("/{device_id}", response_model=DeviceResponse)
async def get_device(
    device_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    """Get a single device by ID."""
    result = await db.execute(select(Device).where(Device.id == device_id))
    device = result.scalar_one_or_none()
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    return device


@router.post("", response_model=DeviceResponse, status_code=status.HTTP_201_CREATED)
async def create_device(
    request: DeviceCreate,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    """Create a new device."""
    device = Device(
        asset_tag=request.asset_tag,
        hostname=request.hostname,
        device_model=request.device_model,
        device_family=request.device_family,
        manufacturer=request.manufacturer,
        serial_number=request.serial_number,
        location=request.location,
        department=request.department,
        owner=request.owner,
        tags=request.tags,
        metadata_=request.metadata,
    )
    db.add(device)
    await db.flush()
    await db.refresh(device)
    return device


@router.put("/{device_id}", response_model=DeviceResponse)
async def update_device(
    device_id: UUID,
    request: DeviceUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    """Update a device."""
    result = await db.execute(select(Device).where(Device.id == device_id))
    device = result.scalar_one_or_none()
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")

    update_data = request.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(device, field, value)

    await db.flush()
    await db.refresh(device)
    return device


@router.delete("/{device_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_device(
    device_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    """Delete a device."""
    result = await db.execute(select(Device).where(Device.id == device_id))
    device = result.scalar_one_or_none()
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    await db.delete(device)


@router.get("/{device_id}/state", response_model=DeviceStateResponse)
async def get_device_state(
    device_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    """Get the current state of a device."""
    result = await db.execute(
        select(DeviceState).where(
            and_(DeviceState.device_id == device_id, DeviceState.is_current == True)
        )
    )
    state = result.scalar_one_or_none()
    if not state:
        raise HTTPException(status_code=404, detail="No current state found for device")
    return state


@router.post("/{device_id}/state", response_model=DeviceStateResponse, status_code=status.HTTP_201_CREATED)
async def create_device_state(
    device_id: UUID,
    request: DeviceStateCreate,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    """Create a new device state snapshot (marks previous as non-current)."""
    device_result = await db.execute(select(Device).where(Device.id == device_id))
    device = device_result.scalar_one_or_none()
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")

    # Mark existing states as non-current
    existing_states = await db.execute(
        select(DeviceState).where(
            and_(DeviceState.device_id == device_id, DeviceState.is_current == True)
        )
    )
    for existing in existing_states.scalars().all():
        existing.is_current = False

    state = DeviceState(
        device_id=device_id,
        bios_version=request.bios_version,
        bios_vendor=request.bios_vendor,
        firmware_version=request.firmware_version,
        os_name=request.os_name,
        os_version=request.os_version,
        os_build=request.os_build,
        driver_versions=request.driver_versions,
        installed_patches=request.installed_patches,
        installed_applications=request.installed_applications,
        hardware_config=request.hardware_config,
        security_config=request.security_config,
        is_current=True,
    )
    db.add(state)
    await db.flush()
    await db.refresh(state)
    return state


@router.get("/{device_id}/states", response_model=list[DeviceStateResponse])
async def list_device_states(
    device_id: UUID,
    limit: int = Query(10, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    """List historical device states."""
    result = await db.execute(
        select(DeviceState)
        .where(DeviceState.device_id == device_id)
        .order_by(DeviceState.captured_at.desc())
        .limit(limit)
    )
    return result.scalars().all()
