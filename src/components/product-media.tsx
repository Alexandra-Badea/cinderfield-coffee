"use client";

import { useState } from "react";
import { Box, Camera } from "lucide-react";
import { BagPhoto } from "./bag-photo";
import { Bag3D, useCan3D } from "./three-d";
import { bagPhoto } from "@/lib/photos";
import type { BagProduct } from "./three/bag";

/**
 * The big picture on a coffee's page: its photo first, with the 3D bag one tap away for anyone who wants to
 * turn it. The 3D scene only loads when asked for. Coffees without a photo go straight to the 3D bag.
 */
export function ProductMedia({ product }: { product: BagProduct }) {
  const can3D = useCan3D();
  const [view, setView] = useState<"photo" | "3d">("photo");
  if (!bagPhoto(product.slug)) return <Bag3D product={product} />;
  const tab = (on: boolean) => `inline-flex items-center gap-1.5 rounded-full px-3 py-1.5 transition ${on ? "bg-cream text-espresso" : "text-cream/85 hover:text-white"}`;
  return (
    <div className="relative h-full w-full">
      {view === "photo" ? (
        <BagPhoto product={product} sizes="(min-width: 1024px) 50vw, 100vw" preload alt={`${product.name}, a 250g bag on an oak table, with a few roasted beans`} />
      ) : (
        <Bag3D product={product} />
      )}
      {can3D && (
        <div role="group" aria-label="Picture" className="absolute right-4 top-4 z-10 flex rounded-full bg-espresso/70 p-1 text-xs font-semibold backdrop-blur">
          <button type="button" aria-pressed={view === "photo"} onClick={() => setView("photo")} className={tab(view === "photo")}>
            <Camera className="h-3.5 w-3.5" aria-hidden="true" /> Photo
          </button>
          <button type="button" aria-pressed={view === "3d"} onClick={() => setView("3d")} className={tab(view === "3d")}>
            <Box className="h-3.5 w-3.5" aria-hidden="true" /> Turn it in 3D
          </button>
        </div>
      )}
    </div>
  );
}
