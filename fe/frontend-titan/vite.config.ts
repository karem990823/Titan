/// <reference types="vitest/config" />
import { defineConfig, loadEnv } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";

export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), "");

  return {
    plugins: [react(), tailwindcss()],
    server: {
      proxy: {
        "/api": {
          target: env.VITE_API_URL || "http://localhost:8000",
          changeOrigin: true,
        },
      },
    },
    // Pruebas unitarias y de componentes (Vitest). "pnpm test" mide la cobertura siempre.
    test: {
      passWithNoTests: true,
      environment: "jsdom",
      setupFiles: ["./src/test/setup.ts", "./src/test/msw-setup.ts"],
      // Un archivo al azar fallaba de forma intermitente (sin relación de
      // lógica entre sí: validaciones puras, el cliente HTTP, componentes con
      // timers) — típico de una condición de carrera en el pool de workers de
      // Vitest bajo coverage, más probable en máquinas con poca CPU (como los
      // runners de GitHub Actions) que en una máquina de desarrollo. Un solo
      // fork ejecuta los archivos en serie: más lento, pero determinista.
      pool: "forks",
      poolOptions: { forks: { singleFork: true } },
      coverage: {
        provider: "v8",
        include: ["src/**/*.{ts,tsx}"],
        exclude: [
          "src/main.tsx", // arranque: solo monta <App />, no tiene lógica de negocio
          "src/vite-env.d.ts", // declaraciones de tipos: no generan código ejecutable
          "src/types/**", // solo interfaces de TypeScript: no generan código ejecutable
          "src/test/**", // configuración de pruebas: no tiene lógica de negocio
        ],
        // Cobertura real medida al cierre de la semana 8 (2026-11-27), redondeada
        // hacia abajo por métrica. No llega al 80% del plan del bootcamp (ver
        // docs/PRUEBAS/plan-de-pruebas.md) pero el umbral refleja lo que de
        // verdad se alcanzó, sin inflarlo. Desde hoy no puede bajar de esto.
        thresholds: { lines: 20, branches: 20, functions: 18, statements: 20 },
      },
    },
  };
});
