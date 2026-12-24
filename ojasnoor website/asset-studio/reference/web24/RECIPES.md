# web24: product page imagery recipes (24 Dec 2026)

What this is: 124 gallery images from 22 skincare brands, pulled from their public Shopify `products.json`. Files are in `reference/web24/<brand>/`, named `<CAT>-<poolId>-<slug>.<ext>` (P = product creative, B = benefit tile, I = ingredient tile, T = texture). `manifest.json` has the source URL and product handle for every file.

d'you (dyou.co) is left out on purpose, because the coordinator is covering it. These are the same genre from other brands.

Contact sheets (labelled with pool id, brand and slug):
- `_sheets/product-creative.jpg` (68), `_sheets/benefits-tiles.jpg` (16), `_sheets/ingredient-tiles.jpg` (24), `_sheets/texture.jpg` (16)
- `_sheets/_detail-*.jpg`: the same images, 12 per sheet at a larger size, for reading the details.

Brands: Sunday Riley, Glow Recipe, Summer Fridays, Byoma, Krave, Peach & Lily, Haruharu Wonder, Tatcha, Live Tinted, Ranavat, Mauli, Juicy Chemistry, Inde Wild, Foxtale, Dot & Key, Plum, Glossier, Rhode, Versed, Cocokind, Bubble and The Derma Co.

**OjasNoor constraints for every recipe** (from `DIRECTION-21Dec.md`):
- The bottle is a real photo or an exact composite, with hue and chroma within ΔE ≤ 4 of the studio shot. The label is real pixels.
- 30 mL means the bottle is about 9–10 cm tall, so props must be at true scale.
- Aura texture is an opaque, pale-golden, silky lotion. Bloom texture is a yellow, glossier fluid that flows and beads.
- Botanicals are limited to the client's list. Aura: aloe, turmeric root. Bloom: edelweiss (once only, accurate, labelled), centella. Either: viola, green tea, licorice root.
- **No saffron, Shatavari, Tulasi or Njavara.** The Ranavat and Juicy Chemistry saffron tiles below are there for *layout technique only*.
- Copy comes only from the site's templates. Never invent percentages; keep the `[X]` placeholders.

Every pose below ("falling", "tilted 30°") is built the same way: shoot or cut out the real bottle, rotate it in 2D, then relight it and add a contact or cast shadow that matches the scene's light direction. A floating bottle needs a soft, offset shadow on the background. Never ask a generator to draw the bottle.

---

## A. Product creative

### 1. Tumbling into a splash (`glowrecipe/P-1052-splash-tumble-bottles.jpg`)
- **Camera:** eye level, 50–85 mm look, a slight low angle.
- **Pose:** the bottle falls cap-up at about 15° off vertical, frozen mid-plunge into a tiered stack of three coupe/champagne glasses. Liquid crowns up around it and droplets hang in the air.
- **Props:** three pressed-glass coupes stacked as a pyramid. Liquid tinted the product colour.
- **Background:** pale grey seamless, so all the colour comes from the liquid.
- **Light:** a big soft key from the left plus a backlight. The backlight makes the splash glow and rim-lights the glass.
- **Why it works:** motion with a frozen splash says "hydration" without any copy, and the product sits at the centre of the action.
- **OjasNoor:** Bloom falling into a kansa or brass bowl of indigo-tinted water. Aura falling into milky, pale-gold water in a stone bowl.

### 2. Dropper lifted, colour flying (`glowrecipe/P-1032-dropper-lifted-tilted.jpg`, `P-1026-watermelon-dropper-drip.jpg`)
- **Camera:** straight on.
- **Pose:** the bottle tilts about 30° to the right, floating with no surface. The applicator floats about 1 bottle-height above the open neck on the same axis, with a bead of product hanging from its tip.
- **Props:** in 1026, a whole watermelon (the ingredient) sits behind and to the left, out of focus.
- **Background:** a soft gradient, pink in 1026 and grey in 1032.
- **Light:** soft and frontal, with a gentle drop shadow under the bottle.
- **Why it works:** "cap off" shows the dispenser and the texture in one frame, and the separated parts read as playful.
- **OjasNoor:** the pump head lifted off on the bottle's axis, with a bead of Aura lotion hanging from the pump nozzle.

