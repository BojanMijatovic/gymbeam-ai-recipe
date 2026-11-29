import type { NextConfig } from "next";

// A static export that the recipe's FastAPI server serves on one port (docs/15_web_app.md §4).
// No rewrites, redirects or headers: a static export does not support them. In development the UI
// calls the API through NEXT_PUBLIC_API_BASE instead.
const nextConfig: NextConfig = {
  output: "export",
  trailingSlash: true, // /run/ → out/run/index.html, which the API's static mount serves as is
  images: { unoptimized: true }, // run images come from the API, not from Next's optimizer
  turbopack: {
    rules: {
      "*.css": {
        loaders: ["@tailwindcss/turbopack"],
        as: "*.css",
      },
    },
  },
};

export default nextConfig;
