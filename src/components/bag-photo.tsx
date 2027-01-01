import Image from "next/image";
import { BagArt } from "./bag-art";
import { bagPhoto } from "@/lib/photos";
import type { Product } from "@/lib/types";

type Photographed = Pick<Product, "slug" | "name" | "origin" | "roastLevel" | "art" | "decaf">;

/**
 * The coffee's product photo, filling its (positioned, sized) parent. `crop="bag"` zooms in on the bag
 * for small thumbnails. Without a photo, the drawn bag stands in, centred.
 */
export function BagPhoto({
  product,
  sizes,
  crop = "full",
  alt = "",
  preload = false,
  className = "",
}: {
  product: Photographed;
  sizes: string;
  crop?: "full" | "bag";
  alt?: string;
  preload?: boolean;
  className?: string;
}) {
  const src = bagPhoto(product.slug);
  if (!src) {
    return (
      <span className={`absolute inset-0 flex items-center justify-center bg-sand/70 ${crop === "bag" ? "p-1" : "px-8 pb-5 pt-9"}`}>
        <BagArt product={product} className="h-full max-h-full w-auto" />
      </span>
    );
  }
  return (
    <Image
      src={src}
      alt={alt}
      fill
      sizes={sizes}
      preload={preload}
      className={`object-cover ${crop === "bag" ? "origin-[50%_48%] scale-[1.55] object-[50%_48%]" : "object-[50%_45%]"} ${className}`}
    />
  );
}