### 3. Two hero bottles sitting on a giant ingredient (`glowrecipe/P-1060-two-bottles-on-watermelon.jpg`)
- **Camera:** eye level.
- **Pose:** three bottles step down diagonally from top right to bottom left. One leans about 20° on a huge cut watermelon wedge in the bottom-right corner, and the others float.
- **Props:** one oversized ingredient, cropped by the frame edge.
- **Background:** a pink-lilac gradient.
- **Light:** soft frontal light with pastel shadows.
- **Why it works:** the ingredient is so big it becomes part of the set, and the diagonal gives the frame energy.
- **OjasNoor:** Aura and Bloom together, leaning on a huge split aloe leaf (with gel visible) or a large licorice root.

### 4. Scattered "dropped on the table" overhead (`sundayriley/P-1327-scattered-bottles-pink.jpg`, `P-1345-scattered-bottles-yellow-jelly.jpg`)
- **Camera:** 1327 is a 45° high angle. 1345 is a flat 90° overhead.
- **Pose:** 4–6 bottles are lying, tipped and standing at mixed angles. One is open with its dropper lying beside it, and a few drops of product are puddled on the surface.
- **Props:** product puddles, smears and coin-sized drops (teal jelly on yellow in 1345).
- **Background:** one saturated colour (salmon-pink, lemon yellow).
- **Light:** a hard key from the upper left gives each bottle a crisp shadow pointing the same way.
- **Why it works:** it feels like a real moment, the product used and spilled, and the colour field makes it pop in a feed.
- **OjasNoor:** 4 Aura and Bloom bottles on a sandstone-coloured field, with two lying down, one pump off and a pale-gold bead puddled.

### 5. Floating bottle, hard sun on a flat colour (`sundayriley/P-1359-floating-tilt-yellow.jpg`, `P-1360-floating-tilt-lilac.jpg`, `P-1347-lime-hard-shadow.jpg`)
- **Camera:** overhead or straight on.
- **Pose:** a single bottle, either rotated about 25–35° and floating (1359/1360) or standing (1347).
- **Props:** none.
- **Background:** a solid saturated or pastel field (yellow, lilac, lime).
- **Light:** one hard point source at upper left. In 1359 the cast shadow falls down and to the right, offset by about 0.5 bottle-width, which is what makes it "float".
- **Why it works:** it is the cheapest creative frame there is. The colour and the shadow do all the work.
- **OjasNoor:** Bloom on a deep indigo field, and Aura on a warm turmeric/ochre field. Use a shadow offset to float the bottle.

### 6. Bottle beside an unexpected object (`sundayriley/P-1369-bottle-with-popsicle.jpg`)
- **Camera:** eye level, tight crop.
- **Pose:** the bottle stands upright with a bitten orange creamsicle leaning on it at about 10°. A small drip of lotion runs over the pump.
- **Props:** one food object that matches the product colour.
- **Background:** pale blue-grey, cool against warm.
- **Light:** a soft key from the left with a short contact shadow.
- **Why it works:** a colour rhyme between the product and a familiar object tells you what the texture is like.
- **OjasNoor:** Aura next to a kulfi stick or a small brass cup of warm milk, with a drip on the pump.

