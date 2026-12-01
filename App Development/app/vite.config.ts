/// <reference types="vitest" />
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  server: {
    host: "0.0.0.0",
    // The preview proxy serves this app from a different origin, so the dev
    // server must not reject it.
    allowedHosts: true,
  },
  preview: { host: "0.0.0.0", allowedHosts: true },
  test: {
    environment: "jsdom",
    globals: true,
    setupFiles: ["./src/test/setup.ts"],
    css: false,
  },
});
