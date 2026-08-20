import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  output: "standalone",
  images: {
    remotePatterns: [
      {
        // MinIO local development
        protocol: "http",
        hostname: "localhost",
        port: "9000",
        pathname: "/classipaws-images/**",
      },
    ],
  },
};

export default nextConfig;
