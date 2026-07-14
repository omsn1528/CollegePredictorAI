import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig(({ mode }) => ({
  plugins: [react()],

  build: {
    outDir: "dist",
    emptyOutDir: true,  // Always wipe dist/ clean before building (prevents stale cache files)
    sourcemap: false,
    // Chunk size warnings threshold — suppress for react + framer-motion bundle
    chunkSizeWarningLimit: 600,
  },

  server: {
    host: true, // expose on 0.0.0.0 so phones on same WiFi can connect
    proxy: {
      // Dev proxy: /api/* → http://localhost:8000/*
      "/api": {
        target: "http://localhost:8000",
        changeOrigin: true,
        rewrite: (path) => path.replace(/^\/api/, ""),
      },
    },
  },
}));