### 7. Product nested in sliced ingredient halves (`sundayriley/P-1370-jar-in-grapefruit-halves.jpg`, `summerfridays/P-505-guava-drip.jpg`, `P-1717-guava-halves-pink.jpg`)
- **Camera:** overhead (1370) or straight on (505/1717).
- **Pose:** the product lies among cut fruit halves that fill the whole frame edge to edge (1370). In 505, two guava halves are stacked with honey dripping between them.
- **Props:** citrus wheels, cut guava, a white blossom, a honey drip. 505 has pill-shaped outlined tags ("Guava Nectar") that point to the scent notes.
- **Background:** the fruit is the background.
- **Light:** bright and soft, with wet highlights on the fruit.
- **Why it works:** abundant, fresh, edible colour. The outlined tags label ingredients without any clutter.
- **OjasNoor:** Bloom lying on a bed of centella leaves. Aura with a split fresh turmeric root and an aloe slice. Add pill tags with the real ingredient names.

### 8. Bottle in water: ripples or immersion (`sundayriley/P-1377-bottle-in-pink-ripple-water.jpg`, `P-1361-bottles-in-water-splash.jpg`, `summerfridays/P-536-bottle-in-water-glass.jpg`, `peachandlily/P-1402-blue-water-hard-shadow.jpg`)
- **Camera:** 1377 is overhead; 536 and 1361 are eye level.
- **Pose:** 1377: the bottle lies on a shallow tinted water surface with caustic ripples. 536: the bottle is dropped into a tumbler of water at 45°, with bubbles clinging to it. 1402: the bottle is tilted 40° over blue water caustics.
- **Props:** clear water, sometimes tinted the brand colour.
- **Background:** the water itself, or pale grey.
- **Light:** hard sun to get caustic patterns. The caustics fall on the bottle too, which is what sells the composite.
- **Why it works:** it signals "water-light texture" literally.
- **OjasNoor:** this fits the "Aqueous Ayurveda" positioning perfectly. Bloom lying in indigo water with moonlight caustics, and Aura in warm water with sun caustics through jaali.

### 9. Egg-cup or teacup balance (`kravebeauty/P-800-balanced-egg-cup.png`, `P-803-egg-balanced-on-bottle.jpg`)
- **Camera:** eye level.
- **Pose:** 800: the bottle stands in an egg cup on stacked saucers, with a spoon at the base. 803: a real egg balances on the bottle's cap.
- **Props:** domestic ceramics.
- **Background:** flat sky blue.
- **Light:** soft and even, with clean contact shadows.
- **Why it works:** an impossible balance stops the scroll, and it is witty without any copy.
- **OjasNoor:** the bottle balanced in a brass diya or on a stack of three river stones, or a small kansa bowl balanced on the cap.

### 10. Pile or stack of bottles at angles (`kravebeauty/P-802-bottle-pile.jpg`, `P-811-stacked-tilted.jpg`, `cocokind/P-1559-stacked-tilted-teal.jpg`, `rhodeskin/P-463-stacked-tubes.jpg`, `glossier/P-629-stacked-balance-red.png`)
- **Camera:** eye level.
- **Pose:** bottles lie horizontally on top of each other. Some are offset by 5–15° and one stands upright beside them (802/1559). Rhode stacks four identical tubes, each one rotated a few degrees, like a cairn.
- **Props:** none. 629 stacks three different-colour products balanced on a glossy red slab.
- **Background:** a deep teal or charcoal gradient (802/1559), or white (463).
- **Light:** a soft key with rim light that separates each bottle.
- **Why it works:** it reads as abundance and shows the "range" while staying strictly about the product.
- **OjasNoor:** a 4-bottle cairn that alternates Aura ivory and Bloom blue, each one rotated 4–8°, on a stone slab.

### 11. Falling bottles, many in the air (`summerfridays/P-1696-falling-bottles-dark.jpg`, `P-1693-tumbling-diagonal.jpg`, `livetinted/P-1514-tumbling-key-ingredients.jpg`, `byoma/P-574-tumbling-bottles-purple.jpg`)
- **Camera:** straight on.
- **Pose:** 3–6 bottles at random rotations (20–70°) fill the frame, and several are cropped by the edges. In 1693 they line up along a diagonal and step down from top right.
- **Background:** tone-on-tone, the same family as the bottle (chocolate on cocoa, orange on peach, purple on lilac).
- **Light:** soft and directional, with no ground shadow because there is no floor.
- **Why it works:** pure motion, and the monochrome makes it look art-directed rather than busy. 1514 puts type over it, which works as a hero or ingredient tile.
- **OjasNoor:** Bloom bottles tumbling on a powder-blue-to-indigo field, and Aura on an ivory-to-sand field.

