// The migration that swaps the old sample reviews for the rewritten ones: it must replace only the old samples,
// leave real reviews alone, and add nothing to a shop that never had the samples.
import { readdirSync, readFileSync } from "node:fs";
import { PGlite } from "@electric-sql/pglite";
import { describe, expect, it } from "vitest";

const dir = new URL("..", import.meta.url);
const files = readdirSync(new URL("migrations/", dir)).sort();
const swap = files.find((f) => f.endsWith("_example_reviews.sql"))!;
const before = files.filter((f) => f < swap);

const oldSamples = [
  ["p-morning-field", "Hannah", 5, "Our everyday coffee now. Lovely in a flat white and still good when I forget it in the cafetière."],
  ["p-decaf", "Sam", 4, "Nobody at work guessed it was decaf."],
] as const;

async function shop() {
  const db = new PGlite();
  await db.exec(`
    create role anon nologin; create role authenticated nologin;
    create schema auth;
    create table auth.users (id uuid primary key default gen_random_uuid(), email text, raw_user_meta_data jsonb default '{}');
    create function auth.uid() returns uuid language sql stable as $$ select nullif(current_setting('request.jwt.claim.sub', true), '')::uuid $$;
  `);
  for (const f of before) await db.exec(readFileSync(new URL(`migrations/${f}`, dir), "utf8"));
  await db.exec(readFileSync(new URL("seed.sql", dir), "utf8"));
  return db;
}

const count = async (db: PGlite, where = "true") => (await db.query<{ n: number }>(`select count(*)::int as n from public.reviews where ${where}`)).rows[0].n;

describe("rewriting the example reviews", () => {
  it("replaces the old samples in a demo store and keeps real reviews", async () => {
    const db = await shop();
    for (const [p, a, r, b] of oldSamples) await db.query("insert into public.reviews (product_id, author_name, rating, body) values ($1, $2, $3, $4)", [p, a, r, b]);
    const uid = (await db.query<{ id: string }>("insert into auth.users (email) values ('real@example.com') returning id")).rows[0].id;
    await db.query("insert into public.reviews (product_id, user_id, author_name, rating, body) values ('p-guji', $1, 'Real Person', 5, 'Bought it twice, great both times.')", [uid]);

    await db.exec(readFileSync(new URL(`migrations/${swap}`, dir), "utf8"));

    expect(await count(db, "body = 'Nobody at work guessed it was decaf.'")).toBe(0);
    expect(await count(db, "author_name = 'Real Person'")).toBe(1);
    expect(await count(db, "user_id is null")).toBe(12);
  });

  it("adds nothing to a shop that never loaded the samples", async () => {
    const db = await shop();
    await db.exec(readFileSync(new URL(`migrations/${swap}`, dir), "utf8"));
    expect(await count(db)).toBe(0);
  });
});
