import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // Produces a small self-contained build for the Docker image
  output: "standalone",
};

export default nextConfig;
