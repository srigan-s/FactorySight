from __future__ import annotations

from typing import Literal, Optional

from pydantic import BaseModel, Field


InspectionStatus = Literal["PASS", "FAIL", "REVIEW"]


class Measurements(BaseModel):
    width_mm: Optional[float] = None
    height_mm: Optional[float] = None
    hole_count: int = 0
    rotation_deg: Optional[float] = None
    centroid_x: Optional[int] = None
    centroid_y: Optional[int] = None


class InspectionBase(BaseModel):
    timestamp: str
    status: InspectionStatus
    confidence: float = Field(ge=0.0, le=1.0)
    defects: list[str]
    measurements: Measurements
    cycle_time_sec: float = Field(ge=0.0)
    snapshot_path: str


class InspectionCreate(InspectionBase):
    pass


class InspectionResult(InspectionBase):
    id: int


class ToleranceConfig(BaseModel):
    expected_width_mm: float = Field(gt=0)
    expected_height_mm: float = Field(gt=0)
    width_tolerance_mm: float = Field(ge=0)
    height_tolerance_mm: float = Field(ge=0)
    required_hole_count: int = Field(ge=0)
    max_rotation_deg: float = Field(ge=0)
    pixel_to_mm: float = Field(gt=0)


class KPIResponse(BaseModel):
    total_inspections: int
    pass_count: int
    fail_count: int
    review_count: int
    pass_rate: float
    defect_rate: float
    average_cycle_time_sec: float
    most_common_defect: str
