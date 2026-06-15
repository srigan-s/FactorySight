import { DemoSample, Inspection, Kpis, Tolerances } from "../types/inspection";

const API_BASE = import.meta.env.VITE_API_BASE ?? `http://${window.location.hostname}:8000`;

type FrameResponse = {
  frame: string;
  inspection: Inspection;
  running: boolean;
};

export async function getKpis(): Promise<Kpis> {
  return getJson<Kpis>("/kpis");
}

export async function getInspections(options: { status?: string; limit?: number } = {}): Promise<Inspection[]> {
  const params = new URLSearchParams();
  if (options.status) {
    params.set("status", options.status);
  }
  if (options.limit) {
    params.set("limit", options.limit.toString());
  }
  const suffix = params.toString() ? `?${params.toString()}` : "";
  return getJson<Inspection[]>(`/inspections${suffix}`);
}

export async function startWebcam(): Promise<void> {
  await getJson("/webcam/start");
}

export async function stopWebcam(): Promise<void> {
  await getJson("/webcam/stop");
}

export async function getFrame(options: { log?: boolean } = {}): Promise<FrameResponse> {
  const suffix = options.log ? "?log=true" : "";
  return getJson<FrameResponse>(`/webcam/frame${suffix}`);
}

export async function inspectImage(file: File): Promise<FrameResponse> {
  const body = new FormData();
  body.append("file", file);
  const response = await fetch(`${API_BASE}/inspect/image`, {
    method: "POST",
    body,
  });
  if (!response.ok) {
    throw new Error(`Request failed: ${response.status}`);
  }
  const data = (await response.json()) as Omit<FrameResponse, "running">;
  return { ...data, running: false };
}

export async function getDemoSamples(): Promise<DemoSample[]> {
  return getJson<DemoSample[]>("/demo/samples");
}

export async function inspectDemoSample(sampleId: string): Promise<FrameResponse> {
  return postJson<FrameResponse>(`/demo/samples/${sampleId}/inspect`);
}

export async function getTolerances(): Promise<Tolerances> {
  return getJson<Tolerances>("/config/tolerances");
}

export async function saveTolerances(values: Tolerances): Promise<Tolerances> {
  const response = await fetch(`${API_BASE}/config/tolerances`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(values),
  });
  if (!response.ok) {
    throw new Error(`Request failed: ${response.status}`);
  }
  return response.json() as Promise<Tolerances>;
}

async function getJson<T>(path: string): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`);
  if (!response.ok) {
    throw new Error(await errorMessage(response));
  }
  return response.json() as Promise<T>;
}

async function postJson<T>(path: string): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, { method: "POST" });
  if (!response.ok) {
    throw new Error(await errorMessage(response));
  }
  return response.json() as Promise<T>;
}

async function errorMessage(response: Response): Promise<string> {
  try {
    const data = (await response.json()) as { detail?: string };
    return data.detail ?? `Request failed: ${response.status}`;
  } catch {
    return `Request failed: ${response.status}`;
  }
}
