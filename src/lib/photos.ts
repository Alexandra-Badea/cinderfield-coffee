import photographed from "@/data/bag-photos.json";

/*
 * Product photos live in public/photos/bags, one per coffee, all shot with the same set and light
 * (scripts/photos renders them). A coffee without one keeps its drawn bag, so adding a coffee never
 * leaves a gap while its photo is made.
 */

const slugs = new Set<string>(photographed);

export function bagPhoto(slug: string): string | null {
  return slugs.has(slug) ? `/photos/bags/${slug}.jpg` : null;
}
