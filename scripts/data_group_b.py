"""
Group B Recipe Definitions:
5. keto_cheesy_potatoes
6. mac_n_cheese
7. mexican_street_corn_salad
8. roasted_carrots_with_harrissa_and_maple
"""

from typing import Dict
from scripts.recipe_data import DishDefinition, RegisteredIngredient, VariantData

GROUP_B: Dict[str, DishDefinition] = {
    "keto_cheesy_potatoes": DishDefinition(
        slug="keto_cheesy_potatoes",
        title="Keto Funeral Cheesy Potatoes Casserole",
        overview="A comfort-food Midwestern classic re-engineered for keto: low-carb root vegetables parboiled in vinegar water to preserve toothsome chew, folded into a scratch keto cream of chicken soup with sharp cheddar and sour cream, baked until bubbling and golden.",
        yields="Serves 8 to 10",
        servings=8,
        prep_time="25 mins",
        cook_time="60 mins",
        ingredients=[
            RegisteredIngredient("Mixed Low-Carb Veggies (turnips, rutabaga, cauliflower, radishes - diced)", "900 g", "2 lbs", "lbs", 900.0, "For the Parboiled Vegetable Base"),
            RegisteredIngredient("White Vinegar (for parboiling water)", "60 ml", "1/4 cup", "cup", 60.0, "For the Parboiled Vegetable Base"),
            RegisteredIngredient("Diamond Crystal Kosher Salt", "15 g", "1 tbsp", "tbsp", 15.0, "For the Parboiled Vegetable Base"),
            RegisteredIngredient("Yellow Onion (finely diced)", "150 g", "1 cup", "cup", 150.0, "For the Casserole Mixture"),
            RegisteredIngredient("Chicken Broth", "180 ml", "3/4 cup", "cup", 180.0, "For the Scratch Keto Soup"),
            RegisteredIngredient("Heavy Whipping Cream", "120 ml", "1/2 cup", "cup", 120.0, "For the Scratch Keto Soup"),
            RegisteredIngredient("Cream Cheese (softened)", "56 g", "2 oz", "oz", 56.0, "For the Scratch Keto Soup"),
            RegisteredIngredient("Xanthan Gum (thickener)", "1 g", "1/4 tsp", "tsp", 1.0, "For the Scratch Keto Soup"),
            RegisteredIngredient("Onion Powder", "2 g", "1/2 tsp", "tsp", 2.0, "For the Scratch Keto Soup"),
            RegisteredIngredient("Garlic Powder", "2 g", "1/2 tsp", "tsp", 2.0, "For the Scratch Keto Soup"),
            RegisteredIngredient("Full-Fat Sour Cream", "454 g", "1 lb (2 cups)", "cups", 454.0, "For the Casserole Mixture"),
            RegisteredIngredient("Unsalted Butter (melted)", "115 g", "1/2 cup (1 stick)", "stick", 115.0, "For the Casserole Mixture"),
            RegisteredIngredient("Sharp Cheddar Cheese (shredded, divided)", "340 g", "12 oz (3 cups)", "oz", 340.0, "For the Casserole Mixture & Topping"),
            RegisteredIngredient("Crushed Pork Rinds or Potato Flakes (optional crunch)", "30 g", "1/3 cup", "cup", 30.0, "For the Casserole Mixture"),
        ],
        baseline_steps=[
            "Prep the Vegetables: Cut 900 g (2 lbs) mixed low-carb root vegetables (turnips, rutabaga, cauliflower, and radishes) into 1/2-inch small cubes.",
            "Parboil in Acid Bath: Bring a large stockpot of water to a rolling boil. Add 60 ml (1/4 cup) white vinegar and 15 g (1 tbsp) kosher salt. Add the 900 g chopped vegetables and simmer for exactly 5 minutes. Drain thoroughly in a colander, rinse under cold water, and dry on a rimmed baking sheet for 20 minutes (or roast at 300°F / 150°C for 10 minutes to expel surface moisture).",
            "Cook the Keto Cream of Chicken Soup: In a saucepan over medium heat, whisk together 180 ml (3/4 cup) chicken broth, 120 ml (1/2 cup) heavy cream, and 56 g (2 oz) softened cream cheese until smooth and simmering. Stir in 2 g (1/2 tsp) onion powder and 2 g (1/2 tsp) garlic powder. Whisk in 1 g (1/4 tsp) xanthan gum and simmer for 2 to 3 minutes until velvety and lightly thickened; cool slightly.",
            "Mix the Casserole Base: In a large bowl, combine the prepared keto cream soup, 454 g (1 lb) sour cream, 115 g (1/2 cup) melted butter, 255 g (9 oz / approx. 2 1/4 cups) of the shredded cheddar, 30 g (1/3 cup) crushed pork rinds (or potato flakes), 150 g (1 cup) finely diced yellow onion, 3 g salt, and 2 g freshly ground black pepper.",
            "Combine and Dish: Gently fold the thoroughly dried parboiled vegetables into the cheese sauce mixture until uniformly coated. Spread the mixture into a greased 9x13-inch ceramic or glass baking dish.",
            "Cover and Bake: Cover tightly with aluminum foil and bake at 375°F (190°C) for 45 minutes until hot and bubbling throughout.",
            "Broil with Extra Cheese: Remove the foil and scatter the remaining 85 g (3 oz / 3/4 cup) shredded cheddar cheese over the top. Broil on High 6 inches from the heat element for 3 to 5 minutes until the cheese is browned, bubbly, and crisp. Let rest for 10 minutes before serving.",
        ],
        baseline_timing=[
            {"Phase": "Prep & Parboil", "Duration (min)": "15 mins"},
            {"Phase": "Keto Soup & Mixing", "Duration (min)": "10 mins"},
            {"Phase": "Covered Bake", "Duration (min)": "45 mins"},
            {"Phase": "Broil & Rest", "Duration (min)": "15 mins"},
            {"Phase": "Total Time", "Duration (min)": "1 hour 25 mins"},
        ],
        baseline_macros={
            "calories": 420, "protein": 14.0, "fat": 38.0, "carbs": 9.0, "net_carbs": 5.5, "fiber": 3.5, "sodium": 680, "serving_size": 250
        },
        prep_notes=[
            "Thorough drying of the parboiled root vegetables is critical; excess water trapped in turnips or cauliflower will cause the sour cream and cheese emulsion to break into a watery casserole.",
            "Do not skip the white vinegar in the parboiling water; acid strengthens pectin in turnips and rutabaga so they maintain their potato-like dice without collapsing into mush.",
        ],
        chefs_notes=[
            "The Acid-Pectin Hardening Technique: Pectin methyl esterase (PME) enzymes in root vegetables are optimized around low pH. The acidic vinegar bath preserves cell rigidity, giving turnips the uncanny mouthfeel of fork-tender red potatoes.",
            "Cream Cheese + Xanthan Emulsification: Traditional funeral potatoes use canned condensed soup with wheat flour. Cream cheese combined with trace xanthan gum mimics condensed soup body with zero wheat starches.",
        ],
        why_it_works=[
            "Parboiling in vinegar water hardens vegetable cell walls so cubes hold their shape during prolonged baking.",
            "A scratch cream cheese and heavy cream reduction replaces canned condensed soup without artificial thickeners.",
            "Combining melted butter with full-fat sour cream and sharp cheddar creates a rich, break-resistant cheese sauce.",
        ],
        flavor_axes=[
            {"name": "Sweet", "score": 2}, {"name": "Tang", "score": 6}, {"name": "Bitter", "score": 1},
            {"name": "Savory", "score": 9}, {"name": "Umami", "score": 8}, {"name": "Heat", "score": 1}
        ],
        variants={
            "weeknight": VariantData(
                name="weeknight",
                title="30-Minute Skillet Stove-Top Keto Cheesy 'Potatoes'",
                overview="A quick 30-minute stovetop version using riced or finely diced cauliflower and turnips sautéed directly in butter and finished under the broiler.",
                why_it_works=[
                    "Finely dicing vegetables reduces cooking time from 45 minutes down to 10 minutes in a covered skillet.",
                    "Melting cheddar and cream cheese directly in the pan creates an instant cheese sauce without baking dishes."
                ],
                sections={
                    "For the Skillet": [
                        {"name": "Turnips & Cauliflower (small dice)", "qty_metric": "600 g", "qty_imperial": "1.3 lbs", "unit": ""},
                        {"name": "Butter", "qty_metric": "42 g", "qty_imperial": "3 tbsp", "unit": ""},
                        {"name": "Heavy Cream", "qty_metric": "120 ml", "qty_imperial": "1/2 cup", "unit": ""},
                        {"name": "Cream Cheese", "qty_metric": "56 g", "qty_imperial": "2 oz", "unit": ""},
                        {"name": "Sharp Cheddar", "qty_metric": "170 g", "qty_imperial": "1.5 cups", "unit": ""},
                        {"name": "Sour Cream", "qty_metric": "120 ml", "qty_imperial": "1/2 cup", "unit": ""},
                        {"name": "Green Onions (sliced)", "qty_metric": "30 g", "qty_imperial": "1/4 cup", "unit": ""},
                    ]
                },
                steps=[
                    "Melt 42 g butter in a 12-inch cast-iron skillet over medium-high heat. Add 600 g finely diced turnips and cauliflower; sauté 5 minutes.",
                    "Add 60 ml water, cover with lid, and steam 5 minutes until tender. Uncover and cook 2 minutes until dry.",
                    "Stir in 120 ml heavy cream, 56 g cream cheese, 120 ml sour cream, and 115 g cheddar until melted and bubbling.",
                    "Top with remaining 55 g cheddar and 30 g green onions. Broil for 3 minutes until golden and bubbly."
                ],
                timing=[
                    {"Phase": "Skillet Steam", "Duration (min)": "12 mins"},
                    {"Phase": "Cheese Melt & Broil", "Duration (min)": "6 mins"},
                    {"Phase": "Total Time", "Duration (min)": "18 mins"},
                ],
                macros={"calories": 380, "protein": 12.0, "fat": 34.0, "carbs": 8.0, "net_carbs": 5.0, "fiber": 3.0, "sodium": 590, "serving_size": 220}
            ),
            "marriage": VariantData(
                name="marriage",
                title="Smoked Gouda & Brown Butter Cheesy Root Gratin",
                overview="A showstopping holiday gratin blending parboiled root vegetables with nutty browned butter, Dutch smoked Gouda, fresh thyme, and toasted almond crust.",
                why_it_works=[
                    "Browned butter infuses deep caramelized hazelnut aromas throughout the creamy gratin.",
                    "Smoked Gouda adds rich wood-smoke depth that complements earthy turnips."
                ],
                sections={
                    "For the Gratin": [
                        {"name": "Parboiled Low-Carb Veggies", "qty_metric": "900 g", "qty_imperial": "2 lbs", "unit": ""},
                        {"name": "Brown Butter", "qty_metric": "85 g", "qty_imperial": "6 tbsp", "unit": ""},
                        {"name": "Heavy Cream & Sour Cream", "qty_metric": "400 ml", "qty_imperial": "1.7 cups", "unit": ""},
                        {"name": "Smoked Gouda Cheese (shredded)", "qty_metric": "250 g", "qty_imperial": "2.5 cups", "unit": ""},
                        {"name": "Fresh Thyme Leaves", "qty_metric": "4 g", "qty_imperial": "1 tbsp", "unit": ""},
                        {"name": "Crushed Toasted Almonds", "qty_metric": "45 g", "qty_imperial": "1/3 cup", "unit": ""},
                    ]
                },
                steps=[
                    "Parboil 900 g root vegetables in salted vinegar water for 5 minutes; drain and dry thoroughly.",
                    "In a bowl, mix the dried vegetables with 85 g brown butter, 200 ml heavy cream, 200 ml sour cream, 180 g shredded smoked Gouda, and 4 g thyme.",
                    "Transfer to a baking dish. Bake covered at 375°F for 40 minutes.",
                    "Top with 70 g smoked Gouda and 45 g crushed toasted almonds; broil 4 minutes until deeply bronzed."
                ],
                timing=[
                    {"Phase": "Prep & Parboil", "Duration (min)": "15 mins"},
                    {"Phase": "Bake & Broil", "Duration (min)": "45 mins"},
                    {"Phase": "Total Time", "Duration (min)": "60 mins"},
                ],
                macros={"calories": 440, "protein": 15.0, "fat": 39.0, "carbs": 9.0, "net_carbs": 5.2, "fiber": 3.8, "sodium": 640, "serving_size": 250}
            ),
            "keto": VariantData(
                name="keto",
                title="Strict Keto Cheesy 'Potatoes' with Crackling Chicharrón Topping",
                overview="A zero-starch ketogenic casserole topped with golden buttery crushed chicharrones for authentic funeral potato cornflake crunch at under 4.5g net carbs.",
                why_it_works=[
                    "Crushed pork rinds mixed with melted butter replicate the iconic crushed cornflake topping with zero carbs.",
                    "Turnips and cauliflower provide comforting bulk without glycemic spike."
                ],
                sections={
                    "For the Keto Casserole": [
                        {"name": "Turnips & Cauliflower (parboiled & dried)", "qty_metric": "900 g", "qty_imperial": "2 lbs", "unit": ""},
                        {"name": "Keto Cream Soup", "qty_metric": "1 batch", "qty_imperial": "scratch", "unit": ""},
                        {"name": "Sour Cream", "qty_metric": "454 g", "qty_imperial": "1 lb", "unit": ""},
                        {"name": "Melted Butter", "qty_metric": "115 g", "qty_imperial": "1/2 cup", "unit": ""},
                        {"name": "Sharp Cheddar", "qty_metric": "340 g", "qty_imperial": "12 oz", "unit": ""},
                        {"name": "Crushed Pork Rinds (chicharrones)", "qty_metric": "60 g", "qty_imperial": "1 cup", "unit": ""},
                        {"name": "Melted Butter (for topping)", "qty_metric": "28 g", "qty_imperial": "2 tbsp", "unit": ""},
                    ]
                },
                steps=[
                    "Fold 900 g dried parboiled root veggies into the keto cream soup, 454 g sour cream, 115 g melted butter, and 255 g cheddar in a greased baking dish.",
                    "Cover and bake at 375°F for 45 minutes.",
                    "Toss 60 g crushed pork rinds with 28 g melted butter and remaining 85 g cheddar. Scatter across the casserole.",
                    "Broil uncovered for 4 minutes until golden, crackling, and crisp."
                ],
                timing=[
                    {"Phase": "Bake", "Duration (min)": "45 mins"},
                    {"Phase": "Chicharrón Broil", "Duration (min)": "5 mins"},
                    {"Phase": "Total Time", "Duration (min)": "50 mins"},
                ],
                macros={"calories": 450, "protein": 18.0, "fat": 40.0, "carbs": 7.0, "net_carbs": 4.5, "fiber": 2.5, "sodium": 720, "serving_size": 260}
            )
        }
    ),

    "mac_n_cheese": DishDefinition(
        slug="mac_n_cheese",
        title="Single-Pot 3-Ingredient Mac and Cheese",
        overview="The quintessential 15-minute macaroni and cheese that harnesses sodium citrate and starch-saturated pasta water to form an ultra-glossy, break-free emulsion of sharp aged cheddar without making a floury roux.",
        yields="Serves 4 to 6",
        servings=5,
        prep_time="5 mins",
        cook_time="15 mins",
        ingredients=[
            RegisteredIngredient("Elbow Macaroni (or cavatappi)", "454 g", "1 lb", "lb", 454.0, "For the Pasta Base"),
            RegisteredIngredient("Diamond Crystal Kosher Salt (for pasta water)", "15 g", "1 tbsp", "tbsp", 15.0, "For the Pasta Base"),
            RegisteredIngredient("Water (minimal volume)", "1.9 L", "2 quarts", "quarts", 1900.0, "For the Pasta Base"),
            RegisteredIngredient("Unsalted Butter", "114 g", "8 tbsp (1 stick)", "stick", 114.0, "For the Emulsion & Seasoning"),
            RegisteredIngredient("Nutritional Yeast", "12 g", "2 tbsp", "tbsp", 12.0, "For the Emulsion & Seasoning"),
            RegisteredIngredient("Mustard Powder", "3 g", "1 tsp", "tsp", 3.0, "For the Emulsion & Seasoning"),
            RegisteredIngredient("Smoked Paprika", "1.5 g", "1/2 tsp", "tsp", 1.5, "For the Emulsion & Seasoning"),
            RegisteredIngredient("Lactose-Free Whole Milk (e.g. Fairlife®)", "120 ml", "1/2 cup", "cup", 120.0, "For the Emulsion & Seasoning"),
            RegisteredIngredient("Sodium Citrate", "11 g", "2 tsp", "tsp", 11.0, "For the Emulsion & Seasoning"),
            RegisteredIngredient("American Cheese (processed melt slice)", "28 g", "1 slice", "slice", 28.0, "For the Cheese Emulsion"),
            RegisteredIngredient("High-Quality Sharp Cheddar Cheese (grated from block)", "225 g", "8 oz (2 cups)", "cups", 225.0, "For the Cheese Emulsion"),
            RegisteredIngredient("Freshly Ground Black Pepper", "1 g", "1/2 tsp", "tsp", 1.0, "For Finishing"),
        ],
        baseline_steps=[
            "Fill a large pot or Dutch oven with 1.9 L (2 quarts) water, add 15 g (1 tbsp) kosher salt, and bring to a rolling boil over high heat.",
            "Add 454 g (1 lb) elbow macaroni and cook, stirring occasionally, for 8 to 9 minutes until just al dente. Drain into a colander, reserving 120 ml (1/2 cup) of the cloudy, starchy pasta water.",
            "Return the hot pot to low heat. Melt 114 g (8 tbsp / 1 stick) unsalted butter until foaming.",
            "Add 12 g (2 tbsp) nutritional yeast, 3 g (1 tsp) mustard powder, and 1.5 g (1/2 tsp) smoked paprika to the foaming butter. Whisk constantly for 30 to 45 seconds until the spices bloom into a fragrant, aromatic paste.",
            "Pour in 120 ml (1/2 cup) Fairlife® whole milk and 60 ml of the reserved pasta cooking water; whisk vigorously to combine.",
            "Bring the liquid to a gentle simmer, then sprinkle in 11 g (2 tsp) sodium citrate. Whisk continuously for 30 seconds until the salt crystals are completely dissolved.",
            "Turn heat to the lowest setting (or remove from heat). Add the 28 g (1 slice) American cheese and 225 g (8 oz) freshly shredded sharp cheddar in three gradual additions, whisking smoothly after each addition until a glossy, silk-smooth cheese emulsion forms. Do not allow the sauce to boil.",
            "Dump the cooked macaroni into the pot. Fold gently with a silicone spatula for 1 minute until every noodle is coated in a molten cheese blanket. If too thick, loosen with remaining pasta water. Season with freshly ground black pepper and serve immediately.",
        ],
        baseline_timing=[
            {"Phase": "Pasta Cook", "Duration (min)": "9 mins"},
            {"Phase": "Butter & Spice Bloom", "Duration (min)": "2 mins"},
            {"Phase": "Citrate Emulsion & Fold", "Duration (min)": "4 mins"},
            {"Phase": "Total Time", "Duration (min)": "15 mins"},
        ],
        baseline_macros={
            "calories": 590, "protein": 22.0, "fat": 34.0, "carbs": 52.0, "net_carbs": 49.0, "fiber": 3.0, "sodium": 780, "serving_size": 280
        },
        prep_notes=[
            "Grate the sharp cheddar fresh from a block; pre-shredded bagged cheese is coated in potato starch and cellulose which inhibits silky melting even with sodium citrate.",
            "Do not drain the pasta with excessive rinsing; the concentrated surface starches clinging to the noodles bond directly with the cheese emulsion.",
        ],
        chefs_notes=[
            "The Sodium Citrate Mechanism: Aged cheddar has undergone protein proteolysis, making it prone to breaking into oily grease and grainy curd when heated. Sodium citrate acts as an ion-exchange emulsifier, replacing calcium ions in cheese casein micelles with sodium so proteins untangle and trap fat and water in a silky emulsion.",
            "American Cheese as Safety Net: A single slice of American cheese contains natural sodium citrate and sodium phosphate, reinforcing the emulsion for zero-fail stability.",
        ],
        why_it_works=[
            "Sodium citrate alters casein protein polarity, preventing sharp cheddar from separating into oil and rubbery curds.",
            "Blooming mustard powder and smoked paprika in foaming butter releases fat-soluble flavor compounds before milk is added.",
            "Starchy pasta cooking water provides natural amylase bonds that help the cheese sauce cling tightly to noodles.",
        ],
        flavor_axes=[
            {"name": "Sweet", "score": 2}, {"name": "Tang", "score": 4}, {"name": "Bitter", "score": 1},
            {"name": "Savory", "score": 9}, {"name": "Umami", "score": 9}, {"name": "Heat", "score": 2}
        ],
        variants={
            "weeknight": VariantData(
                name="weeknight",
                title="10-Minute Evaporated Milk Single-Pot Mac and Cheese",
                overview="Kenji's legendary 3-ingredient stovetop mac: pasta boiled in just enough water to absorb, followed by evaporated milk and sharp cheddar for a 10-minute dinner.",
                why_it_works=[
                    "Cooking pasta in minimal water concentrates gelatinized starch directly in the pot without draining.",
                    "Concentrated milk proteins in evaporated milk hold melted cheddar in suspension without added roux."
                ],
                sections={
                    "For the Single Pot": [
                        {"name": "Elbow Macaroni", "qty_metric": "454 g", "qty_imperial": "1 lb", "unit": ""},
                        {"name": "Water", "qty_metric": "950 ml", "qty_imperial": "4 cups (just to cover)", "unit": ""},
                        {"name": "Evaporated Milk", "qty_metric": "350 ml", "qty_imperial": "1 can (12 oz)", "unit": ""},
                        {"name": "Sharp Cheddar Cheese (shredded)", "qty_metric": "340 g", "qty_imperial": "12 oz (3 cups)", "unit": ""},
                        {"name": "Kosher Salt & Black Pepper", "qty_metric": "5 g", "qty_imperial": "to taste", "unit": ""},
                    ]
                },
                steps=[
                    "Place 454 g macaroni in a pot and cover with 950 ml cold water with 1 tsp salt. Bring to a boil, stirring constantly, until water is almost completely absorbed (approx. 7 minutes).",
                    "Pour in 350 ml evaporated milk and bring to a simmer.",
                    "Remove from heat and stir in 340 g shredded cheddar cheese until completely melted into a glossy sauce. Season with black pepper and serve immediately."
                ],
                timing=[
                    {"Phase": "Pasta Boil", "Duration (min)": "7 mins"},
                    {"Phase": "Milk & Cheese Fold", "Duration (min)": "3 mins"},
                    {"Phase": "Total Time", "Duration (min)": "10 mins"},
                ],
                macros={"calories": 580, "protein": 24.0, "fat": 28.0, "carbs": 56.0, "net_carbs": 53.0, "fiber": 3.0, "sodium": 690, "serving_size": 270}
            ),
            "marriage": VariantData(
                name="marriage",
                title="Baked Fontina, Gruyère & Crispy Panko Macaroni Gratin",
                overview="An elevated dinner-party mac and cheese combining sharp white cheddar, nutty Gruyère, and Italian Fontina, topped with browned butter panko breadcrumbs and fresh thyme.",
                why_it_works=[
                    "Blending alpine Gruyère with earthy Fontina creates complex fondue-like melting and depth.",
                    "Browned butter panko crust provides audible, crackling textural contrast to the molten interior."
                ],
                sections={
                    "For the Macaroni": [
                        {"name": "Cavatappi Pasta", "qty_metric": "454 g", "qty_imperial": "1 lb", "unit": ""},
                        {"name": "Gruyère & Fontina Cheese", "qty_metric": "300 g", "qty_imperial": "10 oz", "unit": ""},
                        {"name": "Sharp White Cheddar", "qty_metric": "150 g", "qty_imperial": "5 oz", "unit": ""},
                        {"name": "Whole Milk & Heavy Cream", "qty_metric": "360 ml", "qty_imperial": "1.5 cups", "unit": ""},
                        {"name": "Sodium Citrate", "qty_metric": "11 g", "qty_imperial": "2 tsp", "unit": ""},
                    ],
                    "For the Brown Butter Panko Crust": [
                        {"name": "Panko Breadcrumbs", "qty_metric": "60 g", "qty_imperial": "1 cup", "unit": ""},
                        {"name": "Unsalted Butter (browned)", "qty_metric": "42 g", "qty_imperial": "3 tbsp", "unit": ""},
                        {"name": "Fresh Thyme Leaves", "qty_metric": "3 g", "qty_imperial": "1 tsp", "unit": ""},
                    ]
                },
                steps=[
                    "Cook 454 g cavatappi in salted water until al dente; drain.",
                    "In the pot, heat 360 ml milk/cream and dissolve 11 g sodium citrate. Melt in 300 g Gruyère/Fontina and 150 g sharp white cheddar.",
                    "Fold in cooked pasta and transfer to a baking dish.",
                    "Toast 60 g panko in 42 g browned butter with 3 g thyme for 2 minutes. Scatter over the pasta and broil for 3 minutes until deeply golden."
                ],
                timing=[
                    {"Phase": "Pasta & Cheese", "Duration (min)": "14 mins"},
                    {"Phase": "Crust & Broil", "Duration (min)": "6 mins"},
                    {"Phase": "Total Time", "Duration (min)": "20 mins"},
                ],
                macros={"calories": 640, "protein": 26.0, "fat": 38.0, "carbs": 58.0, "net_carbs": 55.0, "fiber": 3.0, "sodium": 790, "serving_size": 290}
            ),
            "keto": VariantData(
                name="keto",
                title="Keto Single-Pot Cauliflower 'Mac' & Sharp Cheddar Cheese",
                overview="A zero-grain ketogenic comfort dish substituting macaroni with steam-roasted cauliflower florets coated in the exact same sodium-citrate sharp cheddar emulsion at under 4g net carbs.",
                why_it_works=[
                    "Sodium citrate creates the identical velvety cheese blanket around cauliflower without flour or starch.",
                    "Roasting cauliflower until dry prevents water from diluting the rich cheddar sauce."
                ],
                sections={
                    "For the Keto Mac": [
                        {"name": "Cauliflower Florets (cut small)", "qty_metric": "700 g", "qty_imperial": "5 cups", "unit": ""},
                        {"name": "Butter", "qty_metric": "56 g", "qty_imperial": "4 tbsp", "unit": ""},
                        {"name": "Heavy Cream", "qty_metric": "120 ml", "qty_imperial": "1/2 cup", "unit": ""},
                        {"name": "Sodium Citrate", "qty_metric": "8 g", "qty_imperial": "1.5 tsp", "unit": ""},
                        {"name": "Sharp Cheddar Cheese (shredded)", "qty_metric": "225 g", "qty_imperial": "8 oz", "unit": ""},
                        {"name": "Nutritional Yeast & Mustard Powder", "qty_metric": "15 g", "qty_imperial": "spices", "unit": ""},
                        {"name": "Crushed Chicharrones (pork rinds)", "qty_metric": "30 g", "qty_imperial": "1/2 cup", "unit": ""},
                    ]
                },
                steps=[
                    "Steam or roast 700 g cauliflower florets until tender-crisp; dry thoroughly with paper towels.",
                    "In a pot over low heat, melt 56 g butter with 15 g nutritional yeast and mustard powder. Pour in 120 ml heavy cream and whisk in 8 g sodium citrate until dissolved.",
                    "Whisk in 225 g sharp cheddar until silky and smooth.",
                    "Fold the cauliflower into the cheese sauce. Transfer to a dish, top with 30 g crushed pork rinds, and broil 2 minutes until crisp."
                ],
                timing=[
                    {"Phase": "Cauliflower Prep", "Duration (min)": "10 mins"},
                    {"Phase": "Sauce & Broil", "Duration (min)": "6 mins"},
                    {"Phase": "Total Time", "Duration (min)": "16 mins"},
                ],
                macros={"calories": 420, "protein": 18.0, "fat": 36.0, "carbs": 8.0, "net_carbs": 4.2, "fiber": 3.8, "sodium": 690, "serving_size": 240}
            )
        }
    ),

    "mexican_street_corn_salad": DishDefinition(
        slug="mexican_street_corn_salad",
        title="Miso-Butter Esquites (Mexican Street Corn Salad)",
        overview="A high-heat cast-iron esquites technique searing sweet corn kernels in nutty brown butter, deglazed with savory white miso paste, tossed with creamy mayo, cotija cheese, fresh lime juice, and smoked chili powder.",
        yields="Serves 6",
        servings=6,
        prep_time="10 mins",
        cook_time="15 mins",
        ingredients=[
            RegisteredIngredient("Unsalted Butter", "56 g", "4 tbsp (1/2 stick)", "stick", 56.0, "For the Corn Sear"),
            RegisteredIngredient("Sweet Corn Kernels (frozen or fresh)", "600 g", "4 cups", "cups", 600.0, "For the Corn Sear"),
            RegisteredIngredient("White Onion (finely chopped)", "150 g", "1 medium", "onion", 150.0, "For the Corn Sear"),
            RegisteredIngredient("Diamond Crystal Kosher Salt", "3 g", "1/2 tsp", "tsp", 3.0, "For the Corn Sear"),
            RegisteredIngredient("White Miso Paste", "15 g", "1 tbsp", "tbsp", 15.0, "For the Umami Dressing"),
            RegisteredIngredient("Mayonnaise", "60 ml", "1/4 cup", "cup", 60.0, "For the Umami Dressing"),
            RegisteredIngredient("Mexican Crema or Sour Cream", "60 ml", "1/4 cup", "cup", 60.0, "For the Umami Dressing"),
            RegisteredIngredient("Fresh Lime Juice", "15 ml", "1 tbsp", "tbsp", 15.0, "For the Umami Dressing"),
            RegisteredIngredient("Cotija Cheese (crumbled)", "60 g", "1/2 cup", "cup", 60.0, "For Finishing & Garnish"),
            RegisteredIngredient("Scallions (finely sliced)", "30 g", "1/4 cup", "cup", 30.0, "For Finishing & Garnish"),
            RegisteredIngredient("Fresh Cilantro (finely chopped)", "15 g", "1/4 cup", "cup", 15.0, "For Finishing & Garnish"),
            RegisteredIngredient("Ancho Chili Powder or Smoked Paprika", "3 g", "1 tsp", "tsp", 3.0, "For Finishing & Garnish"),
        ],
        baseline_steps=[
            "Heat a 12-inch heavy cast-iron skillet over high heat until smoking hot.",
            "Add 28 g (2 tbsp) of the unsalted butter to the skillet. Once foaming, dump in 600 g (4 cups) sweet corn kernels and 3 g (1/2 tsp) kosher salt.",
            "Spread the corn in an even layer and cook undisturbed for 3 to 4 minutes until deeply blistered and charred on the bottom. Stir and cook for another 3 minutes until charred all over.",
            "Push the corn to the perimeter of the skillet. Add the remaining 28 g (2 tbsp) butter to the center along with 150 g (1 medium finely chopped) white onion. Cook the onion for 3 minutes until softened and translucent, then incorporate with the corn.",
            "In a small mixing bowl, whisk together 15 g (1 tbsp) white miso paste, 60 ml (1/4 cup) mayonnaise, 60 ml (1/4 cup) Mexican crema, and 15 ml (1 tbsp) fresh lime juice until smooth and creamy.",
            "Remove the skillet from the heat. Pour the miso-crema dressing directly over the warm corn in the skillet, folding thoroughly to coat every kernel in a silky, savory glaze.",
            "Transfer to a wide serving bowl. Scatter 60 g (1/2 cup) crumbled cotija cheese, 30 g (1/4 cup) sliced scallions, and 15 g (1/4 cup) chopped cilantro across the top. Dust with 3 g (1 tsp) ancho chili powder and serve warm with lime wedges.",
        ],
        baseline_timing=[
            {"Phase": "Corn High-Heat Char", "Duration (min)": "7 mins"},
            {"Phase": "Onion Sauté", "Duration (min)": "3 mins"},
            {"Phase": "Miso Dressing Fold", "Duration (min)": "2 mins"},
            {"Phase": "Total Time", "Duration (min)": "12 mins"},
        ],
        baseline_macros={
            "calories": 280, "protein": 6.0, "fat": 19.0, "carbs": 26.0, "net_carbs": 22.0, "fiber": 4.0, "sodium": 490, "serving_size": 170
        },
        prep_notes=[
            "If using frozen corn, thaw and pat thoroughly dry with paper towels; wet corn will steam rather than sear and char in hot butter.",
            "Cast iron is essential; standard non-stick skillets cannot reach the blistering temperature required for true street-cart Maillard char.",
        ],
        chefs_notes=[
            "White Miso Secret: Traditional Mexican street corn relies on cotija and lime. Whisking sweet white miso into the mayonnaise introduces fermented glutamates that amplify the natural sweetness of charred corn without asserting a Japanese flavor profile.",
            "Brown Butter Foundation: Allowing the butter to foam and brown in the skillet before adding the onions coats the corn kernels in nutty lactones.",
        ],
        why_it_works=[
            "Blistering corn undisturbed in high-heat cast iron triggers intense Maillard caramelization.",
            "White miso paste provides fermented savory depth that enhances dairy richness.",
            "Finishing off-heat preserves the fresh lime acidity and prevents mayonnaise from breaking into grease.",
        ],
        flavor_axes=[
            {"name": "Sweet", "score": 7}, {"name": "Tang", "score": 6}, {"name": "Bitter", "score": 2},
            {"name": "Savory", "score": 8}, {"name": "Umami", "score": 9}, {"name": "Heat", "score": 4}
        ],
        variants={
            "weeknight": VariantData(
                name="weeknight",
                title="10-Minute Skillet Corn & Cotija Bowl",
                overview="A streamlined 10-minute esquites side dish using canned or frozen corn sautéed in butter with chili powder and cotija.",
                why_it_works=[
                    "High-heat skillet browning cooks frozen corn in minutes without advance prep.",
                    "Stirring mayo, lime, and cheese directly into the skillet eliminates extra mixing bowls."
                ],
                sections={
                    "For the Quick Skillet": [
                        {"name": "Frozen Sweet Corn", "qty_metric": "600 g", "qty_imperial": "4 cups", "unit": ""},
                        {"name": "Butter", "qty_metric": "42 g", "qty_imperial": "3 tbsp", "unit": ""},
                        {"name": "Mayonnaise", "qty_metric": "60 ml", "qty_imperial": "1/4 cup", "unit": ""},
                        {"name": "Lime Juice", "qty_metric": "15 ml", "qty_imperial": "1 tbsp", "unit": ""},
                        {"name": "Chili Powder", "qty_metric": "3 g", "qty_imperial": "1 tsp", "unit": ""},
                        {"name": "Cotija Cheese (crumbled)", "qty_metric": "60 g", "qty_imperial": "1/2 cup", "unit": ""},
                    ]
                },
                steps=[
                    "Melt 42 g butter in a skillet over high heat. Add 600 g corn and cook for 6 minutes until blistered.",
                    "Remove from heat. Stir in 60 ml mayonnaise, 15 ml lime juice, and 3 g chili powder.",
                    "Top with 60 g crumbled cotija cheese and serve hot."
                ],
                timing=[
                    {"Phase": "Skillet Char", "Duration (min)": "6 mins"},
                    {"Phase": "Season & Serve", "Duration (min)": "2 mins"},
                    {"Phase": "Total Time", "Duration (min)": "8 mins"},
                ],
                macros={"calories": 260, "protein": 5.0, "fat": 17.0, "carbs": 25.0, "net_carbs": 21.0, "fiber": 4.0, "sodium": 410, "serving_size": 160}
            ),
            "marriage": VariantData(
                name="marriage",
                title="Charred Fresh Sweet Corn & Black Truffle Esquites",
                overview="A luxury restaurant adaptation featuring fresh corn cut from the cob, charred in duck fat, tossed with black truffle butter, aged Cotija, and micro-cilantro.",
                why_it_works=[
                    "Fresh corn off the cob bursts with natural milk that caramelizes into a deeper crust than frozen.",
                    "Earthy black truffle butter marries with roasted sweet corn for decadent savory complexity."
                ],
                sections={
                    "For the Luxury Esquites": [
                        {"name": "Fresh Sweet Corn (cut from cob)", "qty_metric": "600 g", "qty_imperial": "4 ears", "unit": ""},
                        {"name": "Duck Fat or Truffle Butter", "qty_metric": "42 g", "qty_imperial": "3 tbsp", "unit": ""},
                        {"name": "White Miso Paste", "qty_metric": "15 g", "qty_imperial": "1 tbsp", "unit": ""},
                        {"name": "Crème Fraîche", "qty_metric": "60 ml", "qty_imperial": "1/4 cup", "unit": ""},
                        {"name": "Aged Cotija Cheese", "qty_metric": "60 g", "qty_imperial": "1/2 cup", "unit": ""},
                        {"name": "Black Truffle Oil", "qty_metric": "5 ml", "qty_imperial": "1 tsp", "unit": ""},
                    ]
                },
                steps=[
                    "Heat duck fat in cast iron until smoking. Add fresh sweet corn and char 5 minutes.",
                    "Whisk white miso into crème fraîche with lime juice and truffle oil.",
                    "Fold into the charred corn off heat. Top with aged Cotija and serve immediately."
                ],
                timing=[
                    {"Phase": "Char Corn", "Duration (min)": "5 mins"},
                    {"Phase": "Finish", "Duration (min)": "3 mins"},
                    {"Phase": "Total Time", "Duration (min)": "8 mins"},
                ],
                macros={"calories": 310, "protein": 6.0, "fat": 22.0, "carbs": 26.0, "net_carbs": 22.0, "fiber": 4.0, "sodium": 460, "serving_size": 170}
            ),
            "keto": VariantData(
                name="keto",
                title="Keto Charred Cauliflower & Green Bean Esquites",
                overview="A zero-corn low-carb street salad swapping sweet corn for riced cauliflower and blistered chopped green beans, delivering authentic esquites flavors at under 4g net carbs.",
                why_it_works=[
                    "Blistering cauliflower and green beans replicates the caramelized sweetness and pop of corn kernels.",
                    "Miso butter, crema, and cotija provide full street-cart richness with zero grain starches."
                ],
                sections={
                    "For the Keto Esquites": [
                        {"name": "Riced Cauliflower", "qty_metric": "400 g", "qty_imperial": "3 cups", "unit": ""},
                        {"name": "Green Beans (chopped small)", "qty_metric": "200 g", "qty_imperial": "1.5 cups", "unit": ""},
                        {"name": "Butter", "qty_metric": "56 g", "qty_imperial": "4 tbsp", "unit": ""},
                        {"name": "Mayonnaise & Crema", "qty_metric": "120 ml", "qty_imperial": "1/2 cup total", "unit": ""},
                        {"name": "White Miso Paste", "qty_metric": "10 g", "qty_imperial": "2 tsp", "unit": ""},
                        {"name": "Cotija Cheese & Ancho Chili", "qty_metric": "60 g", "qty_imperial": "garnish", "unit": ""},
                    ]
                },
                steps=[
                    "Melt 56 g butter in a hot cast-iron skillet. Add 400 g riced cauliflower and 200 g chopped green beans; sear over high heat for 6 minutes until charred.",
                    "Whisk 10 g miso into 120 ml mayo/crema with lime juice.",
                    "Fold into the hot vegetables off heat. Garnish with 60 g cotija, cilantro, and ancho chili powder."
                ],
                timing=[
                    {"Phase": "Skillet Char", "Duration (min)": "6 mins"},
                    {"Phase": "Fold & Garnish", "Duration (min)": "2 mins"},
                    {"Phase": "Total Time", "Duration (min)": "8 mins"},
                ],
                macros={"calories": 240, "protein": 5.0, "fat": 22.0, "carbs": 7.0, "net_carbs": 3.8, "fiber": 3.2, "sodium": 480, "serving_size": 160}
            )
        }
    ),

    "roasted_carrots_with_harrissa_and_maple": DishDefinition(
        slug="roasted_carrots_with_harrissa_and_maple",
        title="Maple-Lacquered Harissa Roasted Carrots",
        overview="Carrots parboiled in salted water and steam-dried to concentrate natural sugars, tossed in a fiery harissa and maple syrup reduction, roasted until blistered and caramelized, served over cool salted crème fraîche.",
        yields="Serves 4 to 6",
        servings=5,
        prep_time="20 mins",
        cook_time="45 mins",
        ingredients=[
            RegisteredIngredient("Medium Carrots (unpeeled, trimmed, quartered lengthwise)", "900 g", "2 lbs", "lbs", 900.0, "For the Parboiled Carrots"),
            RegisteredIngredient("Diamond Crystal Kosher Salt (for blanching water)", "15 g", "1 tbsp", "tbsp", 15.0, "For the Parboiled Carrots"),
            RegisteredIngredient("Harissa Paste", "30 ml", "2 tbsp", "tbsp", 30.0, "For the Harissa-Maple Lacquer"),
            RegisteredIngredient("Pure Maple Syrup", "30 ml", "2 tbsp", "tbsp", 30.0, "For the Harissa-Maple Lacquer"),
            RegisteredIngredient("Extra-Virgin Olive Oil", "60 ml", "1/4 cup", "cup", 55.0, "For the Harissa-Maple Lacquer"),
            RegisteredIngredient("Ground Cumin", "2.5 g", "1/2 tsp", "tsp", 2.5, "For the Harissa-Maple Lacquer"),
            RegisteredIngredient("Freshly Ground Black Pepper", "2.5 g", "1/2 tsp", "tsp", 2.5, "For the Harissa-Maple Lacquer"),
            RegisteredIngredient("Crème Fraîche or Greek Yogurt", "60 ml", "1/4 cup", "cup", 60.0, "For Plating & Garnish"),
            RegisteredIngredient("Fresh Cilantro (finely chopped)", "10 g", "2 tbsp", "tbsp", 10.0, "For Plating & Garnish"),
        ],
        baseline_steps=[
            "Preheat your oven to 190°C / 375°F. Line a large rimmed baking sheet with aluminum foil.",
            "Prepare 900 g (2 lbs) carrots by quartering them lengthwise into 3-inch segments. Place them in a large pot of heavily salted water (15 g salt). Bring to a rolling boil and simmer for 5 minutes until barely knife-tender.",
            "CRITICAL DRYING STEP: Drain the carrots in a colander and let them sit for 5 minutes. The residual surface heat will evaporate exterior moisture, allowing the glaze to adhere tightly.",
            "In a large bowl, whisk together 30 ml (2 tbsp) harissa paste, 30 ml (2 tbsp) pure maple syrup, 60 ml (1/4 cup) olive oil, 2.5 g (1/2 tsp) ground cumin, and 2.5 g (1/2 tsp) black pepper.",
            "Transfer half of this harissa-maple mixture (approx. 60 ml) into a small container and reserve for the final tableside drizzle.",
            "Toss the dried carrots in the remaining mixture in the large bowl until fully and evenly coated.",
            "Spread the carrots across the foil-lined baking sheet in a single layer. Roast for 40 minutes at 375°F (190°C), tossing once halfway through, until the maple syrup reduces into a dark, sticky lacquer and the edges are caramelized.",
            "While roasting, season 60 ml (1/4 cup) crème fraîche with a pinch of sea salt.",
            "Plating: Spread the chilled salted crème fraîche in a generous swath across a serving platter. Pile the steaming hot carrots over the cream, drizzle with the reserved harissa-maple sauce, and scatter 10 g (2 tbsp) chopped fresh cilantro over the top. Serve immediately.",
        ],
        baseline_timing=[
            {"Phase": "Parboil & Steam Dry", "Duration (min)": "10 mins"},
            {"Phase": "Glaze Prep", "Duration (min)": "5 mins"},
            {"Phase": "Oven Roast & Lacquer", "Duration (min)": "40 mins"},
            {"Phase": "Total Time", "Duration (min)": "55 mins"},
        ],
        baseline_macros={
            "calories": 220, "protein": 2.0, "fat": 14.0, "carbs": 24.0, "net_carbs": 19.0, "fiber": 5.0, "sodium": 320, "serving_size": 200
        },
        prep_notes=[
            "Do not peel the carrots; gentle scrubbing preserves the nutrient-dense skin that browns and wrinkles into a caramelized crust.",
            "Allow the carrots to steam dry thoroughly in the colander; putting wet vegetables into the oil-maple glaze will cause steaming instead of lacquering in the oven.",
        ],
        chefs_notes=[
            "The Split-Glaze Secret: Tossing half the glaze before roasting caramelizes the sugars into a chewy lacquer, while drizzling the unroasted half over the finished dish provides bright raw harissa chili punch.",
            "Crème Fraîche Temperature Contrast: Spreading cold crème fraîche on the platter under the sizzling roasted carrots creates an exquisite hot-and-cold mouthfeel while taming spicy capsaicin.",
        ],
        why_it_works=[
            "Parboiling initiates starch gelatinization, ensuring carrots are tender to the core in 40 minutes of roasting.",
            "Steam-drying concentrates natural fructose on the surface for deep Maillard browning.",
            "Combining North African harissa with North American maple syrup creates sweet-spicy synergy.",
        ],
        flavor_axes=[
            {"name": "Sweet", "score": 8}, {"name": "Tang", "score": 4}, {"name": "Bitter", "score": 2},
            {"name": "Savory", "score": 7}, {"name": "Umami", "score": 7}, {"name": "Heat", "score": 6}
        ],
        variants={
            "weeknight": VariantData(
                name="weeknight",
                title="20-Minute High-Heat Pan-Glazed Harissa Carrots",
                overview="A fast stovetop glaze technique searing coin-cut carrots in olive oil and simmering in maple-harissa glaze in 20 minutes.",
                why_it_works=[
                    "Thin diagonal coins cook through in 10 minutes on the stovetop without boiling pots.",
                    "Glazing directly in a skillet concentrates maple syrup rapidly into a sticky coating."
                ],
                sections={
                    "For the Skillet Carrots": [
                        {"name": "Carrots (sliced diagonal 1/2-inch)", "qty_metric": "600 g", "qty_imperial": "1.3 lbs", "unit": ""},
                        {"name": "Olive Oil", "qty_metric": "30 ml", "qty_imperial": "2 tbsp", "unit": ""},
                        {"name": "Harissa Paste", "qty_metric": "30 ml", "qty_imperial": "2 tbsp", "unit": ""},
                        {"name": "Maple Syrup", "qty_metric": "30 ml", "qty_imperial": "2 tbsp", "unit": ""},
                        {"name": "Water or Stock", "qty_metric": "60 ml", "qty_imperial": "1/4 cup", "unit": ""},
                        {"name": "Greek Yogurt or Crema", "qty_metric": "60 ml", "qty_imperial": "1/4 cup", "unit": ""},
                    ]
                },
                steps=[
                    "Heat 30 ml olive oil in a skillet. Add 600 g sliced carrots and sauté 4 minutes until browned.",
                    "Add 60 ml water, cover, and steam 6 minutes until tender. Uncover and boil away liquid.",
                    "Stir in 30 ml harissa paste and 30 ml maple syrup; glaze over medium heat for 3 minutes until sticky and glossy.",
                    "Serve over 60 ml Greek yogurt."
                ],
                timing=[
                    {"Phase": "Sauté & Steam", "Duration (min)": "12 mins"},
                    {"Phase": "Pan Glaze", "Duration (min)": "3 mins"},
                    {"Phase": "Total Time", "Duration (min)": "15 mins"},
                ],
                macros={"calories": 190, "protein": 3.0, "fat": 9.0, "carbs": 26.0, "net_carbs": 21.0, "fiber": 5.0, "sodium": 280, "serving_size": 180}
            ),
            "marriage": VariantData(
                name="marriage",
                title="Pomegranate & Pistachio Lacquered Harissa Heritage Carrots",
                overview="An opulent feast presentation featuring roasted rainbow heirloom carrots lacquered with harissa and maple, finished with tart pomegranate molasses, toasted pistachios, and labneh.",
                why_it_works=[
                    "Pomegranate molasses adds intense ruby acidity that balances sweet roasted heirloom carrots.",
                    "Toasted green pistachios provide luxurious crunch and Middle Eastern elegance."
                ],
                sections={
                    "For the Heritage Carrots": [
                        {"name": "Heirloom Rainbow Carrots", "qty_metric": "900 g", "qty_imperial": "2 lbs", "unit": ""},
                        {"name": "Harissa & Maple Glaze", "qty_metric": "60 ml", "qty_imperial": "1/4 cup", "unit": ""},
                        {"name": "Pomegranate Molasses", "qty_metric": "15 ml", "qty_imperial": "1 tbsp", "unit": ""},
                        {"name": "Thick Labneh or Whipped Feta", "qty_metric": "120 ml", "qty_imperial": "1/2 cup", "unit": ""},
                        {"name": "Roasted Pistachios (chopped)", "qty_metric": "30 g", "qty_imperial": "1/4 cup", "unit": ""},
                        {"name": "Pomegranate Arils", "qty_metric": "30 g", "qty_imperial": "1/4 cup", "unit": ""},
                    ]
                },
                steps=[
                    "Parboil and steam-dry 900 g rainbow carrots; toss with harissa-maple glaze.",
                    "Roast at 375°F for 40 minutes until lacquered and caramelized.",
                    "Spread 120 ml labneh over a platter. Top with hot carrots, drizzle with 15 ml pomegranate molasses, and scatter 30 g pistachios and 30 g pomegranate arils."
                ],
                timing=[
                    {"Phase": "Roast", "Duration (min)": "45 mins"},
                    {"Phase": "Plating", "Duration (min)": "5 mins"},
                    {"Phase": "Total Time", "Duration (min)": "50 mins"},
                ],
                macros={"calories": 260, "protein": 5.0, "fat": 15.0, "carbs": 29.0, "net_carbs": 23.0, "fiber": 6.0, "sodium": 340, "serving_size": 220}
            ),
            "keto": VariantData(
                name="keto",
                title="Keto Harissa & Brown Butter Roasted Rainbow Radishes",
                overview="A low-carb adaptation swapping high-sugar carrots and maple for tender roasted radishes and turnips tossed in harissa and brown butter at under 4g net carbs.",
                why_it_works=[
                    "Roasting radishes eliminates peppery bite and develops sweet, juicy potato-like flesh.",
                    "Brown butter and harissa paste provide rich caramelized flavor with zero sugar or syrups."
                ],
                sections={
                    "For the Keto Roast": [
                        {"name": "Radishes & Baby Turnips (halved)", "qty_metric": "800 g", "qty_imperial": "1.7 lbs", "unit": ""},
                        {"name": "Brown Butter", "qty_metric": "56 g", "qty_imperial": "4 tbsp", "unit": ""},
                        {"name": "Harissa Paste", "qty_metric": "30 ml", "qty_imperial": "2 tbsp", "unit": ""},
                        {"name": "Allulose or Monk Fruit Sweetener", "qty_metric": "15 g", "qty_imperial": "1 tbsp", "unit": ""},
                        {"name": "Crème Fraîche", "qty_metric": "60 ml", "qty_imperial": "1/4 cup", "unit": ""},
                    ]
                },
                steps=[
                    "Toss 800 g halved radishes and turnips with 56 g brown butter, 30 ml harissa paste, and 15 g allulose.",
                    "Roast on a baking sheet at 400°F (200°C) for 30 minutes until tender and caramelized.",
                    "Serve over 60 ml salted crème fraîche with fresh cilantro."
                ],
                timing=[
                    {"Phase": "Toss & Roast", "Duration (min)": "30 mins"},
                    {"Phase": "Serve", "Duration (min)": "2 mins"},
                    {"Phase": "Total Time", "Duration (min)": "32 mins"},
                ],
                macros={"calories": 180, "protein": 2.0, "fat": 16.0, "carbs": 6.0, "net_carbs": 3.5, "fiber": 2.5, "sodium": 310, "serving_size": 180}
            )
        }
    )
}
