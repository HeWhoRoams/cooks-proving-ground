"""
Group C Recipe Definitions:
9. sausage_crust_scrambled_egg_pizza
10. southern_collard_greens_with_bacon_optional_smoked_stems
11. supreme_meatloaf
12. thai_peanut_wing_sauce
13. vietnamese_brussel_sprouts
"""

from typing import Dict
from scripts.recipe_data import DishDefinition, RegisteredIngredient, VariantData

GROUP_C: Dict[str, DishDefinition] = {
    "sausage_crust_scrambled_egg_pizza": DishDefinition(
        slug="sausage_crust_scrambled_egg_pizza",
        title="Sausage Crust & Scrambled Egg Pizza",
        overview="A gluten-free, high-protein breakfast pizza featuring an inverted, par-broiled breakfast pork sausage base, topped with custardy soft-scrambled American cheese eggs and bubbling shredded Colby-Jack.",
        yields="Serves 6",
        servings=6,
        prep_time="15 mins",
        cook_time="40 mins",
        ingredients=[
            RegisteredIngredient("Breakfast Pork Sausage (bulk)", "907 g", "2 lbs", "lbs", 907.0, "For the Sausage Crust"),
            RegisteredIngredient("Large Eggs", "8 large", "8 eggs", "eggs", 400.0, "For the Soft Scramble"),
            RegisteredIngredient("American Cheese (sliced, torn)", "85 g", "3 slices", "slices", 85.0, "For the Soft Scramble"),
            RegisteredIngredient("Heavy Cream", "60 ml", "1/4 cup", "cup", 60.0, "For the Soft Scramble"),
            RegisteredIngredient("Kosher Salt", "2.5 g", "1/2 tsp", "tsp", 2.5, "For the Soft Scramble"),
            RegisteredIngredient("Black Pepper & Garlic Powder", "2.5 g", "1/2 tsp", "tsp", 2.5, "For the Soft Scramble"),
            RegisteredIngredient("Parmesan Cheese (shredded)", "56 g", "1/2 cup", "cup", 56.0, "For the Crust Finish"),
            RegisteredIngredient("Cheddar or Colby Cheese (shredded)", "113 g", "1 cup", "cup", 113.0, "For the Cheese Canopy"),
        ],
        baseline_steps=[
            "Adjust one oven rack to the middle position and a second rack 4 to 6 inches below the broiler element. Preheat the oven to 175°C Fan / 350°F.",
            "Line a large rimmed baking sheet with aluminum foil. Press 907 g (2 lbs) bulk breakfast pork sausage onto the foil, forming an even, flat rectangular base.",
            "Bake on the middle rack for 15 minutes, then switch the oven setting to high broil, move the baking sheet to the top rack, and broil for 2 to 4 minutes until the sausage surface is browned and crisp.",
            "While the sausage bakes, crack 8 large eggs into a mixing bowl. Whisk in 2.5 g (1/2 tsp) kosher salt and 2.5 g (1/2 tsp) black pepper and garlic powder until smooth.",
            "Heat a large non-stick skillet over medium heat. Whisk 60 ml (1/4 cup) heavy cream and 85 g (3 slices) torn American cheese into the egg mixture, and pour into the skillet.",
            "Cook over medium-low heat, stirring gently with a spatula, until the eggs form large, wet, custardy curds that are intentionally undercooked; remove from heat immediately.",
            "Remove the sausage crust from the oven. Line a second baking sheet with fresh foil, place it foil-side-down over the cooked sausage, and carefully flip the entire assembly over. Peel back the original foil to expose the pale underside.",
            "Scatter 56 g (1/2 cup) shredded Parmesan cheese evenly over the exposed surface, return under the broiler for 2 to 4 minutes until bubbly and golden, then reduce oven heat to 165°C / 325°F.",
            "Fold foil edges inward to create a snug rim, evenly spread the soft-scrambled eggs across the sausage crust, and top with 113 g (1 cup) shredded cheddar or Colby cheese.",
            "Bake on the middle rack for 5 to 7 minutes until the cheese is completely molten. Rest 4 minutes before slicing into 6 hearty wedges.",
        ],
        baseline_timing=[
            {"Phase": "Sausage Base Initial Bake", "Duration (min)": "15 mins"},
            {"Phase": "Top Broil & Assembly Flip", "Duration (min)": "6 mins"},
            {"Phase": "Underside Parmesan Broil", "Duration (min)": "3 mins"},
            {"Phase": "Final Cheese Melt Bake", "Duration (min)": "7 mins"},
            {"Phase": "Total Time", "Duration (min)": "45 mins active"},
        ],
        baseline_macros={
            "calories": 510, "protein": 34.0, "fat": 40.0, "carbs": 2.5, "net_carbs": 2.0, "fiber": 0.5, "sodium": 1150, "serving_size": 260
        },
        prep_notes=[
            "Form the raw pork sausage into an even slab with slightly raised edges; this compensates for shrinkage during baking and helps retain egg toppings.",
            "Do not overcook the scrambled eggs in the skillet; remove them while they are still glossy and loose, as they finish baking under the cheese in the oven.",
        ],
        chefs_notes=[
            "The Double-Sided Sheet Flip: Inverting the cooked sausage crust onto clean foil allows the pale, grease-shielded underside to take on direct broiler caramelization and a crisp Parmesan crust, eliminating any soggy meat texture.",
            "American Cheese Emulsification: Sodium citrate in American cheese ensures the eggs remain velvety, custardy, and weep-free under subsequent oven heat.",
        ],
        why_it_works=[
            "Baking and par-broiling renders grease while locking in structural rigidity to support heavy scrambled eggs.",
            "Inverting onto a second sheet and broiling with Parmesan creates a crispy, caramelized seal on both sides of the crust.",
            "Soft-scrambling eggs to an undercooked custard ensures gentle carryover baking without rubbery over-coagulation.",
        ],
        flavor_axes=[
            {"name": "Sweet", "score": 2}, {"name": "Tang", "score": 2}, {"name": "Bitter", "score": 1},
            {"name": "Savory", "score": 9}, {"name": "Umami", "score": 9}, {"name": "Heat", "score": 3}
        ],
        variants={
            "weeknight": VariantData(
                name="weeknight",
                title="25-Minute Skillet Sausage Crust Frittata-Pizza",
                overview="A rapid weeknight-friendly skillet version where the sausage is pressed directly into a 12-inch cast-iron pan, par-browned on the stovetop, and broiled without messy sheet flipping.",
                why_it_works=[
                    "Cast-iron stovetop browning crisps the bottom crust in 8 minutes flat without oven preheating lag.",
                    "Direct pan assembly eliminates baking sheet flipping and parchment handling."
                ],
                sections={
                    "For the Skillet Crust": [
                        {"name": "Breakfast Pork Sausage (bulk)", "qty_metric": "907 g", "qty_imperial": "2 lbs", "unit": "lbs"},
                    ],
                    "For the Topping": [
                        {"name": "Large Eggs", "qty_metric": "8 large", "qty_imperial": "8 eggs", "unit": "eggs"},
                        {"name": "Heavy Cream", "qty_metric": "60 ml", "qty_imperial": "1/4 cup", "unit": "cup"},
                        {"name": "American Cheese (sliced, torn)", "qty_metric": "85 g", "qty_imperial": "3 slices", "unit": "slices"},
                        {"name": "Parmesan Cheese (shredded)", "qty_metric": "56 g", "qty_imperial": "1/2 cup", "unit": "cup"},
                        {"name": "Cheddar Cheese (shredded)", "qty_metric": "113 g", "qty_imperial": "1 cup", "unit": "cup"},
                        {"name": "Kosher Salt & Black Pepper", "qty_metric": "3 g", "qty_imperial": "1/2 tsp", "unit": "tsp"},
                    ]
                },
                steps=[
                    "Preheat your oven broiler to High and place an oven rack 5 inches below the heating element.",
                    "Press 907 g (2 lbs) bulk breakfast pork sausage firmly across the bottom and slightly up the sides of a cold 12-inch cast iron skillet.",
                    "Set skillet over medium heat and cook undisturbed for 8 to 10 minutes until the bottom is deeply browned and crisp, spooning off 45 ml (3 tbsp) of excess rendered fat.",
                    "In a bowl, rapidly whisk 8 large eggs with 60 ml (1/4 cup) heavy cream, 3 g (1/2 tsp) kosher salt, and freshly cracked black pepper.",
                    "Scatter 85 g (3 slices) torn American cheese and 56 g (1/2 cup) shredded Parmesan cheese directly over the hot sausage crust in the skillet.",
                    "Pour the seasoned egg mixture over the cheese and cook on low heat for 3 minutes until edges begin to set.",
                    "Shower 113 g (1 cup) shredded cheddar cheese over the top and transfer skillet directly beneath the broiler.",
                    "Broil for 4 to 5 minutes until the eggs are gently puffed and the cheese is golden and bubbling. Rest 5 minutes and slice."
                ],
                timing=[
                    {"Phase": "Stovetop Sausage Sear", "Duration (min)": "10 mins"},
                    {"Phase": "Egg Assembly & Stovetop Set", "Duration (min)": "4 mins"},
                    {"Phase": "Broiler Melt & Finish", "Duration (min)": "5 mins"},
                    {"Phase": "Total Time", "Duration (min)": "24 mins active"},
                ],
                macros={"calories": 520, "protein": 35.0, "fat": 41.0, "carbs": 2.5, "net_carbs": 2.0, "fiber": 0.5, "sodium": 1180, "serving_size": 260}
            ),
            "marriage": VariantData(
                name="marriage",
                title="Sage Sausage Crust with Crème Fraîche Soft Scramble & Aged Gruyère",
                overview="An elevated artisanal brunch centerpiece pairing house-spiced sage-fennel sausage crust with velvet crème fraîche scramble, cave-aged Gruyère, and fresh chives.",
                why_it_works=[
                    "Crème fraîche provides gentle lactic acidity and emulsified butterfat that keeps egg curds silky under high oven heat.",
                    "Nutty, meltable Gruyère bridges the savory herbal depth of the sage pork crust without greasy weeping."
                ],
                sections={
                    "For the Artisanal Sausage Base": [
                        {"name": "Breakfast Pork Sausage (bulk)", "qty_metric": "907 g", "qty_imperial": "2 lbs", "unit": "lbs"},
                        {"name": "Fennel Seeds (crushed)", "qty_metric": "2.5 g", "qty_imperial": "1/2 tsp", "unit": "tsp"},
                        {"name": "Rubbed Sage", "qty_metric": "1.5 g", "qty_imperial": "1/2 tsp", "unit": "tsp"},
                    ],
                    "For the Velvet Scramble": [
                        {"name": "Large Eggs", "qty_metric": "8 large", "qty_imperial": "8 eggs", "unit": "eggs"},
                        {"name": "Crème Fraîche", "qty_metric": "60 ml", "qty_imperial": "1/4 cup", "unit": "cup"},
                        {"name": "Unsalted Butter", "qty_metric": "14 g", "qty_imperial": "1 tbsp", "unit": "tbsp"},
                        {"name": "Deli White American Cheese", "qty_metric": "85 g", "qty_imperial": "3 slices", "unit": "slices"},
                        {"name": "Kosher Salt & White Pepper", "qty_metric": "3 g", "qty_imperial": "1/2 tsp", "unit": "tsp"},
                        {"name": "Fresh Chives (minced)", "qty_metric": "15 g", "qty_imperial": "2 tbsp", "unit": "tbsp"},
                    ],
                    "For the Alpine Finish": [
                        {"name": "Parmigiano-Reggiano (finely grated)", "qty_metric": "56 g", "qty_imperial": "1/2 cup", "unit": "cup"},
                        {"name": "Cave-Aged Gruyère (shredded)", "qty_metric": "113 g", "qty_imperial": "1 cup", "unit": "cup"},
                    ]
                },
                steps=[
                    "Preheat oven to 175°C Fan / 350°F and line two rimmed baking sheets with heavy non-stick foil.",
                    "Knead 2.5 g (1/2 tsp) crushed fennel seeds and 1.5 g (1/2 tsp) rubbed sage into 907 g (2 lbs) bulk breakfast pork sausage, pressing it onto the first foil sheet into a neat 10x14-inch rectangle.",
                    "Bake for 15 minutes, then broil on High for 3 minutes until deeply caramelized.",
                    "Sandwich with the second foil sheet, invert, peel away top foil, dust exposed surface with 56 g (1/2 cup) Parmigiano-Reggiano, and broil 3 minutes until crusted and fragrant.",
                    "Whisk 8 large eggs with 60 ml (1/4 cup) crème fraîche, 3 g (1/2 tsp) kosher salt, and white pepper.",
                    "Melt 14 g (1 tbsp) butter in a skillet over low heat, add eggs and 85 g (3 slices) white American cheese, stirring into a glossy, loose custard curd.",
                    "Lower oven to 165°C / 325°F, spoon the velvet scramble across the inverted crust, and cover with 113 g (1 cup) shredded Gruyère cheese.",
                    "Bake for 6 minutes until the Gruyère bubbles with golden patches, shower with 15 g (2 tbsp) minced fresh chives, rest 3 minutes, and slice."
                ],
                timing=[
                    {"Phase": "Sausage Bake & Inversion Broil", "Duration (min)": "22 mins"},
                    {"Phase": "Crème Fraîche Scramble", "Duration (min)": "5 mins"},
                    {"Phase": "Gruyère Melt Bake", "Duration (min)": "6 mins"},
                    {"Phase": "Total Time", "Duration (min)": "40 mins active"},
                ],
                macros={"calories": 530, "protein": 36.0, "fat": 42.0, "carbs": 2.5, "net_carbs": 2.0, "fiber": 0.5, "sodium": 1120, "serving_size": 270}
            ),
            "keto": VariantData(
                name="keto",
                title="Zero-Carb Double-Pork Chicharrón Crusted Breakfast Pizza",
                overview="Naturally zero-carb carnivore breakfast pizza: crushed pork rind dusting creates a crisp non-stick crust under rich breakfast sausage.",
                why_it_works=[
                    "Pork rind crumbs absorb rendered drippings and bake into a crackly structural barrier.",
                    "Strict zero-carb profile delivering under 2g net carbs per hearty slice."
                ],
                sections={
                    "For the Zero-Carb Base": [
                        {"name": "Breakfast Pork Sausage (bulk)", "qty_metric": "907 g", "qty_imperial": "2 lbs", "unit": "lbs"},
                        {"name": "Crushed Pork Rinds (chicharrones)", "qty_metric": "25 g", "qty_imperial": "1/4 cup", "unit": "cup"},
                        {"name": "Parmesan Cheese (shredded)", "qty_metric": "56 g", "qty_imperial": "1/2 cup", "unit": "cup"},
                    ],
                    "For the Keto Scramble & Topping": [
                        {"name": "Large Eggs", "qty_metric": "8 large", "qty_imperial": "8 eggs", "unit": "eggs"},
                        {"name": "Heavy Whipping Cream", "qty_metric": "60 ml", "qty_imperial": "1/4 cup", "unit": "cup"},
                        {"name": "American Cheese (sliced, torn)", "qty_metric": "85 g", "qty_imperial": "3 slices", "unit": "slices"},
                        {"name": "Sharp Cheddar Cheese (shredded)", "qty_metric": "113 g", "qty_imperial": "1 cup", "unit": "cup"},
                        {"name": "Kosher Salt & Black Pepper", "qty_metric": "3 g", "qty_imperial": "1/2 tsp", "unit": "tsp"},
                    ]
                },
                steps=[
                    "Preheat oven to 175°C Fan / 350°F and line a rimmed baking sheet with aluminum foil.",
                    "Evenly scatter 25 g (1/4 cup) crushed pork rinds over the foil, then press 907 g (2 lbs) bulk breakfast pork sausage firmly over the rinds into a compact flat slab.",
                    "Bake for 15 minutes, switch to high broil for 3 minutes until deeply caramelized, then invert using a second foil-lined sheet pan.",
                    "Dust the inverted side with 56 g (1/2 cup) shredded Parmesan cheese and broil 2 to 3 minutes until bubbling and crisp.",
                    "Whisk 8 large eggs with 60 ml (1/4 cup) heavy whipping cream, 3 g (1/2 tsp) kosher salt, and pepper.",
                    "In a skillet over medium heat, melt 85 g (3 slices) torn American cheese directly into the whisked eggs, cooking until softly scrambled and still very loose.",
                    "Reduce oven to 165°C / 325°F, distribute the creamy scramble across the crust, top with 113 g (1 cup) shredded sharp cheddar cheese, and bake for 6 minutes until melted.",
                    "Rest for 3 minutes before cutting into 6 zero-carb slices."
                ],
                timing=[
                    {"Phase": "Chicharrón Sausage Bake", "Duration (min)": "18 mins"},
                    {"Phase": "Flip & Parmesan Broil", "Duration (min)": "4 mins"},
                    {"Phase": "Keto Scramble & Final Melt", "Duration (min)": "9 mins"},
                    {"Phase": "Total Time", "Duration (min)": "35 mins active"},
                ],
                macros={"calories": 525, "protein": 36.0, "fat": 42.0, "carbs": 1.8, "net_carbs": 1.5, "fiber": 0.3, "sodium": 1200, "serving_size": 265}
            )
        }
    ),

    "southern_collard_greens_with_bacon_optional_smoked_stems": DishDefinition(
        slug="southern_collard_greens_with_bacon_optional_smoked_stems",
        title="Southern Collard Greens with Bacon & Optional Smoked Stems",
        overview="Slow-braised tender collard greens in an unctuous smoked bacon potlikker, spiked with apple cider vinegar, sweet onion, and optional pecan-smoked stem dice for concentrated wood smoke.",
        yields="Serves 4 to 6",
        servings=5,
        prep_time="25 mins",
        cook_time="1 hour 15 mins",
        ingredients=[
            RegisteredIngredient("Collard Greens (ribs removed, leaves chopped)", "454 g", "1 lb", "lb", 454.0, "For the Greens"),
            RegisteredIngredient("Thick-Cut Smoked Bacon (chopped)", "200 g", "7 oz", "oz", 200.0, "For the Potlikker Base"),
            RegisteredIngredient("Unsalted Butter", "14 g", "1 tbsp", "tbsp", 14.0, "For the Potlikker Base"),
            RegisteredIngredient("Yellow Onion (finely diced)", "150 g", "1 small", "onion", 150.0, "For the Aromatics"),
            RegisteredIngredient("Garlic (minced)", "15 g", "4 cloves", "cloves", 15.0, "For the Aromatics"),
            RegisteredIngredient("Red Pepper Flakes", "1.5 g", "1/2 tsp", "tsp", 1.5, "For Seasoning"),
            RegisteredIngredient("Black Pepper", "1.5 g", "1/2 tsp", "tsp", 1.5, "For Seasoning"),
            RegisteredIngredient("Smoked Paprika", "1.5 g", "1/2 tsp", "tsp", 1.5, "For Seasoning"),
            RegisteredIngredient("Low-Sodium Chicken or Pork Stock", "480 ml", "2 cups", "cups", 480.0, "For the Potlikker Base"),
            RegisteredIngredient("Apple Cider Vinegar", "15 ml", "1 tbsp", "tbsp", 15.0, "For the Acid Balance"),
            RegisteredIngredient("Brown Sugar", "4 g", "1 tsp", "tsp", 4.0, "For the Acid Balance"),
            RegisteredIngredient("Kosher Salt", "3 g", "1/2 tsp", "tsp", 3.0, "For Seasoning"),
            RegisteredIngredient("Reserved Collard Stems (finely diced, smoked)", "120 g", "1 cup", "cup", 120.0, "Optional Smoked Stems"),
            RegisteredIngredient("Smoked Ham Hock or Turkey Wing", "250 g", "1 small", "piece", 250.0, "Optional Braising Meat"),
        ],
        baseline_steps=[
            "Strip stems from 454 g (1 lb) collard greens; finely dice 120 g (1 cup) reserved stems, spread on foil, and smoke at 130°C / 265°F over pecan wood for 45 minutes until dehydrated and smoky.",
            "In a heavy 5-quart Dutch oven over medium heat, render 200 g (7 oz) chopped thick-cut smoked bacon for 8 to 10 minutes until deeply browned and crisp.",
            "Remove the bacon with a slotted spoon to a paper towel-lined plate, leaving rendered fat in the pot; stir in 14 g (1 tbsp) unsalted butter for extra silkiness.",
            "Add 150 g (1 small) finely diced yellow onion to the hot bacon fat and sauté over medium heat for 6 minutes until translucent with golden edges.",
            "Add 15 g (4 cloves) minced garlic, 1.5 g (1/2 tsp) red pepper flakes, 1.5 g (1/2 tsp) black pepper, and 1.5 g (1/2 tsp) smoked paprika, stirring constantly for 45 seconds until fragrant.",
            "Deglaze the pot with 30 ml (2 tbsp) of the chicken stock, scraping up all browned fond from the bottom with a wooden spoon.",
            "Pour in the remaining 450 ml chicken stock (from 480 ml / 2 cups total), 15 ml (1 tbsp) apple cider vinegar, 4 g (1 tsp) brown sugar, 3 g (1/2 tsp) kosher salt, the reserved cooked bacon, and 250 g (1 small) smoked ham hock.",
            "Add the 454 g (1 lb) chopped collard leaves in three batches, stirring to wilt each addition into the liquid, and stir in the 120 g (1 cup) smoked diced stems.",
            "Reduce heat to low, cover the Dutch oven tightly, and simmer gently for 55 minutes, stirring occasionally, until the greens and stems are meltingly tender.",
            "Remove the ham hock, shred any tender meat back into the pot, taste the potlikker, and adjust with an extra dash of apple cider vinegar before serving with hot cornbread.",
        ],
        baseline_timing=[
            {"Phase": "Stem Smoking (Optional)", "Duration (min)": "45 mins"},
            {"Phase": "Bacon Render & Aromatics Sauté", "Duration (min)": "15 mins"},
            {"Phase": "Simmer & Tenderize Greens", "Duration (min)": "55 mins"},
            {"Phase": "Rest & Adjust Potlikker", "Duration (min)": "5 mins"},
            {"Phase": "Total Time", "Duration (min)": "1 hour 25 mins active"},
        ],
        baseline_macros={
            "calories": 280, "protein": 12.0, "fat": 22.0, "carbs": 9.0, "net_carbs": 5.0, "fiber": 4.0, "sodium": 720, "serving_size": 220
        },
        prep_notes=[
            "Thoroughly submerge and swish collard leaves in cold water twice to dislodge any grit or garden soil before stripping the leaves from the tough ribs.",
            "If using the smoked stem technique, dice them uniformly into 1/4-inch pieces so they tenderize into al dente smoky morsels alongside the greens.",
        ],
        chefs_notes=[
            "Upcycling the Stems: Collard stems are typically discarded due to fibrous toughness. Par-smoking them at 130°C / 265°F breaks down cellulose while packing intense wood smoke directly into the braising foundation.",
            "Potlikker Alchemy: The combination of rendered pork fat, collagen from the ham hock, and the sharp acetic acid of cider vinegar creates an emulsified mineral broth prized across Southern cooking.",
        ],
        why_it_works=[
            "Rendering bacon low and slow provides both smoky cooking fat and crispy pork garnish.",
            "Smoking reserved collard stems transforms kitchen scraps into concentrated hickory-scented smoke bombs.",
            "A measured splash of cider vinegar balances rich pork fat without over-acidifying the braise.",
        ],
        flavor_axes=[
            {"name": "Sweet", "score": 3}, {"name": "Tang", "score": 6}, {"name": "Bitter", "score": 3},
            {"name": "Savory", "score": 9}, {"name": "Umami", "score": 9}, {"name": "Heat", "score": 4}
        ],
        variants={
            "weeknight": VariantData(
                name="weeknight",
                title="30-Minute Pressure Cooker Collard Greens",
                overview="High-pressure steam infuses bacon smoke and tenderizes hearty collard greens in just 20 minutes under pressure.",
                why_it_works=[
                    "High pressure rapidly breaks down tough cellulose fiber in collard greens without requiring hours of stovetop simmering.",
                    "Sauté mode browns bacon and aromatics directly in the cooker insert for zero dish cleanup."
                ],
                sections={
                    "For the Pressure Cooker Base": [
                        {"name": "Thick-Cut Smoked Bacon (chopped)", "qty_metric": "200 g", "qty_imperial": "7 oz", "unit": "oz"},
                        {"name": "Yellow Onion (finely diced)", "qty_metric": "150 g", "qty_imperial": "1 small", "unit": "onion"},
                        {"name": "Garlic (minced)", "qty_metric": "15 g", "qty_imperial": "4 cloves", "unit": "cloves"},
                        {"name": "Unsalted Butter", "qty_metric": "14 g", "qty_imperial": "1 tbsp", "unit": "tbsp"},
                        {"name": "Red Pepper Flakes & Smoked Paprika", "qty_metric": "3 g", "qty_imperial": "1 tsp", "unit": "tsp"},
                    ],
                    "For the Pressure Braise": [
                        {"name": "Collard Greens (chopped)", "qty_metric": "454 g", "qty_imperial": "1 lb", "unit": "lb"},
                        {"name": "Low-Sodium Chicken Stock", "qty_metric": "240 ml", "qty_imperial": "1 cup", "unit": "cup"},
                        {"name": "Apple Cider Vinegar", "qty_metric": "15 ml", "qty_imperial": "1 tbsp", "unit": "tbsp"},
                        {"name": "Brown Sugar", "qty_metric": "4 g", "qty_imperial": "1 tsp", "unit": "tsp"},
                        {"name": "Kosher Salt & Black Pepper", "qty_metric": "3 g", "qty_imperial": "1/2 tsp", "unit": "tsp"},
                    ]
                },
                steps=[
                    "Set a 6-quart electric pressure cooker to High Sauté and render 200 g (7 oz) chopped thick-cut smoked bacon for 6 minutes until crisp.",
                    "Add 150 g (1 small) diced yellow onion, 15 g (4 cloves) minced garlic, 14 g (1 tbsp) butter, and 3 g (1 tsp) red pepper flakes and smoked paprika, cooking 2 minutes until soft.",
                    "Pour in 240 ml (1 cup) chicken stock, 15 ml (1 tbsp) apple cider vinegar, and 4 g (1 tsp) brown sugar, scraping up all browned bits from the bottom.",
                    "Pack 454 g (1 lb) chopped collard greens and 3 g (1/2 tsp) kosher salt into the pot, pressing down firmly to fit.",
                    "Lock the lid and cook on High Pressure for 20 minutes.",
                    "Perform a quick pressure release, open the lid, stir thoroughly to coat the greens in bacon potlikker, and serve warm."
                ],
                timing=[
                    {"Phase": "Sauté Mode Bacon & Aromatics", "Duration (min)": "8 mins"},
                    {"Phase": "Pressure Cook Cycle", "Duration (min)": "20 mins"},
                    {"Phase": "Quick Release & Stir", "Duration (min)": "4 mins"},
                    {"Phase": "Total Time", "Duration (min)": "32 mins active"},
                ],
                macros={"calories": 270, "protein": 11.0, "fat": 21.0, "carbs": 9.0, "net_carbs": 5.0, "fiber": 4.0, "sodium": 710, "serving_size": 210}
            ),
            "marriage": VariantData(
                name="marriage",
                title="Confit Pork Shank Collards with Pepper Vinegar Gastrique",
                overview="A restaurant-grade interpretation featuring duck fat sautéed mirepoix, rich smoked pork shank potlikker, and a vibrant homemade hot pepper vinegar gastrique.",
                why_it_works=[
                    "Duck fat brings luxurious velvety body to the braise, rounding out the brassica bitterness.",
                    "A quick-reduced hot pepper gastrique provides an energetic burst of acid right at table presentation."
                ],
                sections={
                    "For the Duck-Fat Braise": [
                        {"name": "Rendered Duck Fat", "qty_metric": "28 g", "qty_imperial": "2 tbsp", "unit": "tbsp"},
                        {"name": "Smoked Pancetta or Thick Bacon", "qty_metric": "200 g", "qty_imperial": "7 oz", "unit": "oz"},
                        {"name": "Yellow Onion (brunoise)", "qty_metric": "150 g", "qty_imperial": "1 small", "unit": "onion"},
                        {"name": "Garlic (minced)", "qty_metric": "15 g", "qty_imperial": "4 cloves", "unit": "cloves"},
                        {"name": "Roasted Pork Stock", "qty_metric": "480 ml", "qty_imperial": "2 cups", "unit": "cups"},
                        {"name": "Collard Greens (hand-torn)", "qty_metric": "454 g", "qty_imperial": "1 lb", "unit": "lb"},
                        {"name": "Pecan-Smoked Stems (diced)", "qty_metric": "120 g", "qty_imperial": "1 cup", "unit": "cup"},
                        {"name": "Smoked Pork Shank", "qty_metric": "300 g", "qty_imperial": "1 small", "unit": "shank"},
                    ],
                    "For the Pepper Vinegar Gastrique": [
                        {"name": "Aged Apple Cider Vinegar", "qty_metric": "60 ml", "qty_imperial": "1/4 cup", "unit": "cup"},
                        {"name": "Turbinado Raw Sugar", "qty_metric": "5 g", "qty_imperial": "1 tsp", "unit": "tsp"},
                        {"name": "Red Pepper Flakes", "qty_metric": "1.5 g", "qty_imperial": "1/2 tsp", "unit": "tsp"},
                    ]
                },
                steps=[
                    "In a Dutch oven, heat 28 g (2 tbsp) duck fat and cook 200 g (7 oz) chopped smoked pancetta or bacon for 8 minutes until golden.",
                    "Sauté 150 g (1 small) diced onion and 15 g (4 cloves) minced garlic with 1.5 g (1/2 tsp) smoked paprika and 1.5 g (1/2 tsp) black pepper for 4 minutes.",
                    "Add 480 ml (2 cups) roasted pork stock, 15 ml (1 tbsp) cider vinegar, 4 g (1 tsp) sugar, and 300 g (1 small) smoked pork shank.",
                    "Stir in 454 g (1 lb) hand-torn collard leaves and 120 g (1 cup) pecan-smoked diced stems, cover, and braise on low for 75 minutes.",
                    "In a small saucepan, simmer 60 ml (1/4 cup) cider vinegar, 1.5 g (1/2 tsp) red pepper flakes, and 5 g (1 tsp) sugar for 5 minutes into an infused gastrique.",
                    "Shred shank meat back into the greens, ladle into shallow bowls with potlikker, drizzle with pepper gastrique, and garnish with crisp pancetta."
                ],
                timing=[
                    {"Phase": "Duck Fat Aromatics Sauté", "Duration (min)": "12 mins"},
                    {"Phase": "Shank Braise", "Duration (min)": "75 mins"},
                    {"Phase": "Gastrique Reduction & Plating", "Duration (min)": "8 mins"},
                    {"Phase": "Total Time", "Duration (min)": "1 hour 35 mins active"},
                ],
                macros={"calories": 310, "protein": 16.0, "fat": 24.0, "carbs": 9.0, "net_carbs": 5.0, "fiber": 4.0, "sodium": 760, "serving_size": 240}
            ),
            "keto": VariantData(
                name="keto",
                title="Sugar-Free Double-Bacon & Bone Broth Collard Greens",
                overview="Strictly zero-sugar Southern greens braised in rich pork bone broth and rendered bacon drippings.",
                why_it_works=[
                    "Eliminating sugar allows the natural earthy sweetness of collards and deep pork richness to shine.",
                    "Concentrated bone broth supplies gelatin and minerals without spiking glycemic response."
                ],
                sections={
                    "For the Keto Potlikker": [
                        {"name": "Thick-Cut Smoked Bacon (chopped)", "qty_metric": "200 g", "qty_imperial": "7 oz", "unit": "oz"},
                        {"name": "Grass-Fed Beef Tallow or Butter", "qty_metric": "14 g", "qty_imperial": "1 tbsp", "unit": "tbsp"},
                        {"name": "Yellow Onion (diced)", "qty_metric": "100 g", "qty_imperial": "3/4 cup", "unit": "cup"},
                        {"name": "Garlic (minced)", "qty_metric": "15 g", "qty_imperial": "4 cloves", "unit": "cloves"},
                        {"name": "Pork or Beef Bone Broth", "qty_metric": "480 ml", "qty_imperial": "2 cups", "unit": "cups"},
                        {"name": "Raw Apple Cider Vinegar", "qty_metric": "20 ml", "qty_imperial": "4 tsp", "unit": "tsp"},
                        {"name": "Collard Greens (chopped)", "qty_metric": "454 g", "qty_imperial": "1 lb", "unit": "lb"},
                        {"name": "Smoked Collard Stems (diced)", "qty_metric": "120 g", "qty_imperial": "1 cup", "unit": "cup"},
                        {"name": "Seasonings (salt, pepper, paprika)", "qty_metric": "6 g", "qty_imperial": "1.5 tsp", "unit": "tsp"},
                    ]
                },
                steps=[
                    "In a heavy pot, render 200 g (7 oz) chopped bacon over medium heat until crispy, about 8 minutes, reserving all rendered fat.",
                    "Add 14 g (1 tbsp) beef tallow or butter, 100 g (3/4 cup) diced onion, and 15 g (4 cloves) minced garlic, sautéing for 5 minutes.",
                    "Stir in 1.5 g (1/2 tsp) red pepper flakes, 1.5 g (1/2 tsp) black pepper, and 1.5 g (1/2 tsp) smoked paprika.",
                    "Pour in 480 ml (2 cups) rich pork or beef bone broth and 20 ml (4 tsp) raw cider vinegar (omitting all sugar).",
                    "Add 3 g (1/2 tsp) kosher salt, 454 g (1 lb) chopped collard greens, and 120 g (1 cup) smoked collard stems.",
                    "Cover and simmer on low for 65 minutes until silky and tender.",
                    "Season with a final dash of hot pepper vinegar and serve with generous ladles of nourishing broth."
                ],
                timing=[
                    {"Phase": "Bacon & Tallow Render", "Duration (min)": "10 mins"},
                    {"Phase": "Keto Bone Broth Braise", "Duration (min)": "65 mins"},
                    {"Phase": "Final Seasoning", "Duration (min)": "3 mins"},
                    {"Phase": "Total Time", "Duration (min)": "1 hour 18 mins active"},
                ],
                macros={"calories": 280, "protein": 12.0, "fat": 23.0, "carbs": 6.0, "net_carbs": 3.0, "fiber": 3.0, "sodium": 740, "serving_size": 220}
            )
        }
    ),

    "supreme_meatloaf": DishDefinition(
        slug="supreme_meatloaf",
        title="Supreme Meatloaf",
        overview="A food-science engineered meatloaf utilizing a hydrated gelatin and buttermilk panade, hard-seared mushroom umami paste, 50/50 pork and beef chuck, Alpine Gruyère, and a triple-lacquered cider-bourbon fish sauce glaze.",
        yields="Serves 6 to 8",
        servings=7,
        prep_time="40 mins",
        cook_time="1 hour 30 mins",
        ingredients=[
            RegisteredIngredient("Low-Sodium Chicken Stock", "120 ml", "1/2 cup", "cup", 120.0, "For the Gelatin Panade"),
            RegisteredIngredient("Buttermilk", "60 ml", "1/4 cup", "cup", 60.0, "For the Gelatin Panade"),
            RegisteredIngredient("Unflavored Gelatin", "14 g", "2 packets", "packets", 14.0, "For the Gelatin Panade"),
            RegisteredIngredient("White Sandwich Bread (crustless, torn)", "60 g", "2 slices", "slices", 60.0, "For the Gelatin Panade"),
            RegisteredIngredient("Cremini Mushrooms (finely minced)", "115 g", "4 oz", "oz", 115.0, "For the Umami Paste"),
            RegisteredIngredient("Anchovy Filets (in oil)", "3 pieces", "3 filets", "filets", 12.0, "For the Umami Paste"),
            RegisteredIngredient("Marmite", "4 g", "1/2 tsp", "tsp", 4.0, "For the Umami Paste"),
            RegisteredIngredient("Soy Sauce", "10 ml", "2 tsp", "tsp", 10.0, "For the Umami Paste"),
            RegisteredIngredient("Smoked Paprika", "3 g", "1 tsp", "tsp", 3.0, "For the Umami Paste"),
            RegisteredIngredient("Garlic (minced)", "10 g", "2 tsp", "tsp", 10.0, "For the Umami Paste"),
            RegisteredIngredient("Unsalted Butter", "28 g", "2 tbsp", "tbsp", 28.0, "For the Mirepoix Sauté"),
            RegisteredIngredient("Yellow Onion (finely chopped)", "110 g", "3/4 cup", "cup", 110.0, "For the Mirepoix Sauté"),
            RegisteredIngredient("Carrot (finely chopped)", "65 g", "1/2 cup", "cup", 65.0, "For the Mirepoix Sauté"),
            RegisteredIngredient("Celery (finely chopped)", "50 g", "1/2 cup", "cup", 50.0, "For the Mirepoix Sauté"),
            RegisteredIngredient("Ground Pork (high fat)", "340 g", "12 oz", "oz", 340.0, "For the Meat Foundation"),
            RegisteredIngredient("Ground Beef (80/20 Chuck)", "570 g", "1.25 lbs", "lbs", 570.0, "For the Meat Foundation"),
            RegisteredIngredient("Large Eggs", "2 large", "2 eggs", "eggs", 100.0, "For the Meat Foundation"),
            RegisteredIngredient("Gruyère Cheese (finely grated)", "100 g", "4 oz", "oz", 100.0, "For the Meat Foundation"),
            RegisteredIngredient("Fresh Parsley (minced)", "15 g", "1/4 cup", "cup", 15.0, "For the Meat Foundation"),
            RegisteredIngredient("Diamond Crystal Kosher Salt", "18 g", "1 tbsp", "tbsp", 18.0, "For the Meat Foundation"),
            RegisteredIngredient("Black Pepper", "3 g", "1 tsp", "tsp", 3.0, "For the Meat Foundation"),
            RegisteredIngredient("Ketchup", "175 g", "3/4 cup", "cup", 175.0, "For the Glaze"),
            RegisteredIngredient("Light Brown Sugar", "55 g", "1/4 cup", "cup", 55.0, "For the Glaze"),
            RegisteredIngredient("Apple Cider Vinegar", "120 ml", "1/2 cup", "cup", 120.0, "For the Glaze"),
            RegisteredIngredient("Fish Sauce", "5 ml", "1 tsp", "tsp", 5.0, "For the Glaze"),
            RegisteredIngredient("Glaze Black Pepper", "2 g", "1/2 tsp", "tsp", 2.0, "For the Glaze"),
        ],
        baseline_steps=[
            "In a small bowl, whisk 120 ml (1/2 cup) chicken stock and 60 ml (1/4 cup) buttermilk. Sprinkle 14 g (2 packets) unflavored gelatin over the liquid and let bloom undisturbed for 5 minutes.",
            "Pulse 115 g (4 oz) cremini mushrooms and 60 g (2 slices) crustless white bread in a food processor until finely minced; set aside in a large bowl.",
            "In the food processor, combine 3 anchovy filets, 4 g (1/2 tsp) Marmite, 10 ml (2 tsp) soy sauce, and 10 g (2 tsp) minced garlic, processing into a smooth umami paste.",
            "Melt 28 g (2 tbsp) unsalted butter in a skillet over medium-high heat. Add the mushroom-bread crumb mixture and hard-sear for 5 minutes until browned.",
            "Add 110 g (3/4 cup) finely chopped yellow onion, 65 g (1/2 cup) finely chopped carrot, and 50 g (1/2 cup) finely chopped celery, cooking for 5 minutes until soft.",
            "Stir in 3 g (1 tsp) smoked paprika and the prepared anchovy paste, cooking for 1 minute until fragrant.",
            "Pour the bloomed stock and gelatin mixture into the skillet and simmer for 8 to 10 minutes until reduced by half; remove from heat and let cool to room temperature.",
            "To the cooled vegetable mixture, add 340 g (12 oz) ground pork, 570 g (1.25 lbs) 80/20 ground chuck, 2 large eggs, 100 g (4 oz) finely grated Gruyère, 15 g (1/4 cup) minced parsley, 18 g (1 tbsp) kosher salt, and 3 g (1 tsp) black pepper.",
            "Mix gently by hand until just homogeneous. Pack firmly into a foil-lined 9x5 inch loaf pan, cover, and refrigerate for 20 minutes to set the gelatin matrix.",
            "Preheat oven to 175°C / 350°F. Invert the loaf pan onto a foil-lined baking sheet, leaving the metal pan on top of the loaf as a steam shield, and bake for 30 minutes.",
            "Lift off the loaf pan and bake unshielded for 35 minutes until the core temperature reads 60°C / 140°F.",
            "Simmer 175 g (3/4 cup) ketchup, 55 g (1/4 cup) brown sugar, 120 ml (1/2 cup) cider vinegar, 5 ml (1 tsp) fish sauce, and 2 g (1/2 tsp) black pepper in a small saucepan for 2 minutes.",
            "Crank oven to 260°C / 500°F. Brush loaf with one-third of the glaze and bake for 3 minutes. Repeat twice more with remaining glaze until lacquered mahogany. Rest 15 minutes before carving.",
        ],
        baseline_timing=[
            {"Phase": "Gelatin Bloom & Umami Duxelles", "Duration (min)": "15 mins"},
            {"Phase": "Mirepoix Reduction & Chill Set", "Duration (min)": "30 mins"},
            {"Phase": "Inverted Shielded Bake", "Duration (min)": "30 mins"},
            {"Phase": "Uncovered Core Bake", "Duration (min)": "35 mins"},
            {"Phase": "Triple High-Heat Lacquer", "Duration (min)": "12 mins"},
            {"Phase": "Total Time", "Duration (min)": "2 hours 2 mins active"},
        ],
        baseline_macros={
            "calories": 480, "protein": 34.0, "fat": 28.0, "carbs": 22.0, "net_carbs": 20.0, "fiber": 2.0, "sodium": 980, "serving_size": 250
        },
        prep_notes=[
            "Do not overwork the meat mixture when combining; gentle hand-tossing keeps the protein fibers tender rather than rubbery.",
            "Allow the mushroom-vegetable-gelatin reduction to cool fully before adding to raw ground meat to avoid melting internal pork fat.",
        ],
        chefs_notes=[
            "The Gelatin-Buttermilk Panade: Rather than relying on simple breadcrumbs, gelatin blooming in stock and buttermilk creates a collagen-rich gel network that holds juices inside the meat crumb during high heat.",
            "Glutamate Synergy: Anchovy, Marmite, cremini mushrooms, and soy sauce provide massive glutamic and inosinic acid synergy, exponentially boosting beef savoriness without fishy taste.",
        ],
        why_it_works=[
            "A gelatin-infused buttermilk panade binds meat fibers, retaining moisture without greasy weeping.",
            "Hard-searing mushrooms before adding vegetables develops rich Maillard flavor compounds.",
            "Gruyère provides nutty richness without melting into oily pockets like standard cheddar.",
            "Triple-baking the glaze at 500°F caramelizes sugars and vinegar into a shiny, clinging mahogany shell.",
        ],
        flavor_axes=[
            {"name": "Sweet", "score": 5}, {"name": "Tang", "score": 5}, {"name": "Bitter", "score": 2},
            {"name": "Savory", "score": 10}, {"name": "Umami", "score": 10}, {"name": "Heat", "score": 2}
        ],
        variants={
            "weeknight": VariantData(
                name="weeknight",
                title="Tuesday Night 30-Minute Prep Freeform Meatloaf",
                overview="All the umami depth without multi-pot reductions: grated aromatics release instant moisture, while a freeform oblong loaf cuts baking time by 25%.",
                why_it_works=[
                    "Box-grating onions and carrots releases sweet vegetable juice directly into the panade without sautéing.",
                    "Freeform sheet-pan shaping maximizes surface area, trimming 25 minutes off the bake."
                ],
                sections={
                    "For the Quick Meat Base": [
                        {"name": "White Sandwich Bread (torn)", "qty_metric": "60 g", "qty_imperial": "2 slices", "unit": "slices"},
                        {"name": "Chicken Stock", "qty_metric": "120 ml", "qty_imperial": "1/2 cup", "unit": "cup"},
                        {"name": "Buttermilk", "qty_metric": "60 ml", "qty_imperial": "1/4 cup", "unit": "cup"},
                        {"name": "Unflavored Gelatin", "qty_metric": "14 g", "qty_imperial": "2 packets", "unit": "packets"},
                        {"name": "Yellow Onion (box-grated)", "qty_metric": "110 g", "qty_imperial": "3/4 cup", "unit": "cup"},
                        {"name": "Carrot (box-grated)", "qty_metric": "65 g", "qty_imperial": "1/2 cup", "unit": "cup"},
                        {"name": "Garlic (minced)", "qty_metric": "10 g", "qty_imperial": "2 tsp", "unit": "tsp"},
                        {"name": "Soy Sauce & Marmite", "qty_metric": "14 g", "qty_imperial": "1 tbsp", "unit": "tbsp"},
                        {"name": "Ground Pork", "qty_metric": "340 g", "qty_imperial": "12 oz", "unit": "oz"},
                        {"name": "Ground Beef Chuck", "qty_metric": "570 g", "qty_imperial": "1.25 lbs", "unit": "lbs"},
                        {"name": "Large Eggs", "qty_metric": "2 large", "qty_imperial": "2 eggs", "unit": "eggs"},
                        {"name": "Shredded Cheese (cheddar/Gruyère)", "qty_metric": "100 g", "qty_imperial": "1 cup", "unit": "cup"},
                        {"name": "Kosher Salt & Pepper", "qty_metric": "20 g", "qty_imperial": "1 tbsp + 1 tsp", "unit": "tbsp"},
                    ],
                    "For the Easy Glaze": [
                        {"name": "Ketchup", "qty_metric": "175 g", "qty_imperial": "3/4 cup", "unit": "cup"},
                        {"name": "Brown Sugar", "qty_metric": "55 g", "qty_imperial": "1/4 cup", "unit": "cup"},
                        {"name": "Cider Vinegar", "qty_metric": "60 ml", "qty_imperial": "1/4 cup", "unit": "cup"},
                        {"name": "Fish Sauce or Worcestershire", "qty_metric": "5 ml", "qty_imperial": "1 tsp", "unit": "tsp"},
                    ]
                },
                steps=[
                    "Preheat oven to 190°C / 375°F and line a rimmed baking sheet with foil.",
                    "In a bowl, stir 60 g (2 slices) torn bread with 120 ml (1/2 cup) stock, 60 ml (1/4 cup) buttermilk, and 14 g (2 packets) unflavored gelatin into a cold slurry.",
                    "Grate 110 g (3/4 cup) onion and 65 g (1/2 cup) carrot on a box grater directly into a large bowl; stir in 10 g (2 tsp) minced garlic, 10 ml (2 tsp) soy sauce, 4 g (1/2 tsp) Marmite, and 3 g (1 tsp) smoked paprika.",
                    "Add 340 g (12 oz) ground pork, 570 g (1.25 lbs) ground beef chuck, 2 large eggs, 100 g (1 cup) shredded cheese, 18 g (1 tbsp) salt, and 3 g (1 tsp) pepper.",
                    "Fold in the bread-gelatin slurry and mix lightly by hand until uniform.",
                    "Shape mixture directly on the baking sheet into a flat oblong loaf (4 inches wide, 2 inches tall).",
                    "Stir together 175 g (3/4 cup) ketchup, 55 g (1/4 cup) brown sugar, 60 ml (1/4 cup) cider vinegar, and 5 ml (1 tsp) fish sauce; spread half over the loaf.",
                    "Bake for 35 minutes, brush with remaining glaze, and bake for 15 more minutes until core reaches 68°C / 155°F; rest 10 minutes."
                ],
                timing=[
                    {"Phase": "Prep & Box-Grate Mix", "Duration (min)": "15 mins"},
                    {"Phase": "First Stage Bake", "Duration (min)": "35 mins"},
                    {"Phase": "Glaze Finish & Rest", "Duration (min)": "25 mins"},
                    {"Phase": "Total Time", "Duration (min)": "1 hour 15 mins"},
                ],
                macros={"calories": 490, "protein": 34.0, "fat": 29.0, "carbs": 22.0, "net_carbs": 20.0, "fiber": 2.0, "sodium": 990, "serving_size": 250}
            ),
            "marriage": VariantData(
                name="marriage",
                title="Truffled Meatloaf with Bourbon-Cider Lacquer & Pomme Purée",
                overview="A luxury dinner-party centerpiece: black truffle butter duxelles, aged Comté cheese, Kentucky bourbon-cider lacquer, and silky buttered potato purée.",
                why_it_works=[
                    "Black truffle butter amplifies the forest earthiness of the cremini mushrooms and chuck.",
                    "Bourbon deglazing adds vanilla and oak tannins that cut through sweet ketchup."
                ],
                sections={
                    "For the Truffled Loaf": [
                        {"name": "Black Truffle Butter", "qty_metric": "28 g", "qty_imperial": "2 tbsp", "unit": "tbsp"},
                        {"name": "Cremini Mushrooms & White Bread", "qty_metric": "175 g", "qty_imperial": "6 oz", "unit": "oz"},
                        {"name": "Mirepoix & Anchovy Umami Paste", "qty_metric": "250 g", "qty_imperial": "1 cup", "unit": "cup"},
                        {"name": "Gelatin & Buttermilk Stock Slurry", "qty_metric": "194 g", "qty_imperial": "3/4 cup", "unit": "cup"},
                        {"name": "Berkshire Ground Pork", "qty_metric": "340 g", "qty_imperial": "12 oz", "unit": "oz"},
                        {"name": "Prime Ground Beef Chuck", "qty_metric": "570 g", "qty_imperial": "1.25 lbs", "unit": "lbs"},
                        {"name": "Cave-Aged Comté Cheese (grated)", "qty_metric": "100 g", "qty_imperial": "4 oz", "unit": "oz"},
                        {"name": "Large Eggs & Parsley", "qty_metric": "115 g", "qty_imperial": "2 eggs + 1/4 cup", "unit": "eggs"},
                        {"name": "Kosher Salt & Fresh Black Pepper", "qty_metric": "21 g", "qty_imperial": "1 tbsp + 1 tsp", "unit": "tbsp"},
                    ],
                    "For the Bourbon Lacquer": [
                        {"name": "Ketchup", "qty_metric": "175 g", "qty_imperial": "3/4 cup", "unit": "cup"},
                        {"name": "Brown Sugar", "qty_metric": "55 g", "qty_imperial": "1/4 cup", "unit": "cup"},
                        {"name": "Cider Vinegar", "qty_metric": "90 ml", "qty_imperial": "6 tbsp", "unit": "tbsp"},
                        {"name": "Kentucky Bourbon", "qty_metric": "30 ml", "qty_imperial": "2 tbsp", "unit": "tbsp"},
                        {"name": "Fish Sauce & Black Pepper", "qty_metric": "7 g", "qty_imperial": "1.5 tsp", "unit": "tsp"},
                    ]
                },
                steps=[
                    "Bloom 14 g (2 packets) unflavored gelatin in 120 ml (1/2 cup) chicken stock and 60 ml (1/4 cup) buttermilk for 5 minutes.",
                    "Melt 28 g (2 tbsp) truffle butter in a skillet; sear 115 g (4 oz) minced mushrooms and 60 g (2 slices) breadcrumbs until deeply caramelized.",
                    "Sauté 110 g (3/4 cup) shallots, 65 g (1/2 cup) carrot, 50 g (1/2 cup) celery, 3 anchovies, 4 g (1/2 tsp) Marmite, 10 ml (2 tsp) tamari, and 10 g (2 tsp) garlic for 6 minutes.",
                    "Deglaze with the stock-gelatin mix, reduce by half for 8 minutes, and cool completely.",
                    "Combine with 340 g (12 oz) Berkshire pork, 570 g (1.25 lbs) prime ground chuck, 2 large eggs, 100 g (4 oz) grated Comté cheese, 15 g (1/4 cup) parsley, 18 g (1 tbsp) salt, and 3 g (1 tsp) pepper.",
                    "Pack into a loaf pan, chill 20 minutes, invert onto a baking sheet, and bake at 175°C / 350°F for 30 minutes with pan on, then 35 minutes uncovered to 60°C / 140°F.",
                    "Simmer 175 g (3/4 cup) ketchup, 55 g (1/4 cup) brown sugar, 90 ml (6 tbsp) cider vinegar, 30 ml (2 tbsp) bourbon, 5 ml (1 tsp) fish sauce, and 2 g (1/2 tsp) black pepper for 4 minutes.",
                    "Triple-glaze under 260°C / 500°F heat in three 3-minute stages until mahogany; rest 15 minutes and serve with Robuchon pomme purée."
                ],
                timing=[
                    {"Phase": "Truffle Duxelles & Slurry", "Duration (min)": "20 mins"},
                    {"Phase": "Chill Set & Inverted Bake", "Duration (min)": "50 mins"},
                    {"Phase": "Core Bake & Bourbon Glaze", "Duration (min)": "45 mins"},
                    {"Phase": "Total Time", "Duration (min)": "1 hour 55 mins"},
                ],
                macros={"calories": 520, "protein": 35.0, "fat": 32.0, "carbs": 21.0, "net_carbs": 19.0, "fiber": 2.0, "sodium": 960, "serving_size": 260}
            ),
            "keto": VariantData(
                name="keto",
                title="Grain-Free Pork Rind & Gelatin Keto Meatloaf",
                overview="Zero grains, maximum moisture: finely pulverized pork rinds and heavy cream replace breadcrumbs, paired with an unsweetened tomato-paste and allulose cider glaze.",
                why_it_works=[
                    "Pulverized pork rinds provide protein-based binder structure that holds moisture without carb load.",
                    "Allulose caramelizes under high heat just like sucrose, producing a mahogany glaze."
                ],
                sections={
                    "For the Keto Meatloaf Base": [
                        {"name": "Crushed Pork Rinds (chicharrones)", "qty_metric": "60 g", "qty_imperial": "1 cup", "unit": "cup"},
                        {"name": "Heavy Cream", "qty_metric": "60 ml", "qty_imperial": "1/4 cup", "unit": "cup"},
                        {"name": "Rich Bone Broth", "qty_metric": "120 ml", "qty_imperial": "1/2 cup", "unit": "cup"},
                        {"name": "Unflavored Gelatin", "qty_metric": "14 g", "qty_imperial": "2 packets", "unit": "packets"},
                        {"name": "Ground Pork", "qty_metric": "340 g", "qty_imperial": "12 oz", "unit": "oz"},
                        {"name": "Ground Beef Chuck", "qty_metric": "570 g", "qty_imperial": "1.25 lbs", "unit": "lbs"},
                        {"name": "Gruyère or Cheddar (grated)", "qty_metric": "100 g", "qty_imperial": "4 oz", "unit": "oz"},
                        {"name": "Aromatics & Umami Paste", "qty_metric": "150 g", "qty_imperial": "3/4 cup", "unit": "cup"},
                        {"name": "Large Eggs & Parsley", "qty_metric": "115 g", "qty_imperial": "2 eggs + 1/4 cup", "unit": "eggs"},
                    ],
                    "For the Low-Carb Glaze": [
                        {"name": "Unsweetened Tomato Paste", "qty_metric": "120 g", "qty_imperial": "1/2 cup", "unit": "cup"},
                        {"name": "Apple Cider Vinegar", "qty_metric": "60 ml", "qty_imperial": "1/4 cup", "unit": "cup"},
                        {"name": "Allulose or Monkfruit Sweetener", "qty_metric": "30 g", "qty_imperial": "2 tbsp", "unit": "tbsp"},
                        {"name": "Fish Sauce & Black Pepper", "qty_metric": "7 g", "qty_imperial": "1.5 tsp", "unit": "tsp"},
                    ]
                },
                steps=[
                    "Bloom 14 g (2 packets) unflavored gelatin in 120 ml (1/2 cup) bone broth and 60 ml (1/4 cup) heavy cream for 5 minutes.",
                    "Pulse 60 g (1 cup) pork rinds into a fine powder in a food processor.",
                    "Melt 28 g (2 tbsp) butter in a skillet; sauté 115 g (4 oz) minced mushrooms, 110 g (3/4 cup) diced onion, and 10 g (2 tsp) garlic for 6 minutes.",
                    "Stir in 3 anchovies, 4 g (1/2 tsp) Marmite, 10 ml (2 tsp) tamari, and 3 g (1 tsp) smoked paprika, cooking 1 minute.",
                    "Pour in the broth-gelatin-cream mix, simmer 5 minutes, then cool.",
                    "Mix 340 g (12 oz) ground pork, 570 g (1.25 lbs) ground chuck, the crushed pork rinds, 2 large eggs, 100 g (4 oz) grated Gruyère, 15 g (1/4 cup) parsley, 18 g (1 tbsp) salt, and 3 g (1 tsp) pepper.",
                    "Pack into a loaf pan, invert onto a baking sheet, and bake at 175°C / 350°F for 55 minutes until core reaches 65°C / 150°F.",
                    "Whisk 120 g (1/2 cup) tomato paste, 60 ml (1/4 cup) cider vinegar, 30 g (2 tbsp) allulose, 5 ml (1 tsp) fish sauce, and 2 g (1/2 tsp) black pepper.",
                    "Brush over loaf, broil for 4 minutes until bubbling, rest 10 minutes, and slice."
                ],
                timing=[
                    {"Phase": "Keto Duxelles & Pork Rind Slurry", "Duration (min)": "15 mins"},
                    {"Phase": "Loaf Inversion Bake", "Duration (min)": "55 mins"},
                    {"Phase": "Allulose Glaze Broil & Rest", "Duration (min)": "14 mins"},
                    {"Phase": "Total Time", "Duration (min)": "1 hour 24 mins"},
                ],
                macros={"calories": 470, "protein": 36.0, "fat": 33.0, "carbs": 4.5, "net_carbs": 3.0, "fiber": 1.5, "sodium": 990, "serving_size": 240}
            )
        }
    ),

    "thai_peanut_wing_sauce": DishDefinition(
        slug="thai_peanut_wing_sauce",
        title="Thai Peanut Wing Sauce (Chili-Peanut Emulsion)",
        overview="A high-adhesion chili-peanut emulsion engineered specifically for poultry, featuring warm ginger, sharp garlic, Huy Fong fermented chili, coconut milk, and crushed peanuts.",
        yields="Yields 2 cups (approx. 475 ml)",
        servings=6,
        prep_time="5 mins",
        cook_time="10 mins",
        ingredients=[
            RegisteredIngredient("Natural Creamy Peanut Butter", "125 g", "1/2 cup", "cup", 125.0, "For the Sauce Emulsion"),
            RegisteredIngredient("Full-Fat Coconut Milk", "240 ml", "1 cup", "cup", 240.0, "For the Sauce Emulsion"),
            RegisteredIngredient("Chili Garlic Sauce (e.g., Huy Fong)", "45 g", "3 tbsp", "tbsp", 45.0, "For Heat & Acidity"),
            RegisteredIngredient("Fish Sauce (or Soy Sauce)", "15 ml", "1 tbsp", "tbsp", 15.0, "For Umami"),
            RegisteredIngredient("Brown Sugar", "25 g", "2 tbsp", "tbsp", 25.0, "For Sweet Balance"),
            RegisteredIngredient("Garlic Powder", "3 g", "1 tsp", "tsp", 3.0, "For Aromatics"),
            RegisteredIngredient("Ginger Powder", "2 g", "3/4 tsp", "tsp", 2.0, "For Aromatics"),
            RegisteredIngredient("Fresh Lime Juice", "15 ml", "1 tbsp", "tbsp", 15.0, "For Brightness"),
            RegisteredIngredient("Roasted Peanuts (whole)", "30 g", "1/4 cup", "cup", 30.0, "For Garnish"),
            RegisteredIngredient("Fresh Cilantro (leaves & tender stems)", "10 g", "1/4 cup", "cup", 10.0, "For Garnish"),
        ],
        baseline_steps=[
            "In a small heavy-bottomed saucepan off heat, whisk together 240 ml (1 cup) full-fat coconut milk, 3 g (1 tsp) garlic powder, and 2 g (3/4 tsp) ginger powder; let sit for 2 minutes to hydrate the ground spices.",
            "Place saucepan over medium-low heat and whisk in 125 g (1/2 cup) natural creamy peanut butter, 45 g (3 tbsp) chili garlic sauce, 15 ml (1 tbsp) fish sauce, and 25 g (2 tbsp) brown sugar until uniform.",
            "Simmer gently for 5 to 7 minutes, whisking constantly to prevent bottom scorching, until the sauce thickens into a glossy nappe consistency that coats a spoon.",
            "Remove saucepan from heat and whisk in 15 ml (1 tbsp) fresh lime juice to brighten the fermented chili notes and coconut fats.",
            "Place 30 g (1/4 cup) whole roasted peanuts into a plastic bag or mortar, smashing with a mallet or skillet into coarse, crunchy fragments.",
            "Finely chop 10 g (1/4 cup) fresh cilantro leaves and tender stems.",
            "Toss 1 to 1.4 kg (2 to 3 lbs) piping-hot fried or smoked chicken wings in a large bowl with the warm peanut sauce until lavishly coated.",
            "Transfer glazed wings to a serving platter and immediately top with the 30 g (1/4 cup) smashed peanuts and 10 g (1/4 cup) chopped cilantro so they adhere firmly.",
        ],
        baseline_timing=[
            {"Phase": "Spice Hydration", "Duration (min)": "2 mins"},
            {"Phase": "Stovetop Emulsion Simmer", "Duration (min)": "7 mins"},
            {"Phase": "Lime Whisk & Nut Smashing", "Duration (min)": "3 mins"},
            {"Phase": "Wing Toss & Plating", "Duration (min)": "3 mins"},
            {"Phase": "Total Time", "Duration (min)": "15 mins active"},
        ],
        baseline_macros={
            "calories": 210, "protein": 6.0, "fat": 17.0, "carbs": 9.0, "net_carbs": 7.0, "fiber": 2.0, "sodium": 420, "serving_size": 80
        },
        prep_notes=[
            "Use natural peanut butter containing only roasted peanuts and salt; hydrogenated stabilizer oils prevent the sauce from forming a glossy, clinging emulsion.",
            "Hydrate the garlic and ginger powder in the cold coconut milk before applying heat to prevent clump formation.",
        ],
        chefs_notes=[
            "High-Adhesion Emulsion: Simmering natural peanut butter with high-fat coconut milk creates a tight oil-in-water emulsion that clings tenaciously to crispy fried poultry skin.",
            "Late Acid Addition: Adding fresh lime juice off heat preserves volatile citrus terpenes and prevents heat-induced dairy protein curling in coconut milk.",
        ],
        why_it_works=[
            "Cold spice hydration prevents clumped garlic and ginger in high-fat liquids.",
            "Simmering peanut fats with coconut cream yields an unctuous emulsion with exceptional cling.",
            "Late lime addition balances earthy legumes with high citric brightness.",
        ],
        flavor_axes=[
            {"name": "Sweet", "score": 6}, {"name": "Tang", "score": 6}, {"name": "Bitter", "score": 1},
            {"name": "Savory", "score": 8}, {"name": "Umami", "score": 8}, {"name": "Heat", "score": 6}
        ],
        variants={
            "weeknight": VariantData(
                name="weeknight",
                title="5-Minute Microwave Chili-Peanut Toss Glaze",
                overview="Zero stovetop cleanup: whisk everything in a Pyrex bowl, microwave for 90 seconds to emulsify, and toss with crispy air fryer wings.",
                why_it_works=[
                    "Microwave steam agitation rapidly melts peanut butter into coconut milk without pan scorching.",
                    "Direct bowl tossing saves dirtying extra sauté pans."
                ],
                sections={
                    "For the Rapid Microwave Sauce": [
                        {"name": "Full-Fat Coconut Milk", "qty_metric": "240 ml", "qty_imperial": "1 cup", "unit": "cup"},
                        {"name": "Natural Creamy Peanut Butter", "qty_metric": "125 g", "qty_imperial": "1/2 cup", "unit": "cup"},
                        {"name": "Chili Garlic Sauce", "qty_metric": "45 g", "qty_imperial": "3 tbsp", "unit": "tbsp"},
                        {"name": "Soy Sauce", "qty_metric": "15 ml", "qty_imperial": "1 tbsp", "unit": "tbsp"},
                        {"name": "Brown Sugar", "qty_metric": "25 g", "qty_imperial": "2 tbsp", "unit": "tbsp"},
                        {"name": "Garlic & Ginger Powder", "qty_metric": "5 g", "qty_imperial": "1.5 tsp", "unit": "tsp"},
                        {"name": "Fresh Lime Juice", "qty_metric": "15 ml", "qty_imperial": "1 tbsp", "unit": "tbsp"},
                    ],
                    "For the Garnish": [
                        {"name": "Roasted Peanuts (smashed)", "qty_metric": "30 g", "qty_imperial": "1/4 cup", "unit": "cup"},
                        {"name": "Fresh Cilantro (chopped)", "qty_metric": "10 g", "qty_imperial": "1/4 cup", "unit": "cup"},
                    ]
                },
                steps=[
                    "In a 4-cup Pyrex measuring cup, whisk 240 ml (1 cup) coconut milk, 125 g (1/2 cup) peanut butter, 45 g (3 tbsp) chili garlic sauce, 15 ml (1 tbsp) soy sauce, 25 g (2 tbsp) brown sugar, 3 g (1 tsp) garlic powder, and 2 g (3/4 tsp) ginger powder.",
                    "Microwave on High for 60 seconds, remove, and whisk vigorously until smooth and glossy.",
                    "Microwave for 30 more seconds until bubbling at the edges; whisk in 15 ml (1 tbsp) fresh lime juice.",
                    "Smash 30 g (1/4 cup) roasted peanuts and chop 10 g (1/4 cup) fresh cilantro.",
                    "Toss warm sauce over 1 kg (2.2 lbs) air-fried wings, shower with peanuts and cilantro, and serve immediately."
                ],
                timing=[
                    {"Phase": "Whisk & Microwave", "Duration (min)": "3 mins"},
                    {"Phase": "Lime Emulsify & Garnish", "Duration (min)": "2 mins"},
                    {"Phase": "Total Time", "Duration (min)": "5 mins active"},
                ],
                macros={"calories": 210, "protein": 6.0, "fat": 17.0, "carbs": 9.0, "net_carbs": 7.0, "fiber": 2.0, "sodium": 410, "serving_size": 80}
            ),
            "marriage": VariantData(
                name="marriage",
                title="Toasted Red Curry Peanut Satay Glaze with Crispy Shallots & Makrut Lime",
                overview="A restaurant-caliber Thai wing glaze: coconut cream cracked to fry authentic red curry paste, folded into dark-roasted peanut butter, makrut lime leaf shreds, and fried golden shallots.",
                why_it_works=[
                    "Cracking coconut cream extracts fragrant coconut oil that blooms red curry aromatics at high heat.",
                    "Makrut lime leaves and fried shallots provide floral aromatics and shatteringly crisp crunch."
                ],
                sections={
                    "For the Bloomed Satay Base": [
                        {"name": "Coconut Cream (from top of can)", "qty_metric": "60 ml", "qty_imperial": "1/4 cup", "unit": "cup"},
                        {"name": "Thai Red Curry Paste", "qty_metric": "20 g", "qty_imperial": "1 tbsp", "unit": "tbsp"},
                        {"name": "Garlic & Ginger Powder", "qty_metric": "5 g", "qty_imperial": "1.5 tsp", "unit": "tsp"},
                        {"name": "Full-Fat Coconut Milk (remaining)", "qty_metric": "180 ml", "qty_imperial": "3/4 cup", "unit": "cup"},
                        {"name": "Dark Roasted Peanut Butter", "qty_metric": "125 g", "qty_imperial": "1/2 cup", "unit": "cup"},
                        {"name": "Chili Garlic Sauce", "qty_metric": "45 g", "qty_imperial": "3 tbsp", "unit": "tbsp"},
                        {"name": "Red Boat Fish Sauce", "qty_metric": "15 ml", "qty_imperial": "1 tbsp", "unit": "tbsp"},
                        {"name": "Palm Sugar or Brown Sugar", "qty_metric": "25 g", "qty_imperial": "2 tbsp", "unit": "tbsp"},
                        {"name": "Fresh Lime Juice & Makrut Lime Leaf", "qty_metric": "17 g", "qty_imperial": "1 tbsp + 2 leaves", "unit": "tbsp"},
                    ],
                    "For the Artisanal Crunch": [
                        {"name": "Shallots (thinly sliced, fried crisp)", "qty_metric": "30 g", "qty_imperial": "2 small", "unit": "shallots"},
                        {"name": "Roasted Peanuts (smashed)", "qty_metric": "30 g", "qty_imperial": "1/4 cup", "unit": "cup"},
                        {"name": "Fresh Cilantro Leaves", "qty_metric": "10 g", "qty_imperial": "1/4 cup", "unit": "cup"},
                    ]
                },
                steps=[
                    "In a small saucepan, heat 60 ml (1/4 cup) thick coconut cream over medium heat until the coconut oil cracks and sizzles.",
                    "Add 20 g (1 tbsp) Thai red curry paste and fry for 2 minutes until fragrant and oil turns crimson.",
                    "Whisk in remaining 180 ml coconut milk, 125 g (1/2 cup) dark roasted peanut butter, 45 g (3 tbsp) chili garlic sauce, 15 ml (1 tbsp) fish sauce, and 25 g (2 tbsp) palm sugar.",
                    "Simmer over low heat for 8 minutes until unctuous and clinging, then remove from heat.",
                    "Whisk in 15 ml (1 tbsp) fresh lime juice and 2 finely shredded fresh makrut lime leaves.",
                    "Toss hot double-fried or smoked wings in the satay glaze, plate, and crown with 30 g (2 small) fried crispy shallots, 30 g (1/4 cup) smashed peanuts, and 10 g (1/4 cup) cilantro."
                ],
                timing=[
                    {"Phase": "Curry Paste Bloom & Simmer", "Duration (min)": "10 mins"},
                    {"Phase": "Shallot Crisp & Lime Fold", "Duration (min)": "5 mins"},
                    {"Phase": "Total Time", "Duration (min)": "15 mins active"},
                ],
                macros={"calories": 230, "protein": 6.5, "fat": 19.0, "carbs": 9.0, "net_carbs": 7.0, "fiber": 2.0, "sodium": 440, "serving_size": 85}
            ),
            "keto": VariantData(
                name="keto",
                title="Zero-Sugar Monkfruit Coconut-Peanut Keto Wing Sauce",
                overview="All the unctuous clinging richness and chile kick with zero added sugars, using unsweetened peanut butter and allulose.",
                why_it_works=[
                    "Natural unsweetened peanut butter paired with allulose keeps carbs low while retaining nappe consistency.",
                    "Yields under 2g net carbs per generous serving."
                ],
                sections={
                    "For the Keto Peanut Sauce": [
                        {"name": "Full-Fat Coconut Milk", "qty_metric": "240 ml", "qty_imperial": "1 cup", "unit": "cup"},
                        {"name": "Garlic & Ginger Powder", "qty_metric": "5 g", "qty_imperial": "1.5 tsp", "unit": "tsp"},
                        {"name": "Unsweetened Creamy Peanut Butter", "qty_metric": "125 g", "qty_imperial": "1/2 cup", "unit": "cup"},
                        {"name": "Chili Garlic Sauce (Huy Fong)", "qty_metric": "45 g", "qty_imperial": "3 tbsp", "unit": "tbsp"},
                        {"name": "Fish Sauce", "qty_metric": "15 ml", "qty_imperial": "1 tbsp", "unit": "tbsp"},
                        {"name": "Granulated Allulose Sweetener", "qty_metric": "25 g", "qty_imperial": "2 tbsp", "unit": "tbsp"},
                        {"name": "Fresh Lime Juice", "qty_metric": "15 ml", "qty_imperial": "1 tbsp", "unit": "tbsp"},
                    ],
                    "For the Garnish": [
                        {"name": "Roasted Unsalted Peanuts (smashed)", "qty_metric": "30 g", "qty_imperial": "1/4 cup", "unit": "cup"},
                        {"name": "Fresh Cilantro (chopped)", "qty_metric": "10 g", "qty_imperial": "1/4 cup", "unit": "cup"},
                    ]
                },
                steps=[
                    "In a saucepan off heat, whisk 240 ml (1 cup) full-fat coconut milk, 3 g (1 tsp) garlic powder, and 2 g (3/4 tsp) ginger powder; let sit 2 minutes.",
                    "Whisk in 125 g (1/2 cup) unsweetened peanut butter, 45 g (3 tbsp) chili garlic sauce, 15 ml (1 tbsp) fish sauce, and 25 g (2 tbsp) allulose sweetener.",
                    "Simmer on medium-low for 6 minutes, stirring continuously until thickened into a glossy glaze.",
                    "Remove from heat and stir in 15 ml (1 tbsp) fresh lime juice.",
                    "Smash 30 g (1/4 cup) roasted peanuts and chop 10 g (1/4 cup) fresh cilantro.",
                    "Toss crispy wings in the warm keto peanut glaze and shower with peanuts and cilantro, serving with under 2g net carbs per serving."
                ],
                timing=[
                    {"Phase": "Spice Hydration", "Duration (min)": "2 mins"},
                    {"Phase": "Keto Simmer & Lime Finish", "Duration (min)": "8 mins"},
                    {"Phase": "Total Time", "Duration (min)": "10 mins active"},
                ],
                macros={"calories": 200, "protein": 6.0, "fat": 17.0, "carbs": 4.0, "net_carbs": 1.8, "fiber": 2.2, "sodium": 420, "serving_size": 80}
            )
        }
    ),

    "vietnamese_brussel_sprouts": DishDefinition(
        slug="vietnamese_brussel_sprouts",
        title="Crispy Vietnamese Brussels Sprouts",
        overview="Shattering crisp deep-fried Brussels sprouts tossed in a sweet, savory, and tangy coconut-lime nước chấm, crowned with crushed roasted peanuts and crispy chicharrones.",
        yields="Serves 4 to 6",
        servings=5,
        prep_time="15 mins",
        cook_time="15 mins",
        ingredients=[
            RegisteredIngredient("Brussels Sprouts (trimmed & halved)", "680 g", "1.5 lbs", "lbs", 680.0, "For the Sprouts"),
            RegisteredIngredient("Neutral Oil (peanut or canola for frying)", "950 ml", "4 cups", "cups", 880.0, "For Frying"),
            RegisteredIngredient("Coconut Milk or Cream", "120 ml", "1/2 cup", "cup", 120.0, "For the Coconut Nước Chấm"),
            RegisteredIngredient("Fish Sauce (premium)", "45 ml", "3 tbsp", "tbsp", 45.0, "For the Coconut Nước Chấm"),
            RegisteredIngredient("Fresh Lime Juice", "30 ml", "2 tbsp", "tbsp", 30.0, "For the Coconut Nước Chấm"),
            RegisteredIngredient("Soy Sauce", "15 ml", "1 tbsp", "tbsp", 15.0, "For the Coconut Nước Chấm"),
            RegisteredIngredient("Toasted Sesame Oil", "5 ml", "1 tsp", "tsp", 5.0, "For the Coconut Nước Chấm"),
            RegisteredIngredient("Jalapeño Pepper (finely diced)", "25 g", "1 medium", "pepper", 25.0, "For the Coconut Nước Chấm"),
            RegisteredIngredient("Brown Sugar or Palm Sugar", "15 g", "1 tbsp", "tbsp", 15.0, "For the Coconut Nước Chấm"),
            RegisteredIngredient("Fresh Cilantro (chopped)", "15 g", "1/4 cup", "cup", 15.0, "For the Crunchy Garnish"),
            RegisteredIngredient("Green Onions (thinly sliced)", "30 g", "3 stalks", "stalks", 30.0, "For the Crunchy Garnish"),
            RegisteredIngredient("Roasted Peanuts (smashed)", "35 g", "1/4 cup", "cup", 35.0, "For the Crunchy Garnish"),
            RegisteredIngredient("Pork Rinds / Chicharrones (smashed)", "25 g", "1/2 cup", "cup", 25.0, "For the Crunchy Garnish"),
        ],
        baseline_steps=[
            "Pour 950 ml (4 cups) neutral oil into a 5-quart Dutch oven and heat over medium-high heat until it reaches 185°C / 365°F on a deep-fry thermometer.",
            "Trim stem ends from 680 g (1.5 lbs) Brussels sprouts and cut each sprout in half lengthwise; dry thoroughly with paper towels.",
            "In a large bowl, whisk together 120 ml (1/2 cup) coconut milk, 45 ml (3 tbsp) fish sauce, 30 ml (2 tbsp) fresh lime juice, 15 ml (1 tbsp) soy sauce, 5 ml (1 tsp) toasted sesame oil, 15 g (1 tbsp) brown sugar, and 25 g (1 medium) finely diced jalapeño until uniform.",
            "Working in two batches, carefully lower half of the 680 g halved Brussels sprouts into the hot oil using a spider strainer.",
            "Deep-fry for 4 to 5 minutes, stirring gently, until sprout leaves are deeply golden brown with dark crispy charred edges.",
            "Remove sprouts with the spider and transfer to a rimmed baking sheet lined with paper towels to drain for 1 minute.",
            "Fry the second batch of sprouts, drain briefly, and immediately dump all hot sprouts into the mixing bowl with the coconut dressing.",
            "Toss vigorously with tongs so the hot porous sprout layers pull in the savory dressing.",
            "Just before plating, add 15 g (1/4 cup) chopped cilantro, 30 g (3 stalks) sliced green onions, 35 g (1/4 cup) smashed roasted peanuts, and 25 g (1/2 cup) smashed pork rinds.",
            "Give two quick folds to distribute crunchy elements evenly, transfer immediately to a wide serving platter, and serve piping hot.",
        ],
        baseline_timing=[
            {"Phase": "Oil Heat & Dressing Whisk", "Duration (min)": "10 mins"},
            {"Phase": "Two-Batch Deep Fry", "Duration (min)": "10 mins"},
            {"Phase": "Hot Toss & Garnish", "Duration (min)": "3 mins"},
            {"Phase": "Total Time", "Duration (min)": "23 mins active"},
        ],
        baseline_macros={
            "calories": 260, "protein": 7.0, "fat": 19.0, "carbs": 16.0, "net_carbs": 11.0, "fiber": 5.0, "sodium": 680, "serving_size": 180
        },
        prep_notes=[
            "Ensure the halved sprouts are completely bone-dry before lowering into hot oil; any water droplets cause dangerous oil spattering.",
            "Have the dressing whisked and garnishes prepped before frying begins, as sprouts must be tossed while screaming hot.",
        ],
        chefs_notes=[
            "Vegetal Sponge Principle: Deep-frying flashes internal moisture out of the sprout leaves, creating dry, hollow micro-chambers that suction up the coconut-lime sauce like a sponge upon contact.",
            "Chicharrón Crunch Shield: Folding in crushed pork rinds and peanuts at the very last second before plating guarantees explosive crunch without sogginess.",
        ],
        why_it_works=[
            "Deep-frying produces shattering crisp leaves that cannot be achieved by standard steaming or gentle roasting.",
            "An unheated coconut-lime emulsion preserves bright citric punch and sharp jalapeño heat.",
            "A dual garnish of smashed peanuts and pork rinds delivers deep multidimensional crunch.",
        ],
        flavor_axes=[
            {"name": "Sweet", "score": 5}, {"name": "Tang", "score": 8}, {"name": "Bitter", "score": 3},
            {"name": "Savory", "score": 9}, {"name": "Umami", "score": 9}, {"name": "Heat", "score": 6}
        ],
        variants={
            "weeknight": VariantData(
                name="weeknight",
                title="450°F Sheet-Pan Blistered Vietnamese Brussels Sprouts",
                overview="Zero deep-fryer spatter: sprouts are roasted cut-side down at 450°F until deeply charred, then tossed in quick coconut-lime dressing.",
                why_it_works=[
                    "Screaming-hot sheet pan roasting creates dark Maillard blistering without a pot of hot frying oil.",
                    "One-bowl tossing keeps weeknight cleanup minimal."
                ],
                sections={
                    "For the Roasted Sprouts": [
                        {"name": "Brussels Sprouts (trimmed & halved)", "qty_metric": "680 g", "qty_imperial": "1.5 lbs", "unit": "lbs"},
                        {"name": "Neutral Cooking Oil", "qty_metric": "30 ml", "qty_imperial": "2 tbsp", "unit": "tbsp"},
                        {"name": "Kosher Salt", "qty_metric": "2 g", "qty_imperial": "1/2 tsp", "unit": "tsp"},
                    ],
                    "For the Sauce & Crunch": [
                        {"name": "Coconut Milk", "qty_metric": "120 ml", "qty_imperial": "1/2 cup", "unit": "cup"},
                        {"name": "Fish Sauce", "qty_metric": "45 ml", "qty_imperial": "3 tbsp", "unit": "tbsp"},
                        {"name": "Fresh Lime Juice", "qty_metric": "30 ml", "qty_imperial": "2 tbsp", "unit": "tbsp"},
                        {"name": "Soy Sauce & Sesame Oil", "qty_metric": "20 ml", "qty_imperial": "1 tbsp + 1 tsp", "unit": "tbsp"},
                        {"name": "Brown Sugar & Diced Jalapeño", "qty_metric": "40 g", "qty_imperial": "1 tbsp + 1 pepper", "unit": "tbsp"},
                        {"name": "Cilantro & Green Onions", "qty_metric": "45 g", "qty_imperial": "1/2 cup combined", "unit": "cup"},
                        {"name": "Smashed Peanuts & Pork Rinds", "qty_metric": "60 g", "qty_imperial": "3/4 cup combined", "unit": "cup"},
                    ]
                },
                steps=[
                    "Preheat oven to 230°C / 450°F with a heavy rimmed baking sheet on the bottom rack.",
                    "Trim and halve 680 g (1.5 lbs) Brussels sprouts, then toss in a bowl with 30 ml (2 tbsp) neutral oil and 2 g (1/2 tsp) kosher salt.",
                    "Carefully spread sprouts cut-side-down onto the screaming-hot baking sheet and roast for 20 to 22 minutes until bottoms are dark golden and blistered.",
                    "While roasting, whisk 120 ml (1/2 cup) coconut milk, 45 ml (3 tbsp) fish sauce, 30 ml (2 tbsp) lime juice, 15 ml (1 tbsp) soy sauce, 5 ml (1 tsp) sesame oil, 15 g (1 tbsp) brown sugar, and 25 g (1 medium) diced jalapeño in a large bowl.",
                    "Transfer roasted blistered sprouts directly into the bowl of dressing and toss to coat.",
                    "Fold in 15 g (1/4 cup) cilantro, 30 g (3 stalks) green onions, 35 g (1/4 cup) crushed peanuts, and 25 g (1/2 cup) crushed pork rinds, and serve immediately."
                ],
                timing=[
                    {"Phase": "Sheet Pan Pre-Heat & Toss", "Duration (min)": "5 mins"},
                    {"Phase": "450°F Blister Roast", "Duration (min)": "22 mins"},
                    {"Phase": "Sauce Toss & Garnish", "Duration (min)": "3 mins"},
                    {"Phase": "Total Time", "Duration (min)": "30 mins active"},
                ],
                macros={"calories": 240, "protein": 7.0, "fat": 15.0, "carbs": 18.0, "net_carbs": 13.0, "fiber": 5.0, "sodium": 670, "serving_size": 180}
            ),
            "marriage": VariantData(
                name="marriage",
                title="Duck-Fat Blistered Sprouts with Coconut-Lime Espuma & Candied Chili Peanuts",
                overview="Fine-dining elevation: sprouts blistered in duck fat, tossed in aerated coconut cream nước chấm, and crowned with candied sweet-heat chili peanuts.",
                why_it_works=[
                    "Rendered duck fat imparts unmatched savory depth and a glass-like crunch to blistered sprout leaves.",
                    "Candied chili peanuts add brittle sweetness that contrasts against funky fish sauce."
                ],
                sections={
                    "For the Duck-Fat Sprouts": [
                        {"name": "Rendered Duck Fat", "qty_metric": "950 ml", "qty_imperial": "4 cups", "unit": "cups"},
                        {"name": "Brussels Sprouts (trimmed & halved)", "qty_metric": "680 g", "qty_imperial": "1.5 lbs", "unit": "lbs"},
                    ],
                    "For the Aerated Coconut Dressing": [
                        {"name": "Thick Coconut Cream", "qty_metric": "120 ml", "qty_imperial": "1/2 cup", "unit": "cup"},
                        {"name": "Red Boat Fish Sauce", "qty_metric": "45 ml", "qty_imperial": "3 tbsp", "unit": "tbsp"},
                        {"name": "Fresh Lime Juice & Tamari", "qty_metric": "45 ml", "qty_imperial": "3 tbsp", "unit": "tbsp"},
                        {"name": "Toasted Sesame Oil & Jalapeño", "qty_metric": "30 g", "qty_imperial": "1 tsp + 1 pepper", "unit": "g"},
                    ],
                    "For the Candied Chili Peanuts & Garnish": [
                        {"name": "Roasted Peanuts (candied in palm sugar & chili)", "qty_metric": "35 g", "qty_imperial": "1/4 cup", "unit": "cup"},
                        {"name": "Artisanal Chicharrones (smashed)", "qty_metric": "25 g", "qty_imperial": "1/2 cup", "unit": "cup"},
                        {"name": "Micro-Cilantro & Shaved Green Onions", "qty_metric": "45 g", "qty_imperial": "1/2 cup combined", "unit": "cup"},
                    ]
                },
                steps=[
                    "Heat 950 ml (4 cups) rendered duck fat (or peanut oil enriched with duck fat) in a Dutch oven to 185°C / 365°F.",
                    "Fry 680 g (1.5 lbs) halved Brussels sprouts in two batches for 4 minutes each until beautifully caramelized and brittle; drain on paper towels.",
                    "In a blender, aerate 120 ml (1/2 cup) thick coconut cream, 45 ml (3 tbsp) Red Boat fish sauce, 30 ml (2 tbsp) lime juice, 15 ml (1 tbsp) tamari, 5 ml (1 tsp) sesame oil, and 25 g (1 medium) minced jalapeño into a light, velvety emulsion.",
                    "In a small pan, toss 35 g (1/4 cup) roasted peanuts with 15 g (1 tbsp) palm sugar and 1 g (1/4 tsp) chili powder over low heat for 3 minutes until candied; cool and smash.",
                    "Toss hot sprouts in half the aerated coconut sauce, mound on a warm ceramic platter, and spoon remaining sauce over top.",
                    "Crown with candied chili peanuts, 25 g (1/2 cup) crushed artisanal chicharrones, 15 g (1/4 cup) micro-cilantro, and 30 g (3 stalks) shaved green onions."
                ],
                timing=[
                    {"Phase": "Duck Fat Fry", "Duration (min)": "12 mins"},
                    {"Phase": "Sauce Aeration & Peanut Candying", "Duration (min)": "8 mins"},
                    {"Phase": "Plating & Garnish", "Duration (min)": "4 mins"},
                    {"Phase": "Total Time", "Duration (min)": "24 mins active"},
                ],
                macros={"calories": 280, "protein": 8.0, "fat": 21.0, "carbs": 17.0, "net_carbs": 12.0, "fiber": 5.0, "sodium": 700, "serving_size": 190}
            ),
            "keto": VariantData(
                name="keto",
                title="Zero-Sugar Crispy Chicharrón Vietnamese Brussels Sprouts",
                overview="Naturally low-carb: deep-fried sprouts tossed in coconut cream and fish sauce sweetened with monkfruit, loaded with extra crispy pork rinds.",
                why_it_works=[
                    "Sprouts fried in clean avocado or peanut oil keep carbohydrates naturally low.",
                    "Allulose replicates palm sugar glaze body with zero glycemic index."
                ],
                sections={
                    "For the Keto Sprouts": [
                        {"name": "Brussels Sprouts (trimmed & halved)", "qty_metric": "680 g", "qty_imperial": "1.5 lbs", "unit": "lbs"},
                        {"name": "Peanut or Avocado Oil (for frying)", "qty_metric": "950 ml", "qty_imperial": "4 cups", "unit": "cups"},
                    ],
                    "For the Sugar-Free Sauce": [
                        {"name": "Thick Coconut Cream", "qty_metric": "120 ml", "qty_imperial": "1/2 cup", "unit": "cup"},
                        {"name": "Fish Sauce", "qty_metric": "45 ml", "qty_imperial": "3 tbsp", "unit": "tbsp"},
                        {"name": "Fresh Lime Juice", "qty_metric": "30 ml", "qty_imperial": "2 tbsp", "unit": "tbsp"},
                        {"name": "Tamari Soy Sauce & Sesame Oil", "qty_metric": "20 ml", "qty_imperial": "1 tbsp + 1 tsp", "unit": "tbsp"},
                        {"name": "Diced Jalapeño", "qty_metric": "25 g", "qty_imperial": "1 medium", "unit": "pepper"},
                        {"name": "Allulose or Monkfruit Sweetener", "qty_metric": "10 g", "qty_imperial": "2 tsp", "unit": "tsp"},
                    ],
                    "For the High-Crunch Topping": [
                        {"name": "Crushed Pork Rinds (chicharrones)", "qty_metric": "40 g", "qty_imperial": "3/4 cup", "unit": "cup"},
                        {"name": "Smashed Roasted Peanuts", "qty_metric": "35 g", "qty_imperial": "1/4 cup", "unit": "cup"},
                        {"name": "Cilantro & Green Onions", "qty_metric": "45 g", "qty_imperial": "1/2 cup combined", "unit": "cup"},
                    ]
                },
                steps=[
                    "Heat 950 ml (4 cups) peanut oil or avocado oil in a Dutch oven to 185°C / 365°F.",
                    "Deep-fry 680 g (1.5 lbs) halved Brussels sprouts in two batches for 4 to 5 minutes until crispy and dark golden; drain on paper towels.",
                    "In a mixing bowl, whisk 120 ml (1/2 cup) coconut cream, 45 ml (3 tbsp) fish sauce, 30 ml (2 tbsp) fresh lime juice, 15 ml (1 tbsp) tamari, 5 ml (1 tsp) sesame oil, 25 g (1 medium) diced jalapeño, and 10 g (2 tsp) allulose.",
                    "Toss hot fried sprouts in the sauce until thoroughly coated.",
                    "Gently fold in 15 g (1/4 cup) fresh cilantro, 30 g (3 stalks) sliced green onions, 35 g (1/4 cup) crushed peanuts, and an extra-generous 40 g (3/4 cup) crushed pork rinds.",
                    "Plate immediately, delivering crisp crunch with under 4g net carbs per serving."
                ],
                timing=[
                    {"Phase": "Oil Heat & Keto Sauce Whisk", "Duration (min)": "8 mins"},
                    {"Phase": "Two-Batch Deep Fry", "Duration (min)": "10 mins"},
                    {"Phase": "Toss & High-Crunch Fold", "Duration (min)": "3 mins"},
                    {"Phase": "Total Time", "Duration (min)": "21 mins active"},
                ],
                macros={"calories": 255, "protein": 9.0, "fat": 20.0, "carbs": 8.0, "net_carbs": 4.0, "fiber": 4.0, "sodium": 690, "serving_size": 180}
            )
        }
    )
}
