import { reactive } from "vue";

const DESKTOP_BACKEND_ORIGIN = import.meta.env.VITE_BACKEND_ORIGIN || "http://127.0.0.1:8020";
const HEALTH_ENDPOINT = `${DESKTOP_BACKEND_ORIGIN}/api/v1/health`;
const BOOT_HEALTH_MAX_ATTEMPTS = 45;

export interface SystemEngineRepairReport {
  ready: boolean;
  restarted: boolean;
  port_occupied: boolean;
  port_owner_pid?: number | null;
  message: string;
  log_path: string;
}

let fetchPatched = false;
let bootPromise: Promise<void> | null = null;

export const desktopShellState = reactive({
  isDesktop: typeof window !== "undefined" && Boolean(window.__TAURI__),
  booting: false,
  ready: typeof window === "undefined" || !window.__TAURI__,
  backendOnline: typeof window === "undefined" || !window.__TAURI__,
  statusMessage: "",
  startupError: "",
  repairing: false,
  lastRepairReport: null as SystemEngineRepairReport | null,
});

export function installDesktopFetchProxy(): void {
  if (!desktopShellState.isDesktop || fetchPatched) return;
  const nativeFetch = window.fetch.bind(window);
  window.fetch = ((input: RequestInfo | URL, init?: RequestInit) => {
    if (typeof input === "string" && input.startsWith("/api")) {
      return nativeFetch(`${DESKTOP_BACKEND_ORIGIN}${input}`, init);
    }
    return nativeFetch(input, init);
  }) as typeof window.fetch;
  fetchPatched = true;
}

export async function bootstrapDesktopRuntime(): Promise<void> {
  installDesktopFetchProxy();
  if (!desktopShellState.isDesktop || desktopShellState.ready) return;
  if (bootPromise) return bootPromise;

  bootPromise = (async () => {
    desktopShellState.booting = true;
    desktopShellState.statusMessage = "正在启动本地客户线索服务...";
    desktopShellState.startupError = "";
    try {
      if (!(await pingBackendHealth())) {
        const invoke = getTauriInvoke();
        if (!invoke) throw new Error("桌面外壳未就绪，无法启动本地服务");
        await invoke<boolean>("ensure_backend_started");
      }
      await waitForBackendHealth();
      desktopShellState.ready = true;
      desktopShellState.backendOnline = true;
      desktopShellState.statusMessage = "本地服务已就绪";
    } catch (error) {
      desktopShellState.ready = false;
      desktopShellState.backendOnline = false;
      desktopShellState.startupError = error instanceof Error ? error.message : "本地服务启动失败";
      throw error;
    } finally {
      desktopShellState.booting = false;
      bootPromise = null;
    }
  })();
  return bootPromise;
}

export async function disposeDesktopRuntime(): Promise<void> {
  bootPromise = null;
}

export async function repairSystemEngine(): Promise<SystemEngineRepairReport> {
  const invoke = getTauriInvoke();
  if (!invoke) throw new Error("桌面外壳未就绪，无法执行修复");
  desktopShellState.repairing = true;
  try {
    const report = await invoke<SystemEngineRepairReport>("repair_system_engine");
    desktopShellState.lastRepairReport = report;
    desktopShellState.ready = report.ready;
    desktopShellState.backendOnline = report.ready;
    desktopShellState.startupError = report.ready ? "" : report.message;
    desktopShellState.statusMessage = report.message;
    return report;
  } finally {
    desktopShellState.repairing = false;
  }
}

function getTauriInvoke(): (<T = unknown>(command: string, args?: Record<string, unknown>) => Promise<T>) | null {
  const tauri = window.__TAURI__;
  return tauri?.invoke ?? tauri?.core?.invoke ?? null;
}

async function pingBackendHealth(): Promise<boolean> {
  try {
    const response = await fetch(HEALTH_ENDPOINT);
    return response.ok;
  } catch {
    return false;
  }
}

async function waitForBackendHealth(): Promise<void> {
  for (let attempt = 0; attempt < BOOT_HEALTH_MAX_ATTEMPTS; attempt += 1) {
    if (await pingBackendHealth()) return;
    await new Promise((resolve) => window.setTimeout(resolve, 1000));
  }
  throw new Error("本地服务在预期时间内没有准备完成");
}
