"""
Group A Recipe Definitions:
1. chili_garlic_green_beans
2. crab_bisque
3. cream_of_broccoli_soup
4. fauxtato_salad
"""

from typing import Dict
from scripts.recipe_data import DishDefinition, RegisteredIngredient, VariantData

GROUP_A: Dict[str, DishDefinition] = {
    "chili_garlic_green_beans": DishDefinition(
        slug="chili_garlic_green_beans",
        title="Blistered Chili-Garlic Green Beans",
        overview="A high-heat blistered green bean technique using steam-searing to cook the interior tender while charring the skin, finished in foaming butter, fiery chili-garlic paste, and warm aromatic spices.",
        yields="Serves 4",
        servings=4,
        prep_time="5 mins",
        cook_time="12 mins",
        ingredients=[
            RegisteredIngredient("Fresh Green Beans (trimmed)", "450 g", "1 lb", "beans", 450.0, "For the Blistered Beans"),
            RegisteredIngredient("Neutral High-Heat Cooking Oil", "30 ml", "2 tbsp", "tbsp", 28.0, "For the Blistered Beans"),
            RegisteredIngredient("Low-Sodium Chicken or Vegetable Stock", "120 ml", "1/2 cup", "cup", 120.0, "For the Blistered Beans"),
            RegisteredIngredient("Unsalted Butter", "56 g", "4 tbsp (1/2 stick)", "stick", 56.0, "For the Spiced Chili-Garlic Glaze"),
            RegisteredIngredient("Chili-Garlic Paste (e.g., Sambal Oelek or Huy Fong)", "120 ml", "1/2 cup", "cup", 120.0, "For the Spiced Chili-Garlic Glaze"),
            RegisteredIngredient("Ground Allspice", "8 g", "1 tbsp", "tbsp", 8.0, "For the Spiced Chili-Garlic Glaze"),
            RegisteredIngredient("Chinese Five-Spice Powder", "6 g", "1 tbsp", "tbsp", 6.0, "For the Spiced Chili-Garlic Glaze"),
            RegisteredIngredient("Ground Nutmeg", "4 g", "2 tsp", "tsp", 4.0, "For the Spiced Chili-Garlic Glaze"),
            RegisteredIngredient("Soy Sauce", "15 ml", "1 tbsp", "tbsp", 15.0, "For the Spiced Chili-Garlic Glaze"),
            RegisteredIngredient("Diamond Crystal Kosher Salt", "2 g", "1/2 tsp", "tsp", 2.0, "For the Spiced Chili-Garlic Glaze"),
        ],
        baseline_steps=[
            "Heat 30 ml (2 tbsp) neutral oil in a large 12-inch heavy cast-iron skillet or wok over high heat until shimmering.",
            "Add 450 g (1 lb) trimmed green beans in a single layer and sear undisturbed for 3 to 4 minutes until deeply blistered and charred on the bottom.",
            "Pour in 120 ml (1/2 cup) low-sodium chicken stock to cover the bottom of the pan; immediately cover with a tight-fitting lid to steam the beans for 3 minutes until vibrant green and crisp-tender.",
            "Remove the lid and boil over high heat for 2 minutes until all residual pan moisture has completely evaporated.",
            "Lower heat to medium and add 56 g (1/2 stick) unsalted butter, 120 ml (1/2 cup) chili-garlic paste, 8 g (1 tbsp) ground allspice, 6 g (1 tbsp) Chinese five-spice powder, 4 g (2 tsp) ground nutmeg, and 15 ml (1 tbsp) soy sauce.",
            "Toss and stir continuously for 2 minutes until the melting butter emulsifies with the chili paste into a glossy, fragrant red lacquer coating every bean. Season with 2 g (1/2 tsp) kosher salt and serve piping hot.",
        ],
        baseline_timing=[
            {"Phase": "Initial High-Heat Char", "Duration (min)": "4 mins"},
            {"Phase": "Covered Steam-Sear", "Duration (min)": "3 mins"},
            {"Phase": "Reduction & Spiced Butter Lacquer", "Duration (min)": "4 mins"},
            {"Phase": "Total Time", "Duration (min)": "11 mins active"},
        ],
        baseline_macros={
            "calories": 210, "protein": 3.0, "fat": 17.0, "carbs": 12.0, "net_carbs": 8.0, "fiber": 4.0, "sodium": 640, "serving_size": 170
        },
        prep_notes=[
            "Dry the washed green beans thoroughly with kitchen towels before searing; excess surface moisture prevents blistered caramelization and causes oil splattering.",
            "Have the spiced butter mixture measured and ready beside the stove; once the steam water evaporates, the butter and chili paste must be added immediately to avoid scorching.",
        ],
        chefs_notes=[
            "The Steam-Sear Breakthrough: High heat chars the exterior cellular walls to build Maillard flavor, while a rapid injection of stock under a tight lid traps steam that cooks the dense interior to crisp-tender perfection in under 3 minutes.",
            "Warm Spice Emulsion: Allspice, five-spice, and nutmeg bloom immediately in the foaming hot butter, tempering the raw acidity of fermented chili paste with deep roasted aromatics.",
        ],
        why_it_works=[
            "Steam-searing achieves deep wok-style char while cooking bean interiors uniformly without blanching water baths.",
            "Adding cold butter off high heat emulsifies with the fermented chili-garlic paste, creating a clingy lacquer rather than an oily puddle.",
            "A trio of warm spices (allspice, nutmeg, five-spice) rounds out sharp vinegar notes with complex, aromatic warmth.",
        ],
        flavor_axes=[
            {"name": "Sweet", "score": 3}, {"name": "Tang", "score": 5}, {"name": "Bitter", "score": 2},
            {"name": "Savory", "score": 8}, {"name": "Umami", "score": 8}, {"name": "Heat", "score": 7}
        ],
        variants={
            "weeknight": VariantData(
                name="weeknight",
                title="10-Minute Skillet Blistered Green Beans",
                overview="A streamlined weeknight side dish delivering charred, chili-coated beans in 10 minutes flat in a single non-stick skillet.",
                why_it_works=[
                    "High-heat searing without water steaming simplifies pan management while preserving snap.",
                    "Ready-made chili crisp or chili garlic sauce provides instant emulsified heat without spice measuring."
                ],
                sections={
                    "For the Skillet Sauté": [
                        {"name": "Fresh Green Beans (trimmed)", "qty_metric": "450 g", "qty_imperial": "1 lb", "unit": ""},
                        {"name": "Unsalted Butter", "qty_metric": "28 g", "qty_imperial": "2 tbsp", "unit": ""},
                        {"name": "Neutral Cooking Oil", "qty_metric": "15 ml", "qty_imperial": "1 tbsp", "unit": ""},
                        {"name": "Chili Garlic Paste", "qty_metric": "60 ml", "qty_imperial": "1/4 cup", "unit": ""},
                        {"name": "Soy Sauce", "qty_metric": "15 ml", "qty_imperial": "1 tbsp", "unit": ""},
                        {"name": "Garlic Powder", "qty_metric": "3 g", "qty_imperial": "1 tsp", "unit": ""},
                    ]
                },
                steps=[
                    "Heat 15 ml (1 tbsp) neutral oil in a skillet over high heat. Add 450 g (1 lb) green beans and cook, stirring frequently, for 6 minutes until blistered.",
                    "Lower heat to medium. Add 28 g (2 tbsp) unsalted butter, 60 ml (1/4 cup) chili garlic paste, 15 ml (1 tbsp) soy sauce, and 3 g (1 tsp) garlic powder.",
                    "Toss for 2 minutes until glossy and fragrant. Serve immediately."
                ],
                timing=[
                    {"Phase": "Sauté & Blister", "Duration (min)": "6 mins"},
                    {"Phase": "Glaze Finish", "Duration (min)": "2 mins"},
                    {"Phase": "Total Time", "Duration (min)": "8 mins"},
                ],
                macros={"calories": 160, "protein": 3.0, "fat": 12.0, "carbs": 9.0, "net_carbs": 6.0, "fiber": 3.0, "sodium": 520, "serving_size": 150}
            ),
            "marriage": VariantData(
                name="marriage",
                title="Szechuan Dry-Fried Haricots Verts with Crispy Minced Pork",
                overview="An elevated restaurant-style banquet dish featuring wrinkled blistered green beans tossed with crispy browned minced pork, toasted Sichuan peppercorns, Shaoxing wine, and crunchy sesame.",
                why_it_works=[
                    "Dry-frying at high heat wrinkles the bean skins, creating pockets that trap savory pork fat and chili oil.",
                    "Toasted Sichuan peppercorns introduce electric numbing mala contrast against rich browned pork."
                ],
                sections={
                    "For the Crispy Pork & Aromatics": [
                        {"name": "Ground Pork or Wagyu Beef", "qty_metric": "150 g", "qty_imperial": "5 oz", "unit": ""},
                        {"name": "Shaoxing Rice Wine", "qty_metric": "15 ml", "qty_imperial": "1 tbsp", "unit": ""},
                        {"name": "Soy Sauce", "qty_metric": "15 ml", "qty_imperial": "1 tbsp", "unit": ""},
                        {"name": "Fresh Ginger (minced)", "qty_metric": "10 g", "qty_imperial": "1 tbsp", "unit": ""},
                        {"name": "Garlic (minced)", "qty_metric": "10 g", "qty_imperial": "3 cloves", "unit": ""},
                        {"name": "Sichuan Peppercorns (ground)", "qty_metric": "3 g", "qty_imperial": "1 tsp", "unit": ""},
                    ],
                    "For the Beans & Glaze": [
                        {"name": "Haricots Verts or Green Beans", "qty_metric": "450 g", "qty_imperial": "1 lb", "unit": ""},
                        {"name": "Peanut Oil", "qty_metric": "30 ml", "qty_imperial": "2 tbsp", "unit": ""},
                        {"name": "Chili Garlic Paste", "qty_metric": "60 ml", "qty_imperial": "1/4 cup", "unit": ""},
                        {"name": "Toasted Sesame Oil", "qty_metric": "5 ml", "qty_imperial": "1 tsp", "unit": ""},
                        {"name": "Toasted White Sesame Seeds", "qty_metric": "10 g", "qty_imperial": "1 tbsp", "unit": ""},
                    ]
                },
                steps=[
                    "In a wok over high heat, brown 150 g ground pork with 15 ml Shaoxing wine, 15 ml soy sauce, 10 g minced ginger, and 10 g minced garlic for 4 minutes until crisp and golden. Transfer pork to a bowl.",
                    "Heat 30 ml peanut oil in the wok until smoking. Add 450 g haricots verts and dry-fry, tossing constantly, for 5 minutes until wrinkled and blistered.",
                    "Return the crispy pork to the wok along with 60 ml chili garlic paste, 3 g ground Sichuan peppercorns, and 5 ml toasted sesame oil.",
                    "Toss vigorously over high heat for 90 seconds. Sprinkle with 10 g toasted sesame seeds and serve immediately."
                ],
                timing=[
                    {"Phase": "Pork Crisp", "Duration (min)": "5 mins"},
                    {"Phase": "Dry-Fry Beans", "Duration (min)": "5 mins"},
                    {"Phase": "Wok Toss Finish", "Duration (min)": "2 mins"},
                    {"Phase": "Total Time", "Duration (min)": "12 mins"},
                ],
                macros={"calories": 280, "protein": 14.0, "fat": 20.0, "carbs": 11.0, "net_carbs": 7.0, "fiber": 4.0, "sodium": 680, "serving_size": 200}
            ),
            "keto": VariantData(
                name="keto",
                title="Strict Keto Chili-Garlic Green Beans in Grass-Fed Butter",
                overview="A zero-sugar, ketogenic side dish using avocado oil and grass-fed butter to coat blistered green beans with rich healthy fats and fiery sambal oelek at just 4g net carbs.",
                why_it_works=[
                    "Grass-fed butter and avocado oil provide clean ketogenic fats without refined seed oils.",
                    "Eliminating added sugar and relying on Sambal Oelek ensures total net carbs remain strictly under 4g per bowl."
                ],
                sections={
                    "For the Keto Skillet": [
                        {"name": "Fresh Green Beans (trimmed)", "qty_metric": "450 g", "qty_imperial": "1 lb", "unit": ""},
                        {"name": "Avocado Oil", "qty_metric": "30 ml", "qty_imperial": "2 tbsp", "unit": ""},
                        {"name": "Grass-Fed Butter", "qty_metric": "42 g", "qty_imperial": "3 tbsp", "unit": ""},
                        {"name": "Sambal Oelek (sugar-free chili-garlic paste)", "qty_metric": "60 ml", "qty_imperial": "1/4 cup", "unit": ""},
                        {"name": "Tamari or Coconut Aminos", "qty_metric": "15 ml", "qty_imperial": "1 tbsp", "unit": ""},
                        {"name": "Flaky Sea Salt", "qty_metric": "2 g", "qty_imperial": "1/2 tsp", "unit": ""},
                    ]
                },
                steps=[
                    "Heat 30 ml (2 tbsp) avocado oil in a cast-iron skillet over high heat. Add 450 g green beans and sear undisturbed for 4 minutes until charred.",
                    "Pour in 60 ml water, cover with lid, and steam for 2 minutes. Uncover and cook 1 minute until dry.",
                    "Lower heat to medium. Melt in 42 g (3 tbsp) grass-fed butter, add 60 ml Sambal Oelek, and stir in 15 ml tamari.",
                    "Toss for 90 seconds until a velvety, rich emulsion coats the beans. Sprinkle with 2 g flaky sea salt and serve hot."
                ],
                timing=[
                    {"Phase": "Char & Steam", "Duration (min)": "7 mins"},
                    {"Phase": "Butter Emulsion", "Duration (min)": "2 mins"},
                    {"Phase": "Total Time", "Duration (min)": "9 mins"},
                ],
                macros={"calories": 190, "protein": 3.0, "fat": 17.0, "carbs": 7.0, "net_carbs": 4.0, "fiber": 3.0, "sodium": 580, "serving_size": 160}
            )
        }
    ),

    "crab_bisque": DishDefinition(
        slug="crab_bisque",
        title="Velvety Coastal Crab Bisque",
        overview="A hyper-emulsified crustacean soup utilizing deep aromatic blooming in salted butter, a delicate dry sherry reduction, sharp cheddar, heavy cream, and sweet jumbo lump crab meat.",
        yields="Serves 4 to 6",
        servings=5,
        prep_time="20 mins",
        cook_time="45 mins",
        ingredients=[
            RegisteredIngredient("Salted Butter", "57 g", "4 tbsp", "tbsp", 57.0, "For the Aromatics & Roux"),
            RegisteredIngredient("Shallots (finely minced)", "60 g", "2 small bulbs", "bulbs", 60.0, "For the Aromatics & Roux"),
            RegisteredIngredient("Celery (finely minced)", "40 g", "1/2 stalk", "stalk", 40.0, "For the Aromatics & Roux"),
            RegisteredIngredient("Garlic (finely minced)", "10 g", "3 cloves", "cloves", 10.0, "For the Aromatics & Roux"),
            RegisteredIngredient("Old Bay Seasoning", "8 g", "2 tsp", "tsp", 8.0, "For the Aromatics & Roux"),
            RegisteredIngredient("Lemon Pepper Seasoning", "1 g", "1/2 tsp", "tsp", 1.0, "For the Aromatics & Roux"),
            RegisteredIngredient("All-Purpose Flour", "32 g", "4 tbsp", "tbsp", 32.0, "For the Aromatics & Roux"),
            RegisteredIngredient("Dry Sherry (not cooking sherry)", "30 ml", "2 tbsp", "tbsp", 30.0, "For the Velouté Base"),
            RegisteredIngredient("Low-Sodium Chicken Broth", "240 ml", "1 cup (8 oz)", "cup", 240.0, "For the Velouté Base"),
            RegisteredIngredient("Whole Milk (3.25%)", "710 ml", "3 cups (24 oz)", "cups", 710.0, "For the Velouté Base"),
            RegisteredIngredient("Fresh Bay Leaf", "1 each", "1 leaf", "leaf", 0.5, "For the Velouté Base"),
            RegisteredIngredient("Sharp Cheddar Cheese (finely grated)", "115 g", "1 cup", "cup", 115.0, "For the Dairy Emulsion & Crab"),
            RegisteredIngredient("Heavy Whipping Cream", "473 ml", "1 pint (2 cups)", "pint", 473.0, "For the Dairy Emulsion & Crab"),
            RegisteredIngredient("Worcestershire Sauce", "5 ml", "1 tsp", "tsp", 5.0, "For the Dairy Emulsion & Crab"),
            RegisteredIngredient("Fresh Lump Crab Meat (cleaned)", "454 g", "1 lb", "lb", 454.0, "For the Dairy Emulsion & Crab"),
            RegisteredIngredient("Fresh Lemon Juice", "5 ml", "1 tsp", "tsp", 5.0, "For Finishing & Garnish"),
            RegisteredIngredient("Fresh Parsley (minced)", "4 g", "1 tbsp", "tbsp", 4.0, "For Finishing & Garnish"),
        ],
        baseline_steps=[
            "In a heavy-bottomed Dutch oven or saucier over low heat, melt 57 g (4 tbsp) salted butter until foaming.",
            "Add 60 g (2 small finely minced) shallots, 40 g (1/2 stalk minced) celery, and 10 g (3 cloves minced) garlic. Sweat over low heat for 6 minutes until soft and translucent without taking on color.",
            "Stir in 8 g (2 tsp) Old Bay seasoning and 1 g (1/2 tsp) lemon pepper. Cook stirring for 60 seconds until the spices bloom in the butter and release fragrant essential oils.",
            "Whisk in 32 g (4 tbsp) all-purpose flour to form a cohesive blonde roux; cook stirring for 2 minutes to eliminate raw starch taste.",
            "Increase heat to medium-low. Slowly pour in 30 ml (2 tbsp) dry sherry while whisking vigorously to deglaze the pot and lift all caramelized fond.",
            "Gradually whisk in 240 ml (1 cup) low-sodium chicken broth and 710 ml (3 cups) whole milk, then drop in 1 fresh bay leaf. Simmer gently just below a boil (85°C / 185°F) for 20 minutes, stirring frequently.",
            "Remove and discard the bay leaf. Use an immersion blender to process the soup base for 90 seconds until completely homogenous and velvety.",
            "Return the pot to low heat. Whisk in 115 g (1 cup) finely grated sharp cheddar cheese in small handfuls until completely melted and smooth.",
            "Stir in 5 ml (1 tsp) Worcestershire sauce, then slowly pour in 473 ml (1 pint) heavy whipping cream. Bring back to a gentle bare simmer.",
            "Gently fold in 454 g (1 lb) fresh lump crab meat, taking extreme care not to break apart the delicate sweet crab lumps. Warm gently for 3 to 5 minutes.",
            "Stir in 4 g (1 tbsp) minced parsley and 5 ml (1 tsp) fresh lemon juice to balance the rich dairy. Ladle into warm shallow bowls and serve immediately with garlic crostini.",
        ],
        baseline_timing=[
            {"Phase": "Aromatics & Roux", "Duration (min)": "10 mins"},
            {"Phase": "Velouté Simmer", "Duration (min)": "20 mins"},
            {"Phase": "Immersion Blend & Dairy Finish", "Duration (min)": "10 mins"},
            {"Phase": "Total Time", "Duration (min)": "40 mins"},
        ],
        baseline_macros={
            "calories": 490, "protein": 28.0, "fat": 38.0, "carbs": 12.0, "net_carbs": 11.0, "fiber": 1.0, "sodium": 820, "serving_size": 320
        },
        prep_notes=[
            "Carefully pick through the 454 g lump crab meat to check for stray shell fragments without breaking the large jumbo lumps.",
            "Grate the sharp cheddar cheese fresh from the block using the smallest holes of a box grater so it melts effortlessly without clumping.",
        ],
        chefs_notes=[
            "The Dairy Heat Ceiling: Keep the soup at or below 85°C (185°F) once milk and cream are added. Rapid boiling destabilizes milk proteins (casein), causing curdling and fat separation.",
            "Sherry Deglaze: Dry Amontillado or Oloroso sherry provides nutty oxidized acidity that cuts through rich shellfish fat and amplifies crab sweetness.",
        ],
        why_it_works=[
            "Blooming Old Bay and lemon pepper directly in foaming butter extracts fat-soluble aromatic terpenes before liquids are introduced.",
            "Immersion blending the sweated shallots and celery directly into the roux base creates micro-aeration and ultra-smooth viscosity.",
            "Folding whole lump crab at the very end off high heat preserves delicate muscle fibers and natural sweetness.",
        ],
        flavor_axes=[
            {"name": "Sweet", "score": 6}, {"name": "Tang", "score": 4}, {"name": "Bitter", "score": 1},
            {"name": "Savory", "score": 9}, {"name": "Umami", "score": 9}, {"name": "Heat", "score": 4}
        ],
        variants={
            "weeknight": VariantData(
                name="weeknight",
                title="25-Minute Quick Weeknight Crab Bisque",
                overview="A rapid weeknight bisque utilizing microplaned aromatics that dissolve into the soup, bottled clam juice, and jumbo lump crab in 25 minutes flat.",
                why_it_works=[
                    "Microplaning shallots and garlic allows them to melt directly into the butter roux, eliminating blender cleanup.",
                    "High-potency clam juice provides instant marine minerality without simmering crustacean stocks."
                ],
                sections={
                    "For the Quick Bisque": [
                        {"name": "Salted Butter", "qty_metric": "42 g", "qty_imperial": "3 tbsp", "unit": ""},
                        {"name": "Shallots (microplaned)", "qty_metric": "30 g", "qty_imperial": "1 large", "unit": ""},
                        {"name": "Garlic (microplaned)", "qty_metric": "6 g", "qty_imperial": "2 cloves", "unit": ""},
                        {"name": "All-Purpose Flour", "qty_metric": "24 g", "qty_imperial": "3 tbsp", "unit": ""},
                        {"name": "Dry Sherry", "qty_metric": "30 ml", "qty_imperial": "2 tbsp", "unit": ""},
                        {"name": "Bottled Clam Juice", "qty_metric": "240 ml", "qty_imperial": "1 bottle (8 oz)", "unit": ""},
                        {"name": "Heavy Cream", "qty_metric": "473 ml", "qty_imperial": "1 pint", "unit": ""},
                        {"name": "Old Bay Seasoning", "qty_metric": "6 g", "qty_imperial": "1.5 tsp", "unit": ""},
                        {"name": "Lump Crab Meat", "qty_metric": "340 g", "qty_imperial": "12 oz", "unit": ""},
                        {"name": "Fresh Lemon Juice", "qty_metric": "5 ml", "qty_imperial": "1 tsp", "unit": ""},
                    ]
                },
                steps=[
                    "Melt 42 g salted butter in a saucepan over medium heat. Add 30 g microplaned shallots, 6 g microplaned garlic, and 6 g Old Bay; cook for 2 minutes until fragrant.",
                    "Whisk in 24 g flour to form a roux and cook for 1 minute. Deglaze with 30 ml dry sherry for 30 seconds.",
                    "Whisk in 240 ml bottled clam juice and 473 ml heavy cream. Bring to a gentle simmer for 10 minutes until thickened.",
                    "Fold in 340 g lump crab meat and 5 ml fresh lemon juice. Simmer gently for 3 minutes and ladle into bowls."
                ],
                timing=[
                    {"Phase": "Aromatics & Roux", "Duration (min)": "5 mins"},
                    {"Phase": "Cream Simmer", "Duration (min)": "10 mins"},
                    {"Phase": "Crab Warm & Serve", "Duration (min)": "5 mins"},
                    {"Phase": "Total Time", "Duration (min)": "20 mins"},
                ],
                macros={"calories": 460, "protein": 24.0, "fat": 38.0, "carbs": 8.0, "net_carbs": 7.0, "fiber": 1.0, "sodium": 760, "serving_size": 280}
            ),
            "marriage": VariantData(
                name="marriage",
                title="Coastal Amontillado Crab Bisque with Trout Roe & Chive Oil",
                overview="An opulent restaurant-edition bisque finished with aged Amontillado sherry, a crown of sweet lump crab, brilliant emerald chive oil, and salty bursts of smoked trout roe.",
                why_it_works=[
                    "Smoked trout roe pops on the tongue, creating bright oceanic salinity that cuts through luscious dairy.",
                    "Homemade chive oil adds vivid visual contrast and delicate herbal freshness to the golden soup."
                ],
                sections={
                    "For the Reserve Bisque": [
                        {"name": "Salted Butter", "qty_metric": "57 g", "qty_imperial": "4 tbsp", "unit": ""},
                        {"name": "Shallots & Celery", "qty_metric": "100 g", "qty_imperial": "mirepoix", "unit": ""},
                        {"name": "Amontillado Sherry", "qty_metric": "60 ml", "qty_imperial": "1/4 cup", "unit": ""},
                        {"name": "Whole Milk & Heavy Cream", "qty_metric": "1.18 L", "qty_imperial": "5 cups", "unit": ""},
                        {"name": "Sharp Cheddar", "qty_metric": "115 g", "qty_imperial": "1 cup", "unit": ""},
                        {"name": "Jumbo Lump Crab Meat", "qty_metric": "454 g", "qty_imperial": "1 lb", "unit": ""},
                    ],
                    "For the Luxury Garnish": [
                        {"name": "Smoked Trout Roe", "qty_metric": "30 g", "qty_imperial": "2 tbsp", "unit": ""},
                        {"name": "Chive Oil", "qty_metric": "15 ml", "qty_imperial": "1 tbsp", "unit": ""},
                        {"name": "Fresh Chives (batons)", "qty_metric": "5 g", "qty_imperial": "1 tbsp", "unit": ""},
                        {"name": "Garlic Sourdough Crostini", "qty_metric": "6 slices", "qty_imperial": "6 slices", "unit": ""},
                    ]
                },
                steps=[
                    "Melt 57 g butter, sweat 100 g shallots and celery with 8 g Old Bay, whisk in 32 g flour, and deglaze with 60 ml Amontillado sherry.",
                    "Whisk in 240 ml chicken stock and 710 ml whole milk with a bay leaf; simmer 20 minutes and blend smooth with an immersion blender.",
                    "Melt in 115 g sharp cheddar, stir in 473 ml heavy cream, and fold in 340 g of the crab meat. Reserve 114 g crab for top garnish.",
                    "Ladle into shallow bowls. Mound the reserved crab in the center, spoon 5 g trout roe over the top, drizzle with chive oil, and serve with crostini."
                ],
                timing=[
                    {"Phase": "Bisque Prep", "Duration (min)": "35 mins"},
                    {"Phase": "Garnish Assembly", "Duration (min)": "5 mins"},
                    {"Phase": "Total Time", "Duration (min)": "40 mins"},
                ],
                macros={"calories": 520, "protein": 30.0, "fat": 42.0, "carbs": 12.0, "net_carbs": 11.0, "fiber": 1.0, "sodium": 860, "serving_size": 330}
            ),
            "keto": VariantData(
                name="keto",
                title="Keto Ultra-Rich Crab Bisque (Flourless)",
                overview="A zero-grain ketogenic bisque substituting the flour roux with rich heavy cream and 1/4 tsp xanthan gum, delivering luxurious viscosity at under 4g net carbs.",
                why_it_works=[
                    "Xanthan gum stabilizes and thickens the cream emulsion without adding glycemic starches.",
                    "Rich heavy cream and sharp cheddar provide high-satiety keto fats that showcase sweet crab."
                ],
                sections={
                    "For the Keto Bisque": [
                        {"name": "Salted Butter", "qty_metric": "57 g", "qty_imperial": "4 tbsp", "unit": ""},
                        {"name": "Shallots & Celery (minced)", "qty_metric": "60 g", "qty_imperial": "small amount", "unit": ""},
                        {"name": "Garlic", "qty_metric": "6 g", "qty_imperial": "2 cloves", "unit": ""},
                        {"name": "Old Bay Seasoning", "qty_metric": "8 g", "qty_imperial": "2 tsp", "unit": ""},
                        {"name": "Dry Sherry", "qty_metric": "15 ml", "qty_imperial": "1 tbsp", "unit": ""},
                        {"name": "Chicken Bone Broth", "qty_metric": "240 ml", "qty_imperial": "1 cup", "unit": ""},
                        {"name": "Heavy Whipping Cream", "qty_metric": "710 ml", "qty_imperial": "3 cups", "unit": ""},
                        {"name": "Xanthan Gum", "qty_metric": "1 g", "qty_imperial": "1/4 tsp", "unit": ""},
                        {"name": "Sharp Cheddar Cheese", "qty_metric": "115 g", "qty_imperial": "1 cup", "unit": ""},
                        {"name": "Fresh Lump Crab Meat", "qty_metric": "454 g", "qty_imperial": "1 lb", "unit": ""},
                        {"name": "Fresh Lemon Juice", "qty_metric": "5 ml", "qty_imperial": "1 tsp", "unit": ""},
                    ]
                },
                steps=[
                    "Melt 57 g salted butter in a Dutch oven. Sweat 60 g minced shallots/celery and 6 g garlic with 8 g Old Bay for 5 minutes.",
                    "Deglaze with 15 ml dry sherry. Pour in 240 ml chicken bone broth and 710 ml heavy cream. Bring to a gentle simmer.",
                    "Sprinkle 1 g xanthan gum across the surface while whisking vigorously for 60 seconds until thickened.",
                    "Whisk in 115 g sharp cheddar until melted. Fold in 454 g lump crab meat and 5 ml lemon juice. Simmer gently for 4 minutes and serve."
                ],
                timing=[
                    {"Phase": "Aromatic Sweat", "Duration (min)": "6 mins"},
                    {"Phase": "Cream Thicken", "Duration (min)": "8 mins"},
                    {"Phase": "Crab Fold", "Duration (min)": "4 mins"},
                    {"Phase": "Total Time", "Duration (min)": "18 mins"},
                ],
                macros={"calories": 540, "protein": 28.0, "fat": 46.0, "carbs": 5.0, "net_carbs": 3.8, "fiber": 1.2, "sodium": 790, "serving_size": 310}
            )
        }
    ),

    "cream_of_broccoli_soup": DishDefinition(
        slug="cream_of_broccoli_soup",
        title="Cream of Broccoli Soup",
        overview="A modern deconstruction of cream of broccoli soup built to preserve vibrant chlorophyll green and fresh broccoli sweetness rather than sulfurous heaviness, using a bright floret-blanch base, bloomed gelatin, and finished with toasted almond dust.",
        yields="Serves 4",
        servings=4,
        prep_time="15 mins",
        cook_time="25 mins",
        ingredients=[
            RegisteredIngredient("Unsalted Butter", "28 g", "2 tbsp", "tbsp", 28.0, "For the Aromatic Stock Base"),
            RegisteredIngredient("Yellow Onion (diced)", "150 g", "1 cup", "cup", 150.0, "For the Aromatic Stock Base"),
            RegisteredIngredient("Kosher Salt", "3 g", "1/2 tsp", "tsp", 3.0, "For the Aromatic Stock Base"),
            RegisteredIngredient("Fresh Broccoli Florets & Stems (chopped)", "700 g", "5 cups (4 cups florets + 1 cup stems)", "cups", 700.0, "For the Aromatic Stock Base"),
            RegisteredIngredient("Low-Sodium Chicken or Vegetable Stock", "830 ml", "3 1/2 cups", "cups", 830.0, "For the Aromatic Stock Base"),
            RegisteredIngredient("Fresh Lemon Juice (to lock green color)", "2.5 ml", "1/2 tsp", "tsp", 2.5, "For the Velvety Emulsion"),
            RegisteredIngredient("Heavy Whipping Cream", "180 ml", "3/4 cup", "cup", 180.0, "For the Velvety Emulsion"),
            RegisteredIngredient("Unflavored Powdered Gelatin", "3 g", "1 tsp", "tsp", 3.0, "For the Velvety Emulsion"),
            RegisteredIngredient("Cold Water (for blooming gelatin)", "15 ml", "1 tbsp", "tbsp", 15.0, "For the Velvety Emulsion"),
            RegisteredIngredient("Toasted Sliced Almonds (ground coarse)", "15 g", "1 tbsp per bowl (4 tbsp total)", "tbsp", 15.0, "For the Textural Garnish"),
            RegisteredIngredient("Brown Butter or Extra-Virgin Olive Oil", "10 ml", "2 tsp (1/2 tsp per bowl)", "tsp", 10.0, "For the Textural Garnish"),
            RegisteredIngredient("Freshly Ground Black Pepper", "1 g", "1/4 tsp", "tsp", 1.0, "For the Textural Garnish"),
        ],
        baseline_steps=[
            "In a heavy soup pot, melt 28 g (2 tbsp) unsalted butter over medium-low heat. Add 150 g (1 cup) diced yellow onion and 3 g (1/2 tsp) kosher salt; sweat gently for 8 minutes until soft and translucent with zero browning.",
            "Add 700 g chopped broccoli (4 cups florets and 1 cup peeled stems) and pour in 830 ml (3 1/2 cups) low-sodium chicken stock.",
            "Bring to a simmer over medium heat, then reduce to low and simmer uncovered for exactly 12 minutes just until the broccoli is knife-tender without turning olive-drab.",
            "Transfer the soup to a high-speed blender. Add 2.5 ml (1/2 tsp) fresh lemon juice immediately to lock the vibrant chlorophyll green, and blend on high speed for 90 seconds until completely smooth.",
            "Pour the purée through a fine-mesh sieve back into the pot, pressing firmly with a ladle to remove tough cellulosic fibers, yielding a velvet velouté.",
            "Return strained soup to low heat. Whisk in 180 ml (3/4 cup) heavy cream. In a small ramekin, bloom 3 g (1 tsp) unflavored gelatin in 15 ml (1 tbsp) cold water for 2 minutes, then whisk the bloomed gelatin into the hot soup until fully dissolved. Season with an extra 1/4 tsp kosher salt to taste.",
            "Ladle into 4 shallow bowls. Top each bowl with 3.5 g (1 tbsp) toasted almond dust, a drizzle of 2.5 ml (1/2 tsp) nutty brown butter, and a pinch of freshly cracked black pepper. Serve immediately.",
        ],
        baseline_timing=[
            {"Phase": "Aromatic Sweat", "Duration (min)": "8 mins"},
            {"Phase": "Broccoli Simmer", "Duration (min)": "12 mins"},
            {"Phase": "Blend, Strain & Finish", "Duration (min)": "5 mins"},
            {"Phase": "Total Time", "Duration (min)": "25 mins"},
        ],
        baseline_macros={
            "calories": 280, "protein": 7.0, "fat": 24.0, "carbs": 12.0, "net_carbs": 8.0, "fiber": 4.0, "sodium": 480, "serving_size": 300
        },
        prep_notes=[
            "Peel the woody outer layer of the broccoli stems before chopping; the tender interior core contains concentrated sweetness without stringiness.",
            "Do not overcook the broccoli past 12 minutes; prolonged boiling ruptures chlorophyll molecules into pheophytin, turning the vibrant emerald green into dull drab gray.",
        ],
        chefs_notes=[
            "The Acid Chlorophyll Trap: A tiny touch of lemon juice added right as blending begins brightens the vegetable flavor and locks in vivid green color without curdling the dairy.",
            "Toasted Almond Contrast: Pureed soups need contrasting texture. Toasted almond dust provides nutty pyrazines and crunch that elevate the vegetable sweetness.",
        ],
        why_it_works=[
            "Sweating onions without browning prevents caramelization notes from overwhelming delicate broccoli sweetness.",
            "Straining through a fine-mesh sieve removes tough plant cell walls, producing a luxurious restaurant velouté texture.",
            "Gelatin replaces missing meat collagen, providing lip-coating luxury without requiring flour or cornstarch.",
        ],
        flavor_axes=[
            {"name": "Sweet", "score": 4}, {"name": "Tang", "score": 3}, {"name": "Bitter", "score": 2},
            {"name": "Savory", "score": 7}, {"name": "Umami", "score": 8}, {"name": "Heat", "score": 2}
        ],
        variants={
            "weeknight": VariantData(
                name="weeknight",
                title="20-Minute Communal Broccoli Cheddar Soup",
                overview="A fast, hearty one-pot broccoli soup partially blended for comforting texture, folded with sharp cheddar and cream in 20 minutes.",
                why_it_works=[
                    "Partial immersion blending leaves tender broccoli floret chunks while creating a thick, rich broth.",
                    "Stirring grated sharp cheddar directly off heat emulsifies smoothly into the heavy cream."
                ],
                sections={
                    "For the One-Pot Soup": [
                        {"name": "Unsalted Butter", "qty_metric": "42 g", "qty_imperial": "3 tbsp", "unit": ""},
                        {"name": "Yellow Onion (diced)", "qty_metric": "225 g", "qty_imperial": "1.5 cups", "unit": ""},
                        {"name": "Garlic (minced)", "qty_metric": "10 g", "qty_imperial": "3 cloves", "unit": ""},
                        {"name": "Chopped Broccoli", "qty_metric": "850 g", "qty_imperial": "6 cups", "unit": ""},
                        {"name": "Chicken Broth", "qty_metric": "1.2 L", "qty_imperial": "5 cups", "unit": ""},
                        {"name": "Heavy Cream", "qty_metric": "240 ml", "qty_imperial": "1 cup", "unit": ""},
                        {"name": "Sharp Cheddar Cheese (shredded)", "qty_metric": "170 g", "qty_imperial": "1.5 cups", "unit": ""},
                    ]
                },
                steps=[
                    "Melt 42 g butter in a Dutch oven over medium heat. Sauté 225 g diced yellow onion and 10 g minced garlic for 6 minutes until soft.",
                    "Add 850 g chopped broccoli and 1.2 L chicken broth. Simmer for 12 minutes until tender.",
                    "Use an immersion blender to pulse the soup 4 or 5 times, leaving about half the broccoli in rustic chunks.",
                    "Stir in 240 ml heavy cream and remove from heat. Stir in 170 g shredded sharp cheddar in handfuls until melted. Ladle into bowls."
                ],
                timing=[
                    {"Phase": "Sauté & Simmer", "Duration (min)": "15 mins"},
                    {"Phase": "Pulse & Cheese Melt", "Duration (min)": "5 mins"},
                    {"Phase": "Total Time", "Duration (min)": "20 mins"},
                ],
                macros={"calories": 360, "protein": 14.0, "fat": 30.0, "carbs": 11.0, "net_carbs": 8.0, "fiber": 3.0, "sodium": 620, "serving_size": 340}
            ),
            "marriage": VariantData(
                name="marriage",
                title="Velvet Broccoli Bisque with Browned Butter & Aged Comté",
                overview="An elegant dinner-party bisque blended ultra-fine, enriched with French Comté cheese, brown butter, and chive oil for an ethereal green centerpiece.",
                why_it_works=[
                    "Aged Comté contributes nutty, crystalline umami that harmonizes with sweet sweated broccoli.",
                    "Browned butter mounted off heat provides rich hazelnut aromatic top notes."
                ],
                sections={
                    "For the Velouté": [
                        {"name": "Unsalted Butter", "qty_metric": "42 g", "qty_imperial": "3 tbsp", "unit": ""},
                        {"name": "Shallots (sliced)", "qty_metric": "80 g", "qty_imperial": "2 large", "unit": ""},
                        {"name": "Broccoli Florets", "qty_metric": "600 g", "qty_imperial": "4 cups", "unit": ""},
                        {"name": "Chicken Stock", "qty_metric": "950 ml", "qty_imperial": "4 cups", "unit": ""},
                        {"name": "Heavy Cream", "qty_metric": "180 ml", "qty_imperial": "3/4 cup", "unit": ""},
                        {"name": "Aged Comté Cheese (finely grated)", "qty_metric": "60 g", "qty_imperial": "1/2 cup", "unit": ""},
                        {"name": "Brown Butter", "qty_metric": "20 ml", "qty_imperial": "4 tsp", "unit": ""},
                    ]
                },
                steps=[
                    "Sweat 80 g sliced shallots in 42 g butter for 6 minutes. Add 600 g broccoli florets and 950 ml stock; simmer 10 minutes.",
                    "Blend on high for 90 seconds with 2.5 ml lemon juice, then strain through a fine sieve into a clean saucier.",
                    "Whisk in 180 ml heavy cream and 60 g grated Comté over low heat until silky.",
                    "Ladle into shallow bowls, drizzle each with 5 ml nutty brown butter, and serve with toasted brioche."
                ],
                timing=[
                    {"Phase": "Sweat & Simmer", "Duration (min)": "16 mins"},
                    {"Phase": "Strain & Finish", "Duration (min)": "6 mins"},
                    {"Phase": "Total Time", "Duration (min)": "22 mins"},
                ],
                macros={"calories": 340, "protein": 10.0, "fat": 28.0, "carbs": 10.0, "net_carbs": 7.0, "fiber": 3.0, "sodium": 510, "serving_size": 290}
            ),
            "keto": VariantData(
                name="keto",
                title="Keto Creamy Broccoli & Smoked Gouda Silk",
                overview="A zero-flour, keto-focused broccoli soup loaded with healthy dairy fats from heavy cream and smoked Gouda, delivering under 3.5g net carbs per bowl.",
                why_it_works=[
                    "Broccoli provides essential micronutrients and prebiotic fiber with minimal digestible carbs.",
                    "Smoked Gouda and heavy cream supply rich ketogenic fats with zero need for starch thickeners."
                ],
                sections={
                    "For the Keto Soup": [
                        {"name": "Butter", "qty_metric": "28 g", "qty_imperial": "2 tbsp", "unit": ""},
                        {"name": "Celery & Scallions", "qty_metric": "60 g", "qty_imperial": "low-carb mirepoix", "unit": ""},
                        {"name": "Broccoli Florets", "qty_metric": "500 g", "qty_imperial": "3.5 cups", "unit": ""},
                        {"name": "Chicken Bone Broth", "qty_metric": "710 ml", "qty_imperial": "3 cups", "unit": ""},
                        {"name": "Heavy Cream", "qty_metric": "180 ml", "qty_imperial": "3/4 cup", "unit": ""},
                        {"name": "Smoked Gouda (shredded)", "qty_metric": "100 g", "qty_imperial": "1 cup", "unit": ""},
                        {"name": "Crispy Bacon Crumbles", "qty_metric": "40 g", "qty_imperial": "4 slices", "unit": ""},
                    ]
                },
                steps=[
                    "Melt 28 g butter in a pot. Sauté 60 g diced celery and scallions for 4 minutes.",
                    "Add 500 g broccoli florets and 710 ml bone broth; simmer for 10 minutes until tender.",
                    "Blend smooth with an immersion blender. Stir in 180 ml heavy cream and 100 g smoked Gouda over low heat until melted.",
                    "Ladle into bowls and top with 40 g crispy bacon crumbles for zero-carb crunch."
                ],
                timing=[
                    {"Phase": "Simmer", "Duration (min)": "14 mins"},
                    {"Phase": "Cheese Blend", "Duration (min)": "4 mins"},
                    {"Phase": "Total Time", "Duration (min)": "18 mins"},
                ],
                macros={"calories": 380, "protein": 15.0, "fat": 32.0, "carbs": 6.0, "net_carbs": 3.5, "fiber": 2.5, "sodium": 680, "serving_size": 280}
            )
        }
    ),

    "fauxtato_salad": DishDefinition(
        slug="fauxtato_salad",
        title="Keto Cauliflower & Turnip 'Potato' Salad",
        overview="A zero-potato low-carb picnic salad utilizing Kenji's acid-parboil method: simmering turnips and cauliflower in salted vinegar water to lock pectin structure, tossing warm with rice vinegar, and folding into a classic creamy mustard-herb dressing.",
        yields="Serves 6",
        servings=6,
        prep_time="20 mins",
        cook_time="15 mins",
        ingredients=[
            RegisteredIngredient("Turnips (peeled, cubed 1/2 to 3/4 inch)", "454 g", "1 lb", "lb", 454.0, "For the Acid-Parboiled Vegetables"),
            RegisteredIngredient("Cauliflower Florets (cut into 1-inch chunks)", "454 g", "1 lb", "lb", 454.0, "For the Acid-Parboiled Vegetables"),
            RegisteredIngredient("Diamond Crystal Kosher Salt (for blanching water)", "30 g", "2 tbsp", "tbsp", 30.0, "For the Acid-Parboiled Vegetables"),
            RegisteredIngredient("Rice Wine Vinegar (for blanching water)", "30 ml", "2 tbsp", "tbsp", 30.0, "For the Acid-Parboiled Vegetables"),
            RegisteredIngredient("Rice Wine Vinegar (for warm tossing)", "30 ml", "2 tbsp", "tbsp", 30.0, "For the Warm Acid Toss"),
            RegisteredIngredient("Mayonnaise (Avocado Oil or Hellmann's)", "120 ml", "1/2 cup", "cup", 115.0, "For the Creamy Dressing"),
            RegisteredIngredient("Whole-Grain Mustard", "15 g", "1 tbsp", "tbsp", 15.0, "For the Creamy Dressing"),
            RegisteredIngredient("Celery (finely diced)", "60 g", "1/2 cup", "cup", 60.0, "For the Creamy Dressing"),
            RegisteredIngredient("Red Onion (finely diced)", "35 g", "1/4 cup", "cup", 35.0, "For the Creamy Dressing"),
            RegisteredIngredient("Scallions (chopped)", "25 g", "1/4 cup", "cup", 25.0, "For the Creamy Dressing"),
            RegisteredIngredient("Sugar-Free Dill Pickles or Cornichons (chopped)", "40 g", "1/4 cup", "cup", 40.0, "For the Creamy Dressing"),
            RegisteredIngredient("Hard-Boiled Eggs (sliced or wedged)", "3 each", "3 large", "eggs", 150.0, "For the Garnish"),
            RegisteredIngredient("Smoked Paprika", "2 g", "1/2 tsp", "tsp", 2.0, "For the Garnish"),
            RegisteredIngredient("Fresh Parsley (chopped)", "5 g", "2 tbsp", "tbsp", 5.0, "For the Garnish"),
        ],
        baseline_steps=[
            "Bring a large pot of water to a rolling boil over high heat. Add 30 g (2 tbsp) kosher salt and 30 ml (2 tbsp) rice wine vinegar.",
            "Add 454 g (1 lb) peeled cubed turnips to the boiling pot. Simmer over medium heat for 8 to 10 minutes until just fork-tender. Drain thoroughly in a colander.",
            "In a separate pot with a steamer basket, steam 454 g (1 lb) cauliflower florets for 5 minutes until tender-crisp. Drain immediately to prevent waterlogging.",
            "Spread the hot drained turnips and cauliflower in a single layer across a rimmed baking sheet. Drizzle with 30 ml (2 tbsp) rice wine vinegar while steaming hot, and allow them to cool to room temperature (approx. 20 minutes) to absorb the acid directly into the cell walls.",
            "In a large mixing bowl, whisk together 120 ml (1/2 cup) mayonnaise, 15 g (1 tbsp) whole-grain mustard, 60 g (1/2 cup) finely diced celery, 35 g (1/4 cup) diced red onion, 25 g (1/4 cup) sliced scallions, and 40 g (1/4 cup) chopped sugar-free pickles. Season with 2 g salt and 1 g black pepper.",
            "Gently fold the cooled cauliflower and turnip cubes into the dressing with a silicone spatula until evenly coated.",
            "Chill in the refrigerator for at least 1 hour to allow the flavors to marry.",
            "Before serving, arrange 3 sliced hard-boiled eggs across the top, dust lightly with 2 g smoked paprika, and scatter 5 g chopped fresh parsley.",
        ],
        baseline_timing=[
            {"Phase": "Parboil & Steam", "Duration (min)": "12 mins"},
            {"Phase": "Warm Acid Evaporation", "Duration (min)": "20 mins"},
            {"Phase": "Dressing Fold & Chill", "Duration (min)": "60 mins chill"},
            {"Phase": "Total Time", "Duration (min)": "35 mins active (plus 1 hr chill)"},
        ],
        baseline_macros={
            "calories": 220, "protein": 6.0, "fat": 18.0, "carbs": 9.0, "net_carbs": 5.5, "fiber": 3.5, "sodium": 540, "serving_size": 220
        },
        prep_notes=[
            "Do not skip tossing the vegetables with vinegar while they are steaming hot; as hot steam leaves the vegetable cells, capillary action pulls the vinegar deep into the turnips, preventing a bland watery salad.",
            "Steam the cauliflower rather than boiling it submerged if possible; cauliflower absorbs water readily which can dilute the mayonnaise dressing.",
        ],
        chefs_notes=[
            "The Turnip + Cauliflower Synergy: Cauliflower mimics the fluffy starchiness of Russets, while cubed turnips provide the firm, toothsome bite of waxy red potatoes. Combining them 50/50 eliminates the telltale sulfur of pure cauliflower salads.",
            "Pectin Locking via Acid: Adding vinegar to the boiling water lowers the pH, strengthening the pectin matrix in the turnips so they remain firm and distinct instead of turning mushy.",
        ],
        why_it_works=[
            "Simmering turnips in an acidic salt bath reinforces cell walls, ensuring a clean potato-like cube.",
            "Dressing hot vegetables directly with vinegar lets acid penetrate to the core before oil-based mayo is added.",
            "Diced celery, cornichons, and scallions provide crucial textural crunch that contrasts the tender vegetable base.",
        ],
        flavor_axes=[
            {"name": "Sweet", "score": 2}, {"name": "Tang", "score": 7}, {"name": "Bitter", "score": 1},
            {"name": "Savory", "score": 7}, {"name": "Umami", "score": 7}, {"name": "Heat", "score": 2}
        ],
        variants={
            "weeknight": VariantData(
                name="weeknight",
                title="15-Minute Instant Pot Steamed Fauxtato Salad",
                overview="A rapid pressure-steamed potato salad ready in 15 minutes utilizing high-pressure steam to cook turnips and cauliflower simultaneously.",
                why_it_works=[
                    "Pressure steaming cooks dense turnips and cauliflower to fork-tenderness in 2 minutes under 15 psi.",
                    "Quick ice bath chilling brings vegetables to dressing temperature in minutes."
                ],
                sections={
                    "For the Quick Salad": [
                        {"name": "Turnips (cubed small)", "qty_metric": "454 g", "qty_imperial": "1 lb", "unit": ""},
                        {"name": "Cauliflower Florets", "qty_metric": "454 g", "qty_imperial": "1 lb", "unit": ""},
                        {"name": "Vinegar", "qty_metric": "30 ml", "qty_imperial": "2 tbsp", "unit": ""},
                        {"name": "Mayonnaise", "qty_metric": "120 ml", "qty_imperial": "1/2 cup", "unit": ""},
                        {"name": "Dijon Mustard", "qty_metric": "15 ml", "qty_imperial": "1 tbsp", "unit": ""},
                        {"name": "Dill Pickles & Scallions", "qty_metric": "60 g", "qty_imperial": "1/2 cup", "unit": ""},
                        {"name": "Hard Boiled Eggs", "qty_metric": "2 each", "qty_imperial": "2 large", "unit": ""},
                    ]
                },
                steps=[
                    "Pour 1 cup water and 30 ml vinegar into an Instant Pot with a steamer basket. Add 454 g cubed turnips and 454 g cauliflower florets.",
                    "Cook on High Pressure for 1 minute, then immediately execute a quick pressure release. Plunge basket into cold water for 2 minutes and drain.",
                    "Toss warm veggies with 15 ml vinegar. Fold into 120 ml mayonnaise, 15 ml Dijon mustard, and 60 g chopped pickles and scallions.",
                    "Top with 2 sliced hard-boiled eggs and serve."
                ],
                timing=[
                    {"Phase": "Pressure Steam", "Duration (min)": "7 mins"},
                    {"Phase": "Chill & Mix", "Duration (min)": "8 mins"},
                    {"Phase": "Total Time", "Duration (min)": "15 mins"},
                ],
                macros={"calories": 210, "protein": 5.0, "fat": 17.0, "carbs": 8.0, "net_carbs": 5.0, "fiber": 3.0, "sodium": 480, "serving_size": 210}
            ),
            "marriage": VariantData(
                name="marriage",
                title="Warm German-Style Bacon & Turnip 'Potato' Salad",
                overview="An assertive, warm Bavarian-style salad tossing tender acid-parboiled turnips and cauliflower in hot rendered bacon fat, cider vinegar, grainy mustard, and crisp smoky bacon lardons.",
                why_it_works=[
                    "Hot bacon fat and cider vinegar create an emulsion that coats warm turnips deeply without heavy mayo.",
                    "Crispy smoked bacon lardons provide contrasting crunch and savory fat."
                ],
                sections={
                    "For the Warm Bacon Salad": [
                        {"name": "Turnips & Cauliflower", "qty_metric": "900 g", "qty_imperial": "2 lbs", "unit": ""},
                        {"name": "Thick-Cut Smoked Bacon (lardons)", "qty_metric": "200 g", "qty_imperial": "7 oz", "unit": ""},
                        {"name": "Shallots (minced)", "qty_metric": "40 g", "qty_imperial": "1 large", "unit": ""},
                        {"name": "Apple Cider Vinegar", "qty_metric": "60 ml", "qty_imperial": "1/4 cup", "unit": ""},
                        {"name": "Grainy German Mustard", "qty_metric": "30 g", "qty_imperial": "2 tbsp", "unit": ""},
                        {"name": "Fresh Chives (snipped)", "qty_metric": "10 g", "qty_imperial": "2 tbsp", "unit": ""},
                    ]
                },
                steps=[
                    "Parboil 454 g turnips and steam 454 g cauliflower until fork-tender; spread warm on a tray.",
                    "In a skillet, render 200 g chopped bacon lardons over medium heat until crisp. Remove bacon, reserving 45 ml hot fat in the pan.",
                    "Sauté 40 g minced shallots in the hot bacon fat for 2 minutes. Whisk in 60 ml cider vinegar and 30 g grainy mustard.",
                    "Pour the warm bacon dressing over the warm vegetables, fold in the crispy bacon and 10 g chives, and serve warm."
                ],
                timing=[
                    {"Phase": "Veggies Prep", "Duration (min)": "12 mins"},
                    {"Phase": "Bacon Dressing", "Duration (min)": "8 mins"},
                    {"Phase": "Total Time", "Duration (min)": "20 mins"},
                ],
                macros={"calories": 250, "protein": 9.0, "fat": 20.0, "carbs": 8.0, "net_carbs": 5.0, "fiber": 3.0, "sodium": 590, "serving_size": 220}
            ),
            "keto": VariantData(
                name="keto",
                title="Keto Loaded 'Potato' Salad with Extra Bacon & Sharp Cheddar",
                overview="A decadent low-carb picnic salad loaded with crispy bacon, sharp grated cheddar, sour cream, and chives, maintaining strict keto macros under 4.5g net carbs.",
                why_it_works=[
                    "Sour cream and mayonnaise provide a rich, creamy dressing that mimics loaded baked potato fillings.",
                    "Crisp bacon lardons and shredded cheddar satisfy savory cravings without any potato starches."
                ],
                sections={
                    "For the Loaded Salad": [
                        {"name": "Cauliflower & Turnip Cubes", "qty_metric": "900 g", "qty_imperial": "2 lbs", "unit": ""},
                        {"name": "Mayonnaise", "qty_metric": "80 ml", "qty_imperial": "1/3 cup", "unit": ""},
                        {"name": "Sour Cream", "qty_metric": "80 ml", "qty_imperial": "1/3 cup", "unit": ""},
                        {"name": "Crispy Bacon (crumbled)", "qty_metric": "100 g", "qty_imperial": "6 slices", "unit": ""},
                        {"name": "Sharp Cheddar Cheese (shredded)", "qty_metric": "100 g", "qty_imperial": "1 cup", "unit": ""},
                        {"name": "Fresh Chives & Scallions", "qty_metric": "30 g", "qty_imperial": "1/3 cup", "unit": ""},
                    ]
                },
                steps=[
                    "Parboil the turnips and steam cauliflower in salted vinegar water; cool completely on a tray.",
                    "Whisk together 80 ml mayonnaise and 80 ml sour cream with salt and pepper.",
                    "Fold the cooled vegetables into the dressing with 100 g crispy bacon, 100 g cheddar cheese, and 30 g chives.",
                    "Chill 30 minutes before serving."
                ],
                timing=[
                    {"Phase": "Veggies Prep", "Duration (min)": "15 mins"},
                    {"Phase": "Fold & Chill", "Duration (min)": "35 mins"},
                    {"Phase": "Total Time", "Duration (min)": "50 mins"},
                ],
                macros={"calories": 290, "protein": 11.0, "fat": 25.0, "carbs": 7.0, "net_carbs": 4.5, "fiber": 2.5, "sodium": 640, "serving_size": 230}
            )
        }
    )
}
