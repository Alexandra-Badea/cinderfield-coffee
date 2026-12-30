-- The example reviews were rewritten (src/data/reviews.ts). A demo store that loaded the old samples gets the
-- new ones instead. Only rows that match an old sample word for word, with no customer behind them, are
-- removed, so real reviews are never touched; a shop that never loaded the samples gets nothing new.

with old_samples (product_id, author_name, body) as (
  values
    ('p-morning-field', 'Hannah', 'Our everyday coffee now. Lovely in a flat white and still good when I forget it in the cafetière.'),
    ('p-morning-field', 'Tom', 'Smooth and sweet. I''d like it a touch stronger for espresso, but as filter it''s spot on.'),
    ('p-morning-field', 'Priya', 'Arrived two days after roasting. You can smell the difference when you open the bag.'),
    ('p-night-shift', 'Marcus', 'Proper heavy espresso. Cuts through oat milk, which most coffees don''t.'),
    ('p-night-shift', 'Ella', 'Big chocolate, a bit of smoke. Exactly what I wanted for my moka pot.'),
    ('p-pink-bourbon', 'Jonah', 'Tastes like grapes, I''m not joking. Brewed as V60 it''s the best coffee I''ve had at home.'),
    ('p-pink-bourbon', 'Sofia', 'Floral and sweet, and the rose really comes through as it cools.'),
    ('p-konga', 'Liam', 'Like jasmine tea. Very delicate, needs a light hand when brewing.'),
    ('p-konga', 'Grace', 'Lovely lemon notes. Too light for me with milk, perfect black.'),
    ('p-guji', 'Noah', 'Blueberry muffin in a cup. My partner who ''doesn''t like fruity coffee'' finished the bag.'),
    ('p-guji', 'Amira', 'Wild as espresso, beautiful as filter. Order before it sells out.'),
    ('p-guji', 'Ben', 'Big jammy fruit. A bit much for every day but a real treat.'),
    ('p-cerrado', 'Chloe', 'Chocolate biscuit is exactly right. My go-to for lattes.'),
    ('p-kirinyaga', 'Oscar', 'Blackcurrant and grapefruit, so juicy. Kenyan coffee at its best.'),
    ('p-huehue', 'Maya', 'Chocolate orange! Works in everything I own: espresso, Aeropress and cafetière.'),
    ('p-huehue', 'Daniel', 'Balanced and sweet. A safe pick for guests who like ''normal'' coffee.'),
    ('p-decaf', 'Ruth', 'I can have coffee after dinner again and it actually tastes of something.'),
    ('p-decaf', 'Sam', 'Nobody at work guessed it was decaf.')
),
removed as (
  delete from public.reviews r
  using old_samples o
  where r.user_id is null and r.product_id = o.product_id and r.author_name = o.author_name and r.body = o.body
  returning r.id
)
insert into public.reviews (product_id, author_name, rating, body, created_at)
select v.product_id, v.author_name, v.rating, v.body, v.created_at::timestamptz
from (
  values
    ('p-pink-bourbon', 'Jonah', 5, 'Honestly tastes like red grapes. V60, 15g to 250g, ground a bit finer than I normally would. Best coffee I''ve made at home.', '2026-12-18'),
    ('p-morning-field', 'Hannah K.', 5, 'Third bag now. It''s what''s in the cafetière most mornings and it copes fine when I leave it brewing too long, which is often.', '2026-12-14'),
    ('p-guji', 'Noah', 5, 'My partner "doesn''t like fruity coffee" and finished the bag before me. Big blueberry, especially on the Aeropress.', '2026-12-08'),
    ('p-night-shift', 'Marcus', 5, 'Finally an espresso that doesn''t vanish in oat milk. I''m pulling 18g in, 40g out, about 28 seconds.', '2026-12-03'),
    ('p-decaf', 'Ruth', 5, 'I can have a cup after dinner again and it actually tastes of something. The box didn''t fit our letterbox though, the neighbour took it in.', '2026-12-01'),
    ('p-morning-field', 'Tom', 4, 'Good in a flat white. Straight through my Gaggia it''s a bit soft for me, so I''ve gone over to Night Shift for espresso.', '2026-11-30'),
    ('p-cerrado', 'Chloe', 5, 'Tastes like chocolate digestives, in a good way. My go-to for lattes now.', '2026-11-23'),
    ('p-pink-bourbon', 'Sofia', 4, 'Lovely and floral once it cools down a bit. £12.50 a bag is a treat price for me though, not an every-week one.', '2026-11-16'),
    ('p-morning-field', 'Priya', 5, 'Ordered on a Wednesday night, came Monday like it said. Stamped roasted Friday and you can smell it the second you cut the bag open.', '2026-11-09'),
    ('p-guji', 'Amira', 4, 'Wild as espresso. Took me four shots to dial in and I wasted a fair bit. As filter it was lovely straight away.', '2026-10-28'),
    ('p-night-shift', 'Ella', 3, 'Tasty but darker than I expected, a bit smoky in the moka pot. Better once I turned the heat down, so maybe that was me.', '2026-10-21'),
    ('p-huehue', 'Daniel', 4, 'A safe pick for guests who like normal coffee. Chocolate orange is fair. Nice, not life-changing.', '2026-10-12')
) as v (product_id, author_name, rating, body, created_at)
where exists (select 1 from removed);
