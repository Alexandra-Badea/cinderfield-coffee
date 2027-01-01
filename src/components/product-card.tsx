import Link from "next/link";
import { BagPhoto } from "./bag-photo";
import { QuickAdd } from "./quick-add";
import { Stars } from "./stars";
import type { Rating } from "@/lib/catalog";
import { formatGBP } from "@/lib/pricing";
import type { Product } from "@/lib/types";

export function ProductCard({ product, rating, priority = false }: { product: Product; rating?: Rating; priority?: boolean }) {
  const low = product.stock > 0 && product.stock <= 8;
  return (
    <article className="group relative flex flex-col">
      <div className="relative aspect-[4/5] overflow-hidden rounded-[2rem] bg-sand/70 transition-shadow duration-300 group-hover:shadow-lift">
          <BagPhoto product={product} sizes="(min-width: 1024px) 25vw, (min-width: 640px) 50vw, 78vw" preload={priority} className="transition-transform duration-700 ease-out group-hover:scale-[1.03]" />
          <Link href={`/coffee/${product.slug}`} prefetch={priority} tabIndex={-1} aria-hidden="true" className="absolute inset-0 z-[1]" />
          <div className="pointer-events-none absolute left-4 top-4 z-[2] flex flex-wrap gap-1.5">
            {product.isNew && <span className="rounded-full bg-ember px-2.5 py-1 text-[0.7rem] font-bold uppercase tracking-wider text-white">New</span>}
            {product.decaf && <span className="rounded-full bg-cream px-2.5 py-1 text-[0.7rem] font-bold uppercase tracking-wider">Decaf</span>}
            {low && <span className="rounded-full bg-cream px-2.5 py-1 text-[0.7rem] font-bold uppercase tracking-wider text-ember">Only {product.stock} left</span>}
            {product.stock < 1 && <span className="rounded-full bg-espresso px-2.5 py-1 text-[0.7rem] font-bold uppercase tracking-wider text-cream">Sold out</span>}
          </div>
          <div className="absolute bottom-4 right-4 z-10">
            <QuickAdd product={product} />
          </div>
      </div>
      <div className="mt-4 flex items-start justify-between gap-3 px-1">
        <div className="min-w-0">
          <p className="text-sm text-muted">{product.origin}</p>
          <h3 className="mt-1 text-xl leading-tight">
            <Link href={`/coffee/${product.slug}`} prefetch={priority} className="hover:text-ember">
              {product.name}
            </Link>
          </h3>
          <p className="mt-1.5 text-sm text-muted">{product.notes.join(" · ")}</p>
          {rating && (
            <p className="mt-2 flex items-center gap-1.5 text-sm text-muted">
              <Stars rating={rating.average} /> <span className="tabular-nums">({rating.count})</span>
            </p>
          )}
        </div>
        <p className="shrink-0 pt-5 font-semibold tabular-nums">
          <span className="text-xs font-normal text-muted">from </span>
          {formatGBP(product.price250)}
        </p>
      </div>
    </article>
  );
}