### 12. Two products, hard sun, product oozing over the top (`summerfridays/P-534-two-bottles-hard-shadow.jpg`)
- **Camera:** eye level.
- **Pose:** two bottles stand side by side and slightly overlap. Each one has its own texture oozing out over the neck and down the shoulder.
- **Background:** a warm brown, tone-on-tone with the bottles.
- **Light:** hard sun from the left, giving a long shadow and glossy speculars on the drips.
- **Why it works:** two products in one frame, each with its own texture, makes the comparison instant.
- **OjasNoor:** the exact AM/PM pair shot. Aura's pale-gold lotion over the ivory bottle and Bloom's yellow fluid over the blue, both in one hard light.

### 13. Product tilted, its contents pouring out (`summerfridays/P-521-tilted-drip-blue.jpg`, `livetinted/P-1516-orange-cap-drip.jpg`, `indewild/T-1243-smear-ribbon.jpg`)
- **Camera:** close and tight. Part of the bottle is cropped off the frame.
- **Pose:** 521: the bottle comes in from the top-left corner at 45°, neck down, with a long drip falling from the opening. 1516: the bottle is horizontal with a drop forming, and a "kiss" peak of product sits on the floor below it. 1243: the cap floats off and the product pours in a zigzag ribbon down the frame.
- **Background:** flat colour (dusty blue, orange, sand).
- **Light:** soft, with a gloss highlight along the drip.
- **Why it works:** the "fallen or tipped" energy the client loves, and it shows the texture's flow.
- **OjasNoor:** Bloom tipped with its yellow fluid falling in a thin ribbon. Aura tipped with the lotion forming a soft peak below.

### 14. Jar stack, lid off and leaning (`summerfridays/P-545-jar-stack-tilt.jpg`, `peachandlily/P-1387-stacked-jars.jpg`, `tatcha/P-992-exploded-levitating-jar.jpg`)
- **Camera:** eye level.
- **Pose:** 545: a closed jar balances diagonally on an open jar, and the lid leans against them. 992: an "exploded" view, with the lid, inner pot and base floating in a vertical line with even gaps.
- **Background:** a grey-white gradient.
- **Light:** a soft key with a soft drop shadow under each floating part.
- **Why it works:** the exploded view shows the structure and feels premium.
- **OjasNoor:** an exploded bottle with the pump head, collar and bottle floating on one axis and a bead of serum at the nozzle.

### 15. Raw sunlight still life with true shadows (`maulirituals/P-721-hard-sun-trio.jpg`, `haruharuwonder/P-853-pears-hard-light.jpg`, `P-1759-bottle-on-stone-shadow.jpg`)
- **Camera:** a 30° high angle (721) or eye level (853/1759).
- **Pose:** 721: three bottles in a staggered row, each casting a long amber glass shadow. 853: the bottle leans at 25° against a dark sculptural form, with two real pears placed around it. 1759: one bottle on two stacked travertine slabs, its shadow thrown big onto the wall.
- **Background:** blue-grey wall with a light slash (721), cream (853), warm white (1759).
- **Light:** hard, low sun from the side. The glass throws coloured caustic shadows.
- **Why it works:** the light *is* the creative. The frame is calm and premium, which matches the OjasNoor voice.
- **OjasNoor:** this is the "default product-forward" direction already in the spec. Stack sandstone slabs, throw a jaali shadow, and lean the bottle against a stone.

