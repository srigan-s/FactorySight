export type InspectionStatus = "PASS" | "FAIL" | "REVIEW";

export type Measurements = {
  width_mm: number | null;
  height_mm: number | null;
  hole_count: number;
  rotation_deg: number | null;
  centroid_x: number | null;
  centroid_y: number | null;
};

export type Inspection = {
  id: number;
  timestamp: string;
  status: InspectionStatus;
  confidence: number;
  defects: string[];
  measurements: Measurements;
  cycle_time_sec: number;
  snapshot_path: string;
};

export type Kpis = {
  total_inspections: number;
  pass_count: number;
  fail_count: number;
  review_count: number;
  pass_rate: number;
  defect_rate: number;
  average_cycle_time_sec: number;
  most_common_defect: string;
};

export type Tolerances = {
  expected_width_mm: number;
  expected_height_mm: number;
  width_tolerance_mm: number;
  height_tolerance_mm: number;
  required_hole_count: number;
  max_rotation_deg: number;
  pixel_to_mm: number;
};

export type DemoSample = {
  id: string;
  label: string;
  expected_status: InspectionStatus;
  description: string;
};
