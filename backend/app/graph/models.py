from enum import Enum
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional

class NodeType(str, Enum):
    DEVICE = "Device"
    BIOS = "BIOS"
    FIRMWARE = "Firmware"
    DRIVER = "Driver"
    OS = "OperatingSystem"
    APP = "Application"
    PATCH = "Patch"
    DOCUMENT = "Document"

class RelType(str, Enum):
    COMPATIBLE_WITH = "COMPATIBLE_WITH"
    REQUIRES = "REQUIRES"
    DEPENDS_ON = "DEPENDS_ON"
    SUPPORTED_BY = "SUPPORTED_BY"
    CONFLICTS_WITH = "CONFLICTS_WITH"
    SUPERSEDES = "SUPERSEDES"

class GraphNode(BaseModel):
    id: str
    labels: List[NodeType]
    properties: Dict[str, Any]

class GraphRelationship(BaseModel):
    id: str
    source_id: str
    target_id: str
    type: RelType
    properties: Dict[str, Any]

class ConflictResult(BaseModel):
    severity: str
    risk_score: float
    affected_components: List[str]
    description: str

class PathResult(BaseModel):
    start_node: str
    end_node: str
    path: List[Dict[str, Any]]