### 16. Product in liquid or glassware (`haruharuwonder/P-1736-bottle-in-champagne-glass.jpg`)
- **Camera:** eye level, white background.
- **Pose:** the bottle dives diagonally into a coupe of pale liquid, and a drip falls from the glass stem.
- **Why it works:** it has an elegant "cocktail" feel, and the clear liquid echoes the essence texture.
- **OjasNoor:** Bloom diving into a cut-glass or kansa bowl of water, or Aura into milk in a brass katori.

### 17. Petal or ingredient splash with type on the left (`haruharuwonder/P-831-rose-petal-splash.jpg`, `maulirituals/P-777-rose-petals-splash.jpg`)
- **Camera:** eye level.
- **Pose:** 831: the tube flies diagonally from bottom left to top right, wrapped in a clear gel splash with rose petals suspended in it. 777: a jar stands in a shallow water splash with petals scattered around and a reflection below.
- **Type:** the headline is stacked in caps in the top-left third. The 4 benefits sit below it in an icon-and-word list (line icons in circles).
- **Why it works:** a hero shot and a benefit tile in one frame.
- **OjasNoor:** Bloom inside a clear-water splash with viola petals suspended in it (viola is on the list).

### 18. Product with flowers and fruit bursting behind it (`indewild/P-1249-flowers-oranges-burst.jpg`, `glossier/P-642-orange-still-life.jpg`)
- **Camera:** straight on.
- **Pose:** the bottle stands centred and upright. Behind it, a radial burst of real botanicals (leaves, lotus, citrus half, berries) fans out like a halo. A small smear of the formula is at its foot.
- **Background:** warm sand.
- **Light:** soft and frontal, flat-lay style but upright.
- **Why it works:** it is vibrant and still keeps the bottle as the clear centre. This is the "ingredients piled around" look the client likes.
- **OjasNoor:** Aura in front of a halo of aloe spears, turmeric root and green tea sprigs. Bloom with centella and viola.

### 19. Ingredient pour into the product (`foxtale/P-277-pour-into-cream.jpg`, `plumgoodness/P-389-jelly-drip.jpg`, `summerfridays/P-537-honey-drip-neck.jpg`)
- **Camera:** tight macro.
- **Pose:** a thick stream of product pours from the top of the frame into an open jar (389) or onto the bottle's threaded neck (537), coiling as it lands.
- **Background:** a deep same-hue gradient (burgundy in 389) or warm cream (537).
- **Light:** backlit, so the liquid glows.
- **Why it works:** it is sensory and colour-saturated, and it shows the viscosity.
- **OjasNoor:** Bloom's yellow fluid falling onto the open pump collar, backlit and glowing.

---

## B. Benefit tiles

### 20. Callout lines around a tilted, cap-popped bottle (Byoma: `byoma/B-566`, `B-592`, `B-596`, `B-619`)
- **Layout (4:5 or 1:1):** "KEY BENEFITS" is set in 2 stacked lines, top left, in caps, about 9% of the canvas height, in an accent colour that contrasts with the field. The bottle sits in the centre, tilted 15–25° with its cap floating off at top right.
- **Benefits:** 6 benefits spread around the bottle (3 on each side). Each one is 2–3 lines of small caps in the same accent colour. A thin 1 px **elbow line** (horizontal, then vertical, ending in a tick) runs from each text block toward the bottle.
- **Background:** one flat pastel (sky, pink, lilac, lemon) and nothing else.
- **Why it works:** it reads instantly, product first, and looks like one system across the range.
- **OjasNoor:** Aura on warm ivory/sand with the text in deep turmeric. Bloom on powder blue with the text in indigo. The benefits are the site's copy and the `[X]` placeholders.

