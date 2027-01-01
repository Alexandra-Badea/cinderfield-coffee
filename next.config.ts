import type { NextConfig } from "next";
import { publicUrl } from "./src/lib/config";

/** Vercel's own address for the live shop: the back end that Cloudflare passes requests on to */
const VERCEL_HOST = "cinderfield-coffee.vercel.app";

const nextConfig: NextConfig = {
  /* config options here */
  cacheComponents: true,
  partialPrefetching: true,
  // Someone who opens the vercel.app address directly goes to the real one. Requests passed on by the
  // Cloudflare worker carry its header, so they're served. /api stays put: Stripe's webhook posts there and
  // doesn't follow redirects. Temporary (307) for now, so browsers don't remember it while the move settles.
  async redirects() {
    return [
      {
        source: "/:path((?!api/|_next/).*)",
        has: [{ type: "host", value: VERCEL_HOST }],
        missing: [{ type: "header", key: "x-pagesbyalexa-proxy" }],
        destination: `${publicUrl}/:path`,
        permanent: false,
      },
    ];
  },
  images: {
    // only the product photos and the roast-day stills go through the image optimiser
    localPatterns: [
      { pathname: "/photos/**", search: "" },
      { pathname: "/roast-day/**", search: "" },
    ],
    qualities: [75],
  },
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
