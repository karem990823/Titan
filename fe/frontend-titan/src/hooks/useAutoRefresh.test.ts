import { renderHook } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { useAutoRefresh } from "./useAutoRefresh";

describe("useAutoRefresh", () => {
  beforeEach(() => {
    vi.useFakeTimers();
  });

  afterEach(() => {
    vi.useRealTimers();
  });

  it("llama al callback cada intervalMs", () => {
    const callback = vi.fn();
    renderHook(() => useAutoRefresh(callback, 1000));

    expect(callback).not.toHaveBeenCalled();

    vi.advanceTimersByTime(1000);
    expect(callback).toHaveBeenCalledTimes(1);

    vi.advanceTimersByTime(2000);
    expect(callback).toHaveBeenCalledTimes(3);
  });

  it("usa siempre la versión más reciente del callback, no la de cuando se montó", () => {
    const primero = vi.fn();
    const segundo = vi.fn();
    const { rerender } = renderHook(({ cb }) => useAutoRefresh(cb, 1000), {
      initialProps: { cb: primero },
    });

    rerender({ cb: segundo });
    vi.advanceTimersByTime(1000);

    expect(primero).not.toHaveBeenCalled();
    expect(segundo).toHaveBeenCalledTimes(1);
  });

  it("llama al callback cuando la pestaña vuelve a estar visible", () => {
    const callback = vi.fn();
    renderHook(() => useAutoRefresh(callback, 1000));

    Object.defineProperty(document, "visibilityState", { value: "visible", configurable: true });
    document.dispatchEvent(new Event("visibilitychange"));

    expect(callback).toHaveBeenCalledTimes(1);
  });

  it("no llama al callback si el evento de visibilidad dispara estando oculta (mutación: la comparación === \"visible\")", () => {
    const callback = vi.fn();
    renderHook(() => useAutoRefresh(callback, 1000));

    Object.defineProperty(document, "visibilityState", { value: "hidden", configurable: true });
    document.dispatchEvent(new Event("visibilitychange"));

    expect(callback).not.toHaveBeenCalled();
  });

  it("limpia el intervalo y el listener al desmontarse", () => {
    const callback = vi.fn();
    const { unmount } = renderHook(() => useAutoRefresh(callback, 1000));

    unmount();
    vi.advanceTimersByTime(5000);
    Object.defineProperty(document, "visibilityState", { value: "visible", configurable: true });
    document.dispatchEvent(new Event("visibilitychange"));

    expect(callback).not.toHaveBeenCalled();
  });
});