### 21. Benefit ring around the dispensing product (`summerfridays/B-509-benefits-ring-cream-neck.jpg`)
- **Camera:** macro of the bottle's neck, with product piping out of the opening as a soft-serve swirl.
- **Layout:** a thin circle line sits around the swirl with 4 dots at 10, 2, 4 and 8 o'clock. A two-line benefit sits at each dot in a light serif. "Key Benefits" is centred at the top.
- **Background:** tone-on-tone with the bottle colour.
- **Why it works:** it is quiet and premium, and the texture is the hero.
- **OjasNoor:** the Aura pump with a curl of lotion, on ivory. It fits the brand voice better than loud colour.

### 22. Smear with labelled callouts (`byoma/B-603-smear-callouts.jpg`, `glowrecipe/B-1062-two-smears-callouts.jpg`)
- **Layout:** one large diagonal smear of the formula fills about 60% of the canvas. 5–6 ingredient or benefit labels sit around it with thin leader lines (603). In 1062 the two products each have a matching smear, and the benefits are right-aligned in a stacked list (bold name in caps, then a light description).
- **Background:** saturated pink.
- **OjasNoor:** the Aura lotion and the Bloom fluid swiped side by side, showing that the two textures differ, with the AM/PM labels.

### 23. Dark editorial callouts (`ranavat/B-669-dropper-callouts.jpg`, `B-699-dropper-drip-benefits.jpg`)
- **Layout:** the bottle sits in the centre on a charcoal gradient, with the cap and applicator lifted and dripping. 3–4 ingredient or benefit callouts are joined to it by **dotted curved lines**. There is a small caps eyebrow at the top. The ingredient name is in small caps and the description in light grey sentence case.
- **699** puts the same type over a close-up of a face with a drop falling.
- **Why it works:** it looks like luxury Ayurveda and gives a calm hierarchy.
- **OjasNoor:** best suited to Bloom (night). Replace the face with a hands shot or stone.

### 24. Product plus oversized ingredient, with a colourful pill list (`dotandkey/B-330-strawberry-benefits.jpg`, `B-314-benefits-vibrant.jpg`)
- **Layout:** a script and bold headline across the top ("Pink outside, powerful inside!"). The bottle is centred among real ingredient pieces. 4 benefits sit around it, each with a coloured **pill label** (white text on the accent) and a 2-line description below.
- **Background:** a vivid gradient.
- **Why it works:** it is high energy for Indian ad traffic on mobile.
- **OjasNoor:** use sparingly, and turn the saturation down to the brand palette.

### 25. Stats or result rows over texture (`haruharuwonder/B-850-stats-bars.jpg`)
- **Layout:** a full-bleed cream swirl as the background. 4 rows each have the metric name on the left and a big "+19.98%" on the right with a translucent up or down arrow. There is a small italic title at the top and fine print at the bottom.
- **OjasNoor:** only once the client sends clinical figures. Until then, keep `[X]` placeholders and never invent numbers.

---

## C. Ingredient tiles

### 26. Radial ingredient diagram around a single hero (`maulirituals/I-769-radial-botanicals.jpg`, `juicychemistry/I-1276-saffron-rose-radial.jpg`, `I-1287-turmeric-radial.jpg`, `indewild/I-1253-ayurvedic-superherbs-radial.jpg`)
- **Layout:** in 769 there is a pile of the formula's raw powder in the centre. Six small round ingredient photos (about 6% of the width) sit at the ends of right-angle connector lines. Each has the ingredient name in caps and a 2–3 line benefit. The italic serif title is in burgundy at the top.
- **1253:** the jar floats tilted in the centre. Real cut-out botanicals (a daisy, a **centella** sprig, a **licorice root** stick) poke out from behind it. Bold caps labels sit at 5 points.
- **Background:** warm off-white or sand.
- **Why it works:** it feels authentically Ayurvedic and is easy to scan.
- **OjasNoor:** 1253 is the closest template. Bloom with centella and licorice, Aura with aloe and turmeric root. **No saffron** (ignore that part of 1276).

### 27. Ingredient still life with labels and leader lines (`haruharuwonder/I-826-ingredient-still-life.jpg`, `I-838-…-2`, `I-854-…-3`, `I-884-ingredient-labelled-ring.jpg`)
- **Layout:** the bottle stands upright in the centre. The raw ingredients are physically **piled in a crescent around its base**: grains, seeds, roots, leaves, and a gel splash for an active. Each one has an italic serif name, a thin leader line and a one-line benefit in grey.
- **Background:** pale greige, cream or sage.
- **Light:** soft top light with real contact shadows. The ingredients overlap the bottle's base, which is what grounds it.
- **Why it works:** it is the best "ingredients piled around" tile in the set, and accurate rather than clip art.
- **OjasNoor:** Aura with aloe leaf, turmeric root, licorice root and a pale-gold lotion splash. Bloom with centella, green tea and a yellow fluid bead.

### 28. Ingredient field with text over it (`ranavat/I-665-saffron-field-text.jpg`, `juicychemistry/I-1272-black-seed-field.jpg`, `glowrecipe/I-1072-watermelon-macro-tile.jpg`)
- **Layout:** one ingredient fills the entire frame as a texture (threads, seeds, fruit flesh with juice bubbles). Light type sits over it: an eyebrow in caps, a big serif or sans name, and 3 short benefit lines down the middle with fine dotted connectors.
- **Why it works:** it has strong colour and tells one story.
- **OjasNoor:** a field of crushed green tea leaves, centella leaves, or sliced turmeric root, with Instrument Sans on top. (665's technique, without the saffron.)

### 29. Botanical editorial on white (`tatcha/I-973-botanical-editorial.jpg`, `I-983-rose-editorial.jpg`, `I-995-cut-fruit-still-life.jpg`)
- **Layout:** lab glassware (cylinders, beakers) and fresh botanicals sit on a near-white sweep. Small caps labels with an italic sub-line sit in the corners and point to each element. There is no product, or only a tiny one.
- **Why it works:** it signals "clinically dosed botanicals", which is OjasNoor's positioning exactly.
- **OjasNoor:** a beaker of water with a centella sprig, a petri dish of licorice powder, and a viola flower, with the labels taken from the site copy.

### 30. Ingredient spotlight on bold colour (`sundayriley/I-1331-ingredient-spotlight-orange.jpg`, `I-1356-key-ingredients-oranges.jpg`, `livetinted/I-1547-oranges-coffee-flatlay.jpg`)
- **Layout:** the headline in a strong mixed style ("*Ingredient* SPOTLIGHT") at the top. A huge cut citrus with a juice drip bleeds off the right edge, and a list of "+" bullets runs on the left. In 1356 the formula smear, capsules and ingredients are scattered on a peach gradient behind the copy.
- **OjasNoor:** "Ingredient spotlight: Licorice root" with a split root bleeding off the edge on a warm ochre field.

### 31. Ingredient grid (`maulirituals/I-723-botanical-grid.jpg`)
- **Layout:** a 3×2 grid of square ingredient photos on black, each with a name and a 2-line benefit below it. A small eyebrow and an italic serif title sit at the top.
- **OjasNoor:** a quick, accurate way to show 6 real botanicals. Use real macro photos only.

### 32. Floating ingredient circles beside the bottle (`livetinted/I-1530-floating-ingredients.jpg`, `foxtale/I-275-hero-ingredients-textures.jpg`, `peachandlily/I-1397-raw-powders-lilac.jpg`)
- **Layout:** the bottle fills the right 40% and is cropped. The left column has 3 stacked rows, each with a circular ingredient macro (sunflower, a water drop, a gel bead) and a label in caps with a short description. 275 swaps the photos for texture blobs (butter, gel, bubbles), one per active. 1397 puts raw powders, leaves and pods on a lilac acrylic disc around the bottle.

---

## D. Texture

### 33. Sculpted swoosh on seamless (`summerfridays/T-511`, `T-514`, `T-539`; `sundayriley/T-1380`)
- **Camera:** overhead or 30°.
- **Pose:** one thick, curved spatula swoosh with a raised ridge and a soft cast shadow. 539 shows two textures side by side.
- **Background:** off-white or the product's own colour.
- **Light:** a low raking light from one side, so the ridges catch highlights.
- **OjasNoor:** Aura lotion swoosh against Bloom fluid swoosh in one frame. That shows the two textures differ, which the spec requires.

### 34. Shade or texture stack (`foxtale/T-309-shade-swatch-stack.jpg`, `versedskin/T-1111-swatch-stack.jpg`)
- Overlapping horizontal swatches are stacked vertically, each labelled in caps. It is useful as a format for an AM-to-PM "ritual" tile with 2 swatches and labels.

### 35. Drip and pour (`versedskin/T-1116-thick-drip.jpg`, `summerfridays/T-1702-honey-drip.jpg`, `sundayriley/T-1353-leaf-shaped-drip.jpg`)
- A thick stream drips from the top edge with a bulb at the bottom (1116), or a glassy stream from a dropper (1702). 1353 shapes the product into a leaf, with the dropper resting on it.
- **OjasNoor:** the Bloom fluid in a falling ribbon, backlit.

### 36. Texture with a product on top or a tool (`sundayriley/T-1366-smears-behind-bottle.jpg`, `haruharuwonder/T-1765-spatula-smear-red.jpg`, `T-870-cream-macro.jpg`, `tatcha/T-961-oil-drops.jpg`, `hellobubble/T-1092-coral-gel.jpg`, `livetinted/T-1546-starburst-smears.jpg`)
- 1366: the bottle lies flat on top of a big cream smear on pink, overhead.
- 1765: a metal spatula drags the cream on deep burgundy, with bold caps copy at the bottom right.
- 961: oil puddles and beads on a terracotta surface.
- 1546: four identical starburst smears in a row, each pointing to a benefit with a leader line. That is a benefit tile made from texture alone.

---

## What separates these from flat, clip-art composites

1. **The light is one physical event.** Every object, including the bottle, the props, the drips and the shadows, shares one key light direction and hardness. A hard sun gives every object a crisp shadow pointing the same way (1327, 721). Composites look fake when the bottle is lit soft-frontal and the scene is lit hard-side. Relight the cut-out to the scene, and put caustics or a jaali pattern *on* the bottle as well as behind it.
2. **Contact and occlusion.** Objects touch, overlap and press into each other. Ingredients pile *over* the base of the bottle (haruharu 826/838), a bottle leans its weight on a fruit (1060), and drips run *over* the label edge (534). Each contact point gets a dark occlusion line. Floating objects get a soft shadow offset by distance. Clip art floats beside things and never touches them.
3. **Tone-on-tone colour, then one accent.** The background is the bottle's own hue family (chocolate on cocoa 1696, lilac on lilac 1445, orange on peach 1514), and the single accent is the formula or one ingredient. This makes "vibrant" look designed rather than busy. Limit each frame to the bottle colour, one field colour and one accent.
4. **Real, specific matter at true scale.** These frames use real fruit cut fresh with juice beading, real powders with grain, liquid with viscosity, bubbles and meniscus, and props sized against a 9–10 cm bottle. Generic shapes (a perfect green leaf icon, a uniform blob) read as stock. For OjasNoor, use accurate aloe, turmeric root, centella and licorice, with real cut surfaces.
5. **Motion frozen mid-action, plus a crop that implies more.** Bottles are tilted 15–45°, caps hover off on the bottle's axis, drips are caught mid-fall and splashes are frozen with droplets. The frame edge crops a bottle or fruit so the scene extends beyond it (521, 1514, 1630). A centred, upright, fully visible bottle with props laid in a ring is the clip-art default.

Bonus for text tiles: 1 px leader lines, a strict 2-level type hierarchy (caps label plus light description), and benefits spaced evenly around the product instead of in a bullet list next to it.
