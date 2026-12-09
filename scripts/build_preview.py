import os, glob, json, re
from web.api.parser import parse_recipe_markdown, list_dishes, parse_flavor_profile

html_path = r'C:\Users\User\.gemini\antigravity\brain\bbab5f6e-e87e-41c3-8e31-5a881b8bed95\kitchen_companion_preview.html'

def get_base_grams(qty_str):
    if not qty_str:
        return None
    m = re.search(r'([\d\.]+)\s*(kg|g)\b', qty_str)
    if m:
        val = float(m.group(1))
        unit = m.group(2)
        return round(val * 1000 if unit == 'kg' else val, 1)
    return None

def format_step_tokens(step_text):
    def repl(m):
        qty = m.group(1)
        unit = m.group(2)
        return '{' + qty + '|' + unit + '}'
    pattern = r'\b(\d+(?:\.\d+)?)\s*(kg|g|tbsp|tsp|cups?|cloves?|fillets?|sticks?|slices?|batons?|pieces?|each)\b'
    res = re.sub(pattern, repl, step_text)
    return res

variant_titles = {
    'baseline': 'Classic Pitmaster Smoked (Baseline)',
    'weeknight': 'Weeknight Air Fryer (Under 25 Mins)',
    'marriage': 'Elevated Wagyu & Smoked Gouda',
    'keto': 'Low-Carb Keto Pitmaster (4.5g Net Carbs)',
    'dairyfree': 'Dairy-Free Jalapeño Popper',
    'vegetarian': 'Vegetarian Edition',
    'vegan': 'Vegan Edition'
}

chili_variant_titles = {
    'baseline': 'Classic Slow-Braised Short Rib Chili',
    'weeknight': 'Weeknight Pressure Cooker (Under 40 Mins)',
    'marriage': 'Restaurant Edition (Braised Wagyu)',
    'vegetarian': 'Vegetarian (King Oyster Burnt Ends)',
    'vegan': 'Vegan (Roasted Shiitake & Kombu)',
    'dairyfree': 'Dairy-Free (Cashew-Lime Crema)',
    'keto': 'Low-Carb (Black Soybeans & Tallow)'
}

crab_variant_titles = {
    'baseline': 'Classic Cast-Iron Seared (Baseline)',
    'weeknight': 'Weeknight High-Broil (Under 20 Mins)',
    'keto': 'Keto Crispy Chicharrón Medallions'
}

brisket_variant_titles = {
    'baseline': '30-Hour Sous Vide & Monté au Beurre (Baseline)',
    'weeknight': 'Tuesday Night Pressure Cooker (90 Mins)',
    'marriage': 'Passover Seder Dutch Oven Braise'
}

bun_variant_titles = {
    'baseline': 'Charcoal-Grilled Lemongrass Pork Bowl (Baseline)',
    'weeknight': '30-Minute High-Broil Bowl',
    'keto': 'Keto Shirataki & Herb Bowl'
}

cheesesteak_variant_titles = {
    'baseline': 'Cast-Iron Leftover Ribeye (Baseline)',
    'weeknight': '10-Minute Skillet Shaved Beef',
    'keto': 'Breadless Skillet Bowl (4g Net Carbs)'
}

tortilla_soup_variant_titles = {
    'baseline': 'The Layered Authority (Baseline)',
    'weeknight': '30-Minute Communal One-Pot',
    'marriage': 'Velvet-with-Edges Strained Bisque',
    'keto': 'Keto Chicken Cream Soup (Chicharrón Crumble)'
}

flavor_axes_lookup = {
    'battle_eggs': [
        {'name': 'Sweet', 'score': 2}, {'name': 'Sour', 'score': 2}, {'name': 'Bitter', 'score': 2},
        {'name': 'Salty', 'score': 8}, {'name': 'Umami', 'score': 9}, {'name': 'Heat', 'score': 4}
    ],
    'blue_crab_medallions': [
        {'name': 'Sweet', 'score': 7}, {'name': 'Sour', 'score': 6}, {'name': 'Bitter', 'score': 1},
        {'name': 'Salty', 'score': 8}, {'name': 'Umami', 'score': 8}, {'name': 'Heat', 'score': 3}
    ],
    'seder_brisket': [
        {'name': 'Sweet', 'score': 6}, {'name': 'Sour', 'score': 7}, {'name': 'Bitter', 'score': 2},
        {'name': 'Salty', 'score': 9}, {'name': 'Umami', 'score': 9}, {'name': 'Heat', 'score': 3}
    ],
    'bun_thit_nuong': [
        {'name': 'Sweet', 'score': 6}, {'name': 'Sour', 'score': 8}, {'name': 'Bitter', 'score': 2},
        {'name': 'Salty', 'score': 8}, {'name': 'Umami', 'score': 9}, {'name': 'Heat', 'score': 6}
    ],
    'cheesesteak': [
        {'name': 'Sweet', 'score': 2}, {'name': 'Sour', 'score': 3}, {'name': 'Bitter', 'score': 1},
        {'name': 'Salty', 'score': 9}, {'name': 'Umami', 'score': 9}, {'name': 'Heat', 'score': 4}
    ],
    'chicken_tortilla_soup': [
        {'name': 'Sweet', 'score': 3}, {'name': 'Sour', 'score': 6}, {'name': 'Bitter', 'score': 2},
        {'name': 'Salty', 'score': 8}, {'name': 'Umami', 'score': 9}, {'name': 'Heat', 'score': 5}
    ],
    'chili_de_niles': [
        {'name': 'Sweet', 'score': 4}, {'name': 'Sour', 'score': 5}, {'name': 'Bitter', 'score': 3},
        {'name': 'Salty', 'score': 9}, {'name': 'Umami', 'score': 10}, {'name': 'Heat', 'score': 7}
    ]
}

dishes_dict = {}

dishes_list = list_dishes('recipes')
for d in dishes_list:
    slug = d.slug
    variants_for_dish = {}
    dish_fp_path = os.path.join('.livingkitchen', slug, 'flavor_profile.md')
    parsed_fp = parse_flavor_profile(slug, dish_fp_path) if os.path.exists(dish_fp_path) else None
    if parsed_fp and parsed_fp.axes:
        dish_axes = [{'name': a.name, 'score': int(a.score)} for a in parsed_fp.axes]
    else:
        dish_axes = flavor_axes_lookup.get(slug, flavor_axes_lookup['battle_eggs'])
    
    for f in sorted(glob.glob(f'recipes/{slug}/*.md')):
        if 'original' in f:
            continue
        vname = os.path.basename(f).replace('.md', '')
        parsed = parse_recipe_markdown(slug, vname, f)
        
        sections = []
        for s in parsed.ingredient_sections:
            items = []
            for it in s.items:
                items.append({
                    'name': it.name,
                    'baseGrams': it.grams or get_base_grams(it.qty_metric),
                    'metric': it.qty_metric or '',
                    'imperial': it.qty_imperial or ''
                })
            sections.append({
                'title': s.title,
                'items': items
            })
        
        steps = []
        for step in parsed.procedure:
            tok_text = format_step_tokens(step.text)
            steps.append({
                'num': step.step_number,
                'text': tok_text
            })
            
        macros = {
            'cal': int(parsed.macros.calories) if parsed.macros and parsed.macros.calories else 800,
            'prot': parsed.macros.protein if parsed.macros and parsed.macros.protein else 40.0,
            'fat': parsed.macros.fat if parsed.macros and parsed.macros.fat else 50.0,
            'carbs': parsed.macros.carbs if parsed.macros and parsed.macros.carbs else 15.0,
            'sodium': int(parsed.macros.sodium) if parsed.macros and parsed.macros.sodium else 1100
        }
        
        overview_text = parsed.overview.strip().lstrip('- ').split('\n')[0].strip() if parsed.overview else ''
        
        title_display = variant_titles.get(vname, vname.title())
        if slug == 'blue_crab_medallions':
            title_display = crab_variant_titles.get(vname, vname.title())
        elif slug == 'seder_brisket':
            title_display = brisket_variant_titles.get(vname, vname.title())
        elif slug == 'bun_thit_nuong':
            title_display = bun_variant_titles.get(vname, vname.title())
        elif slug == 'cheesesteak':
            title_display = cheesesteak_variant_titles.get(vname, vname.title())
        elif slug == 'chicken_tortilla_soup':
            title_display = tortilla_soup_variant_titles.get(vname, vname.title())
        elif slug == 'chili_de_niles':
            title_display = chili_variant_titles.get(vname, vname.title())
        elif parsed.title and len(parsed.title.strip()) > 3 and vname != 'baseline':
            title_display = parsed.title.strip()
            
        variants_for_dish[vname] = {
            'title': title_display,
            'recipe_title': parsed.title,
            'desc': overview_text,
            'deck': overview_text,
            'servings': parsed.default_servings or 6,
            'why_it_works': parsed.why_it_works,
            'chefs_notes': parsed.chefs_notes,
            'macros': macros,
            'axes': dish_axes,
            'sections': sections,
            'steps': steps
        }
        
    dishes_dict[slug] = {
        'slug': slug,
        'title': d.title,
        'category': d.category,
        'kicker': d.kicker,
        'active_time': d.active_time,
        'total_time': d.total_time,
        'calories': d.calories,
        'why_highlight': d.why_it_works_highlight,
        'description': d.description,
        'available_variants': d.available_variants,
        'variants': variants_for_dish
    }

print('All dishes loaded:', list(dishes_dict.keys()))

full_html = f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>Cook's Proving Ground — Powered by AutoMise</title>
  <script src="https://www.gstatic.com/antigravity/web/dev/tailwindcss.min.js"></script>
  <style>
    .serif-title {{ font-family: Georgia, Cambria, "Times New Roman", Times, serif; }}
    .no-scrollbar::-webkit-scrollbar {{ display: none; }}
    .no-scrollbar {{ -ms-overflow-style: none; scrollbar-width: none; }}
  </style>
</head>
<body class="bg-[#fbfaf8] text-[#222222] antialiased font-sans">
  <div class="min-h-screen flex flex-col">
    
    <!-- Serious Eats Editorial Masthead -->
    <header class="border-b border-[#e6e4df] bg-white sticky top-0 z-40 shadow-2xs">
      <div class="max-w-6xl mx-auto px-4 sm:px-6 py-4 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <div class="text-3xl sm:text-4xl font-serif font-black tracking-tighter text-[#111111] cursor-pointer" onclick="showHome()">
            COOK'S <span class="text-[#c8102e]">PROVING GROUND</span>
          </div>
          <div class="text-[10px] uppercase font-mono tracking-widest text-[#777777]">
            Empirical Gastronomy, Live Fire &amp; Flavor Trials • Powered by AutoMise
          </div>
        </div>

        <div class="flex items-center space-x-3">
          <div class="relative w-full sm:w-64" id="search-container">
            <input
              type="text"
              id="search-input"
              oninput="onSearch(this.value)"
              placeholder="Search recipes, ingredients..."
              class="w-full bg-[#fbfaf8] border border-[#d3d0c9] hover:border-[#111111] text-[#111111] text-xs rounded px-3 py-2 pl-7 outline-none focus:border-[#c8102e] transition"
            />
            <div class="absolute inset-y-0 left-0 pl-2.5 flex items-center pointer-events-none text-stone-400 text-xs">
              🔍
            </div>
          </div>

          <a href="http://127.0.0.1:8000" target="_blank" class="px-3.5 py-2 rounded bg-[#c8102e] hover:bg-[#a30c24] text-white font-semibold text-xs tracking-wider uppercase transition shadow-xs whitespace-nowrap">
            Open Full App ↗
          </a>
        </div>
      </div>

      <!-- Serious Eats Category Bar -->
      <div class="border-t border-stone-100 bg-white" id="category-bar">
        <div class="max-w-6xl mx-auto px-4 sm:px-6 flex items-center space-x-2 overflow-x-auto py-2 text-xs font-semibold uppercase tracking-wider text-stone-600 no-scrollbar">
          <button onclick="setCategory('All Recipes')" id="cat-all" class="cat-btn px-3 py-1.5 rounded whitespace-nowrap bg-[#c8102e] text-white">All Recipes</button>
          <button onclick="setCategory('Soups, Stews &amp; Braises')" id="cat-soups" class="cat-btn px-3 py-1.5 rounded whitespace-nowrap hover:text-[#c8102e] hover:bg-stone-50">Soups &amp; Stews</button>
          <button onclick="setCategory('Tailgate, Smoke &amp; Grill')" id="cat-tailgate" class="cat-btn px-3 py-1.5 rounded whitespace-nowrap hover:text-[#c8102e] hover:bg-stone-50">Tailgate &amp; Smoke</button>
          <button onclick="setCategory('Weeknight Fast')" id="cat-weeknight" class="cat-btn px-3 py-1.5 rounded whitespace-nowrap hover:text-[#c8102e] hover:bg-stone-50">Weeknight Quick</button>
          <button onclick="setCategory('Low-Carb &amp; Keto')" id="cat-keto" class="cat-btn px-3 py-1.5 rounded whitespace-nowrap hover:text-[#c8102e] hover:bg-stone-50">Low-Carb &amp; Keto</button>
        </div>
      </div>
    </header>

    <!-- VIEW 1: HOME PAGE (SERIOUS EATS INDEX) -->
    <div id="home-view" class="flex-1 max-w-6xl w-full mx-auto px-4 sm:px-6 py-8 space-y-12">
      <!-- Lead Editorial Spotlight Card -->
      <section id="hero-section" class="bg-white border border-[#e6e4df] rounded-lg overflow-hidden shadow-xs hover:border-stone-400 transition">
        <div class="p-6 sm:p-10 space-y-4">
          <div class="flex flex-wrap items-center justify-between gap-2 border-b border-stone-100 pb-3">
            <span class="text-xs font-mono font-bold tracking-widest uppercase text-[#c8102e]" id="hero-kicker">
              THE FOOD LAB • DEFINITIVE RECIPE
            </span>
            <span class="text-[11px] font-mono text-[#777777]" id="hero-category">
              Soups, Stews &amp; Braises
            </span>
          </div>

          <h1
            id="hero-title"
            onclick="openRecipe(heroDishSlug)"
            class="text-3xl sm:text-5xl font-serif font-bold text-[#111111] tracking-tight leading-tight hover:text-[#c8102e] transition cursor-pointer"
          >
            Chili de Niles
          </h1>

          <div class="flex flex-wrap items-center gap-x-4 text-xs text-[#777777]">
            <span>By <strong class="text-[#111111]">Cook's Proving Ground</strong></span>
            <span>•</span>
            <span>Rigorously tested for home cooks</span>
          </div>

          <p class="text-base sm:text-lg text-[#333333] font-serif leading-relaxed max-w-4xl" id="hero-desc">
            A definitive Texas-meets-Oaxaca chili built on culinary precision. Features hand-chopped, double-seared beef short ribs, a complex toasted purée of four Mexican chile varieties, and a deep umami foundation of unsweetened dark chocolate, freshly ground coffee, oil-packed anchovies, soy sauce, and Marmite.
          </p>

          <div id="hero-why-box" class="bg-[#fcfbf9] border-l-4 border-[#c8102e] border-y border-r border-[#e6e4df] rounded-r p-4 text-xs sm:text-sm font-serif text-[#333333] space-y-1">
            <span class="font-mono uppercase font-bold text-[10px] text-[#c8102e] block tracking-wider">
              Why This Recipe Works
            </span>
            <p class="italic" id="hero-why-text">
              "Brining dried kidney beans in a 1.5% salt solution replaces calcium and magnesium in the skins with sodium, ensuring uniform tenderness without blowout during the long braise."
            </p>
          </div>

          <div class="pt-3 flex flex-wrap items-center justify-between gap-4 border-t border-stone-100">
            <div class="flex flex-wrap items-center gap-x-6 gap-y-2 text-xs">
              <div>
                <span class="text-[#777777] uppercase font-mono text-[10px] block">Active Prep</span>
                <span class="font-semibold text-[#111111]" id="hero-prep">45 mins</span>
              </div>
              <div>
                <span class="text-[#777777] uppercase font-mono text-[10px] block">Cook Time</span>
                <span class="font-semibold text-[#111111]" id="hero-cook">3 hrs 30 mins</span>
              </div>
              <div>
                <span class="text-[#777777] uppercase font-mono text-[10px] block">Yield</span>
                <span class="font-semibold text-[#111111]" id="hero-yield">8 servings</span>
              </div>
              <div>
                <span class="text-[#777777] uppercase font-mono text-[10px] block">Calories</span>
                <span class="font-semibold text-[#111111]" id="hero-cals">1,199 kcal</span>
              </div>
            </div>

            <button
              onclick="openRecipe(heroDishSlug)"
              class="px-5 py-2.5 rounded bg-[#c8102e] hover:bg-[#a30c24] text-white font-semibold text-xs tracking-wider uppercase transition shadow-xs flex items-center space-x-2"
            >
              <span>Explore Recipe &amp; Variations</span>
              <span>→</span>
            </button>
          </div>

          <div class="pt-2 flex flex-wrap items-center gap-1.5 text-[11px]" id="hero-variants">
            <!-- Injected via JS -->
          </div>
        </div>
      </section>

      <!-- Dynamic Recipe Grid -->
      <section class="space-y-4">
        <div class="flex items-baseline justify-between border-b-2 border-[#111111] pb-2">
          <h2 class="text-2xl sm:text-3xl font-serif font-bold text-[#111111] tracking-tight" id="grid-header">
            All Tested Recipes
          </h2>
          <span class="text-xs font-mono uppercase tracking-wider text-[#777777]" id="grid-count">
            2 Recipes Tested
          </span>
        </div>

        <div class="grid grid-cols-1 md:grid-cols-2 gap-8" id="recipes-grid">
          <!-- Injected via JS -->
        </div>
      </section>

      <!-- Serious Eats Culinary Science Featurettes -->
      <section class="bg-white border border-[#e6e4df] rounded-lg p-6 sm:p-8 space-y-6">
        <div class="border-b border-stone-100 pb-3 flex items-baseline justify-between">
          <h2 class="text-xl sm:text-2xl font-serif font-bold text-[#111111] tracking-tight">
            Culinary Science &amp; Test Kitchen Principles
          </h2>
          <span class="text-[11px] font-mono text-[#777777] uppercase tracking-wider">
            The Proving Ground Philosophy
          </span>
        </div>

        <div class="grid grid-cols-1 md:grid-cols-3 gap-6 text-xs sm:text-sm text-[#333333] font-serif">
          <div class="space-y-2 border-l-2 border-[#c8102e] pl-4">
            <h3 class="font-bold text-base text-[#111111]">
              1. Maillard Fond &amp; Deep Caramelization
            </h3>
            <p class="text-stone-600 leading-relaxed text-xs">
              Hard-searing proteins over dry, high heat causes amino acids and sugars to recombine into hundreds of savory flavor compounds that form the bedrock of complex braises.
            </p>
          </div>

          <div class="space-y-2 border-l-2 border-stone-300 pl-4">
            <h3 class="font-bold text-base text-[#111111]">
              2. Moisture Barriers in Stuffed Meats
            </h3>
            <p class="text-stone-600 leading-relaxed text-xs">
              Enclosing melting cheese inside steamed allium petals prevents hot steam from escaping and stops dairy fat blowouts before the exterior bacon or crust has crisped.
            </p>
          </div>

          <div class="space-y-2 border-l-2 border-stone-300 pl-4">
            <h3 class="font-bold text-base text-[#111111]">
              3. Toasting Whole Dried Chiles
            </h3>
            <p class="text-stone-600 leading-relaxed text-xs">
              Gently dry-roasting whole dried Mexican chiles in a Dutch oven awakens delicate volatile essential oils, unlocking deep dried-fruit and smoky notes without scorching.
            </p>
          </div>
        </div>
      </section>

      <!-- Test Kitchen Dispatch Newsletter Box -->
      <section class="bg-stone-100 border border-stone-200 rounded-lg p-6 sm:p-8 flex flex-col sm:flex-row items-center justify-between gap-6">
        <div class="space-y-1 max-w-xl text-center sm:text-left">
          <h3 class="text-lg font-serif font-bold text-[#111111]">
            The Test Kitchen Dispatch
          </h3>
          <p class="text-xs text-stone-600 font-serif leading-relaxed">
            Every recipe in Cook's Proving Ground is empirically developed, stress-tested for real fire and weeknight cooking, and compiled with AutoMise.
          </p>
        </div>

        <div class="flex items-center space-x-2 w-full sm:w-auto">
          <input
            type="email"
            placeholder="Enter your email"
            class="bg-white border border-stone-300 text-xs rounded px-3 py-2 text-[#111111] outline-none focus:border-[#c8102e] w-full sm:w-56"
          />
          <button class="px-4 py-2 bg-[#c8102e] hover:bg-[#a30c24] text-white font-semibold text-xs rounded uppercase tracking-wider transition shrink-0">
            Subscribe
          </button>
        </div>
      </section>
    </div>

    <!-- VIEW 2: RECIPE VIEWER PAGE -->
    <div id="recipe-view" class="flex-1 max-w-5xl w-full mx-auto px-4 sm:px-6 py-8 space-y-8 hidden">
      <!-- Top Action Bar -->
      <div class="flex items-center justify-between border-b border-[#e6e4df] pb-4">
        <button
          onclick="showHome()"
          class="text-xs font-semibold uppercase tracking-wider text-stone-600 hover:text-[#c8102e] px-3.5 py-1.5 border border-[#e6e4df] rounded bg-white hover:bg-stone-50 transition shadow-2xs flex items-center space-x-1.5"
        >
          <span>← Back to All Recipes</span>
        </button>

        <div class="flex items-center space-x-3">
          <select
            id="dish-dropdown-switcher"
            onchange="openRecipe(this.value)"
            class="bg-white border border-[#d3d0c9] text-xs font-semibold rounded px-2.5 py-1.5 pr-7 text-[#111111] cursor-pointer outline-none focus:border-[#c8102e]"
          >
            <!-- Injected via JS -->
          </select>
        </div>
      </div>

      <!-- Recipe Header & Byline -->
      <div class="space-y-2 pb-4 border-b border-[#e6e4df]">
        <div class="text-[11px] font-mono uppercase tracking-widest text-[#777777]" id="rv-breadcrumbs">
          Recipes / Soups &amp; Stews / Chili / Classic
        </div>
        <h1 class="text-3xl sm:text-5xl font-bold serif-title text-[#111111] tracking-tight leading-tight" id="rv-title">
          Recipe Title
        </h1>
        <div class="text-xs text-[#777777] flex items-center space-x-3">
          <span>By <strong>Cook's Proving Ground</strong></span>
          <span>•</span>
          <span>Tested &amp; developed for home cooks</span>
        </div>
        <p class="text-base sm:text-lg text-[#333333] serif-title italic pt-1 leading-relaxed" id="rv-deck">
          Recipe summary deck.
        </p>
      </div>

      <!-- Recipe Variation Dropdown (Under Summary) -->
      <div class="bg-white border border-[#e6e4df] rounded p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-3 shadow-2xs">
        <div class="space-y-1">
          <label for="rv-variant-select" class="text-[11px] font-mono uppercase tracking-wider text-[#777777] block font-semibold">
            Select Recipe Variation
          </label>
          <div class="relative inline-block w-full sm:w-auto">
            <select
              id="rv-variant-select"
              onchange="setRecipeVariant(this.value)"
              class="w-full sm:w-auto bg-[#fbfaf8] border border-[#d3d0c9] text-[#111111] font-semibold text-sm rounded px-3 py-1.5 pr-8 appearance-none shadow-2xs cursor-pointer outline-none focus:border-[#c8102e]"
            >
              <!-- Injected via JS -->
            </select>
            <div class="pointer-events-none absolute inset-y-0 right-0 flex items-center px-2 text-[#777777]">
              ▼
            </div>
          </div>
        </div>

        <div class="text-xs text-[#666666] font-serif italic sm:text-right max-w-sm" id="rv-variant-desc">
          Variation description.
        </div>
      </div>

      <!-- Why This Recipe Works -->
      <div id="rv-why-works-box" class="bg-[#fcfbf9] border-l-4 border-[#c8102e] border-y border-r border-[#e6e4df] rounded-r p-5 shadow-2xs space-y-2.5">
        <h2 class="text-xs font-mono font-bold uppercase tracking-wider text-[#c8102e]">
          Why This Recipe Works
        </h2>
        <ul class="space-y-2 text-xs sm:text-sm text-[#333333] leading-relaxed serif-title" id="rv-why-works-list">
          <!-- Injected via JS -->
        </ul>
      </div>

      <!-- Metadata & Yield Stepper -->
      <div class="bg-white border border-[#e6e4df] rounded p-4 sm:p-5 flex flex-wrap items-center justify-between gap-4 text-xs shadow-2xs">
        <div class="flex items-center space-x-6">
          <div>
            <span class="text-[#777777] uppercase font-mono tracking-wider text-[10px] block">Active Prep</span>
            <span class="font-bold text-[#111111]" id="rv-active">45 mins</span>
          </div>
          <div>
            <span class="text-[#777777] uppercase font-mono tracking-wider text-[10px] block">Total Time</span>
            <span class="font-bold text-[#111111]" id="rv-total">3 hrs 30 mins</span>
          </div>
          <div>
            <span class="text-[#777777] uppercase font-mono tracking-wider text-[10px] block">Calories</span>
            <span class="font-bold text-[#111111]" id="rv-calories">1,199 kcal</span>
          </div>
        </div>

        <!-- Serving Stepper -->
        <div class="flex items-center space-x-2">
          <span class="font-semibold text-[#111111] uppercase tracking-wider text-xs font-mono">Yield:</span>
          <div class="inline-flex items-center border border-[#e6e4df] rounded bg-[#fbfaf8] overflow-hidden">
            <button onclick="changeServings(-1)" class="px-2.5 py-1 text-[#666666] hover:text-[#111111] hover:bg-stone-100 font-bold font-mono">–</button>
            <span class="px-3 py-1 font-semibold text-[#111111] min-w-[65px] text-center" id="rv-servings-display">8 servings</span>
            <button onclick="changeServings(1)" class="px-2.5 py-1 text-[#666666] hover:text-[#111111] hover:bg-stone-100 font-bold font-mono">+</button>
          </div>
        </div>
      </div>

      <!-- Two-Column Recipe Layout -->
      <div class="grid grid-cols-1 md:grid-cols-12 gap-6 items-start">
        <!-- Ingredients (5 cols) -->
        <div class="md:col-span-5 bg-white border border-[#e6e4df] rounded p-5 space-y-4 shadow-2xs">
          <div class="flex justify-between items-baseline pb-2 border-b border-[#e6e4df]">
            <h2 class="text-base font-bold serif-title text-[#111111]">Ingredients</h2>
            <span class="text-[11px] font-mono text-[#c8102e]" id="rv-scale-badge">100% batch</span>
          </div>
          <div class="space-y-4" id="rv-ingredients-sections">
            <!-- Injected via JS -->
          </div>
        </div>

        <!-- Directions (7 cols) -->
        <div class="md:col-span-7 bg-white border border-[#e6e4df] rounded p-6 space-y-4 shadow-2xs">
          <div class="flex justify-between items-baseline pb-2 border-b border-[#e6e4df]">
            <h2 class="text-lg font-bold serif-title text-[#111111]">Directions</h2>
            <span class="text-[11px] font-mono text-[#777777]">All quantities included</span>
          </div>
          <ol class="space-y-5" id="rv-directions-list">
            <!-- Injected via JS -->
          </ol>

          <!-- Chef's Notes -->
          <div id="rv-chefs-notes-box" class="mt-6 pt-4 border-t border-[#e6e4df] space-y-2 hidden">
            <h3 class="text-sm font-bold serif-title text-[#111111]">Chef's Notes &amp; Kitchen Tips</h3>
            <ul class="space-y-1.5 text-xs text-[#555555] serif-title" id="rv-chefs-notes-list">
              <!-- Injected via JS -->
            </ul>
          </div>
        </div>
      </div>

      <!-- Sensory Profile & Nutrition -->
      <div class="grid grid-cols-1 sm:grid-cols-2 gap-4 pt-4 border-t border-[#e6e4df]">
        <div class="bg-white border border-[#e6e4df] rounded p-4 space-y-2 shadow-2xs">
          <div class="flex items-baseline justify-between">
            <span class="text-sm font-bold serif-title text-[#111111]">Flavor Notes &amp; Balance</span>
            <span class="text-[10px] font-mono text-[#777777]">Taste Profile (0–10)</span>
          </div>
          <div class="grid grid-cols-3 gap-2 text-center text-xs font-mono pt-1" id="rv-flavor-axes">
            <!-- Injected via JS -->
          </div>
        </div>

        <div class="bg-white border border-[#e6e4df] rounded p-4 space-y-2 shadow-2xs">
          <div class="flex items-baseline justify-between">
            <span class="text-sm font-bold serif-title text-[#111111]">Estimated Nutrition</span>
            <span class="text-[10px] font-mono text-[#777777]">Per Serving</span>
          </div>
          <div class="grid grid-cols-3 gap-2 text-center text-xs font-mono pt-1" id="rv-nutrition-boxes">
            <!-- Injected via JS -->
          </div>
        </div>
      </div>
    </div>

    <!-- Serious Eats Editorial Footer -->
    <footer class="border-t border-[#e6e4df] bg-white py-10 text-center text-xs text-[#777777]">
      <div class="max-w-6xl mx-auto px-4 space-y-3">
        <div class="text-lg font-serif font-bold text-[#111111] tracking-tight cursor-pointer" onclick="showHome()">
          COOK'S <span class="text-[#c8102e]">PROVING GROUND</span>
        </div>
        <p class="max-w-md mx-auto text-xs text-stone-500 font-serif leading-relaxed">
          Empirical recipes, live-fire trials, and fine-dining calibrations compiled by AutoMise.
        </p>
        <div class="text-[11px] font-mono text-stone-400 pt-2 border-t border-stone-100">
          © 2026 Cook's Proving Ground • Powered by AutoMise. All rights reserved.
        </div>
      </div>
    </footer>

  </div>

  <script>
    const DISHES = {json.dumps(dishes_dict, indent=4)};
    const VARIANT_NAMES = {{
      baseline: 'Classic',
      weeknight: 'Weeknight Quick',
      marriage: 'Elevated Restaurant',
      keto: 'Low-Carb / Keto',
      dairyfree: 'Dairy-Free',
      vegetarian: 'Vegetarian',
      vegan: '100% Plant-Based'
    }};

    let currentCategory = 'All Recipes';
    let searchQuery = '';
    let heroDishSlug = 'chili_de_niles';
    let activeDishSlug = '';
    let activeVariantKey = 'baseline';
    let currentServings = 8;

    function renderHome() {{
      // Update Hero Section
      const hero = DISHES[heroDishSlug] || Object.values(DISHES)[0];
      if (hero) {{
        document.getElementById('hero-kicker').innerText = hero.kicker || 'FEATURED RECIPE';
        document.getElementById('hero-category').innerText = hero.category || 'Mains';
        document.getElementById('hero-title').innerText = hero.title;
        document.getElementById('hero-desc').innerText = hero.description;
        document.getElementById('hero-prep').innerText = hero.active_time;
        document.getElementById('hero-cook').innerText = hero.total_time;
        document.getElementById('hero-yield').innerText = `${{hero.variants.baseline?.servings || 8}} servings`;
        document.getElementById('hero-cals').innerText = `${{hero.calories || 800}} kcal`;
        document.getElementById('hero-why-text').innerText = `"${{hero.why_highlight || 'Systematically balanced in the test kitchen.'}}"`;

        const vPills = (hero.available_variants || [])
          .filter(v => v !== 'original')
          .map(v => `<span class="px-2 py-0.5 rounded bg-stone-100 border border-stone-200 text-stone-700 font-medium">${{VARIANT_NAMES[v] || v}}</span>`)
          .join('');
        document.getElementById('hero-variants').innerHTML = `<span class="font-mono text-[#777777] uppercase text-[10px] mr-1">Available In:</span>${{vPills}}`;
      }}

      // Filter Dishes for Grid
      const filtered = Object.values(DISHES).filter(d => {{
        const matchSearch = d.title.toLowerCase().includes(searchQuery.toLowerCase()) ||
                            d.description.toLowerCase().includes(searchQuery.toLowerCase()) ||
                            d.category.toLowerCase().includes(searchQuery.toLowerCase());
        if (!matchSearch) return false;
        if (currentCategory === 'All Recipes') return true;
        if (currentCategory === 'Weeknight Fast') return d.available_variants.includes('weeknight');
        if (currentCategory === 'Low-Carb & Keto') return d.available_variants.includes('keto');
        return d.category.toLowerCase() === currentCategory.toLowerCase();
      }});

      document.getElementById('grid-header').innerText = searchQuery ? `Search Results for "${{searchQuery}}"` : currentCategory;
      document.getElementById('grid-count').innerText = `${{filtered.length}} ${{filtered.length === 1 ? 'Recipe' : 'Recipes'}} Tested`;

      const gridContainer = document.getElementById('recipes-grid');
      gridContainer.innerHTML = filtered.map(d => {{
        const pills = (d.available_variants || [])
          .filter(v => v !== 'original')
          .map(v => `<span class="px-2 py-0.5 rounded bg-stone-50 border border-stone-200 text-stone-600 font-medium">${{VARIANT_NAMES[v] || v}}</span>`)
          .join('');

        return `
          <article
            onclick="openRecipe('${{d.slug}}')"
            class="bg-white border border-[#e6e4df] hover:border-[#c8102e] rounded-lg p-6 sm:p-7 shadow-xs hover:shadow-sm transition cursor-pointer flex flex-col justify-between space-y-4 group"
          >
            <div class="space-y-3">
              <div class="flex items-center justify-between text-xs">
                <span class="font-mono font-bold tracking-wider uppercase text-[#c8102e] text-[11px]">
                  ${{d.kicker}}
                </span>
                <span class="font-mono text-[#777777] text-[10px]">
                  ${{d.category}}
                </span>
              </div>

              <h3 class="text-xl sm:text-2xl font-serif font-bold text-[#111111] group-hover:text-[#c8102e] transition leading-snug">
                ${{d.title}}
              </h3>

              <p class="text-sm font-serif text-[#444444] line-clamp-3 leading-relaxed">
                ${{d.description}}
              </p>
            </div>

            <div class="space-y-3 pt-3 border-t border-stone-100">
              <div class="flex items-center justify-between text-xs text-[#777777] font-mono">
                <span>Prep: <strong class="text-[#111111]">${{d.active_time}}</strong></span>
                <span>Cook: <strong class="text-[#111111]">${{d.total_time}}</strong></span>
                <span>Yield: <strong class="text-[#111111]">${{d.variants.baseline?.servings || 8}}</strong></span>
                ${{d.calories ? `<span><strong class="text-[#111111]">${{d.calories}}</strong> kcal</span>` : ''}}
              </div>

              <div class="flex flex-wrap items-center gap-1.5 text-[10px]">
                ${{pills}}
              </div>

              <div class="pt-1 flex items-center text-xs font-semibold uppercase tracking-wider text-[#c8102e] group-hover:translate-x-1 transition-transform">
                <span>View Full Recipe &amp; Method</span>
                <span class="ml-1">→</span>
              </div>
            </div>
          </article>
        `;
      }}).join('');
    }}

    function showHome() {{
      activeDishSlug = '';
      document.getElementById('home-view').classList.remove('hidden');
      document.getElementById('recipe-view').classList.add('hidden');
      window.scrollTo({{ top: 0, behavior: 'smooth' }});
    }}

    function setCategory(cat) {{
      currentCategory = cat;
      document.querySelectorAll('.cat-btn').forEach(b => {{
        b.className = 'cat-btn px-3 py-1.5 rounded whitespace-nowrap hover:text-[#c8102e] hover:bg-stone-50';
      }});
      if (cat === 'All Recipes') document.getElementById('cat-all').className = 'cat-btn px-3 py-1.5 rounded whitespace-nowrap bg-[#c8102e] text-white';
      if (cat === 'Soups, Stews & Braises') document.getElementById('cat-soups').className = 'cat-btn px-3 py-1.5 rounded whitespace-nowrap bg-[#c8102e] text-white';
      if (cat === 'Tailgate, Smoke & Grill') document.getElementById('cat-tailgate').className = 'cat-btn px-3 py-1.5 rounded whitespace-nowrap bg-[#c8102e] text-white';
      if (cat === 'Weeknight Fast') document.getElementById('cat-weeknight').className = 'cat-btn px-3 py-1.5 rounded whitespace-nowrap bg-[#c8102e] text-white';
      if (cat === 'Low-Carb & Keto') document.getElementById('cat-keto').className = 'cat-btn px-3 py-1.5 rounded whitespace-nowrap bg-[#c8102e] text-white';
      renderHome();
    }}

    function onSearch(val) {{
      searchQuery = val;
      renderHome();
    }}

    function openRecipe(slug) {{
      activeDishSlug = slug;
      activeVariantKey = 'baseline';
      const dish = DISHES[activeDishSlug];
      currentServings = dish.variants.baseline?.servings || 8;

      // Update switcher dropdown
      const sw = document.getElementById('dish-dropdown-switcher');
      sw.innerHTML = Object.keys(DISHES).map(k => `
        <option value="${{k}}" ${{k === activeDishSlug ? 'selected' : ''}}>${{DISHES[k].title}}</option>
      `).join('');

      // Update variant options
      const vSelect = document.getElementById('rv-variant-select');
      vSelect.innerHTML = Object.keys(dish.variants).map(vk => `
        <option value="${{vk}}">${{dish.variants[vk].title}}</option>
      `).join('');
      vSelect.value = activeVariantKey;

      renderRecipeArticle();
      document.getElementById('home-view').classList.add('hidden');
      document.getElementById('recipe-view').classList.remove('hidden');
      window.scrollTo({{ top: 0, behavior: 'smooth' }});
    }}

    function setRecipeVariant(vKey) {{
      activeVariantKey = vKey;
      const dish = DISHES[activeDishSlug];
      currentServings = dish.variants[vKey]?.servings || 8;
      renderRecipeArticle();
    }}

    function changeServings(delta) {{
      currentServings = Math.max(1, Math.min(32, currentServings + delta));
      renderRecipeArticle();
    }}

    function renderRecipeArticle() {{
      const dish = DISHES[activeDishSlug];
      const v = dish.variants[activeVariantKey];
      const baseServings = v.servings || 8;
      const mult = currentServings / baseServings;

      document.getElementById('rv-breadcrumbs').innerText = `Recipes / ${{dish.category}} / ${{dish.title}} / ${{activeVariantKey}}`;
      document.getElementById('rv-title').innerText = v.recipe_title || dish.title;
      document.getElementById('rv-deck').innerText = v.deck;
      document.getElementById('rv-variant-select').value = activeVariantKey;
      document.getElementById('rv-variant-desc').innerText = v.desc;
      document.getElementById('rv-active').innerText = dish.active_time;
      document.getElementById('rv-total').innerText = dish.total_time;
      document.getElementById('rv-calories').innerText = `${{Math.round(v.macros.cal * mult / (currentServings / baseServings))}} kcal`;
      document.getElementById('rv-servings-display').innerText = `${{currentServings}} ${{currentServings === 1 ? 'serving' : 'servings'}}`;
      document.getElementById('rv-scale-badge').innerText = mult === 1 ? '100% batch' : `${{Math.round(mult * 100)}}% batch`;

      // Why It Works
      const whyBox = document.getElementById('rv-why-works-box');
      const whyList = document.getElementById('rv-why-works-list');
      if (v.why_it_works && v.why_it_works.length > 0) {{
        whyBox.classList.remove('hidden');
        whyList.innerHTML = v.why_it_works.map(pt => `
          <li class="flex items-start space-x-2">
            <span class="text-[#c8102e] font-bold text-sm leading-none">•</span>
            <span>${{pt}}</span>
          </li>
        `).join('');
      }} else {{
        whyBox.classList.add('hidden');
      }}

      // Ingredients Sections (Ingredient FIRST, then Quantity)
      const secContainer = document.getElementById('rv-ingredients-sections');
      secContainer.innerHTML = v.sections.map(sec => {{
        const itemsHtml = sec.items.map(ing => {{
          let qtyText = '';
          if (ing.baseGrams != null) {{
            const scaled = Math.round(ing.baseGrams * mult);
            qtyText = scaled >= 1000 ? `${{(scaled / 1000).toFixed(2)}} kg` : `${{scaled}} g`;
          }} else {{
            qtyText = ing.metric;
          }}

          return `
            <li class="flex justify-between items-baseline py-1 border-b border-stone-100 last:border-0 text-xs">
              <span class="text-[#111111] font-medium mr-2">${{ing.name}}</span>
              <span class="text-[#666666] font-mono text-[11px] shrink-0 text-right">
                ${{qtyText}} ${{ing.imperial ? `<span class="text-stone-400">(${{ing.imperial}})</span>` : ''}}
              </span>
            </li>
          `;
        }}).join('');

        return `
          <div class="space-y-1 pt-1">
            <h3 class="text-xs font-bold uppercase tracking-wider text-[#c8102e] font-mono border-b border-stone-200 pb-1">
              ${{sec.title}}
            </h3>
            <ul class="divide-y divide-stone-100">
              ${{itemsHtml}}
            </ul>
          </div>
        `;
      }}).join('');

      // Directions: Natural sentences with Scaled Quantities
      const dirContainer = document.getElementById('rv-directions-list');
      dirContainer.innerHTML = v.steps.map(step => {{
        const replacedText = step.text.replace(/\\{{(\\d+(?:\\.\\d+)?)\\|([^\\}}]+)\\}}/g, (match, val, unit) => {{
          const numeric = parseFloat(val);
          const scaled = numeric * mult;
          let formatted = scaled >= 10 ? Math.round(scaled) : scaled.toFixed(1);
          if (unit === 'kg' && scaled < 1) {{
            return `<span class="bg-[#fcf3f3] text-[#c8102e] font-semibold px-1 rounded border border-rose-200">${{Math.round(scaled * 1000)}} g</span>`;
          }}
          return `<span class="bg-[#fcf3f3] text-[#c8102e] font-semibold px-1 rounded border border-rose-200">${{formatted}} ${{unit}}</span>`;
        }});

        return `
          <li class="flex items-start space-x-3 text-xs sm:text-sm font-serif leading-relaxed text-[#222222]">
            <span class="w-6 h-6 rounded-full border border-stone-300 font-bold text-xs flex items-center justify-center shrink-0 mt-0.5 text-[#555555]">
              ${{step.num}}
            </span>
            <div class="flex-1">${{replacedText}}</div>
          </li>
        `;
      }}).join('');

      // Chef's Notes
      const notesBox = document.getElementById('rv-chefs-notes-box');
      const notesList = document.getElementById('rv-chefs-notes-list');
      if (v.chefs_notes && v.chefs_notes.length > 0) {{
        notesBox.classList.remove('hidden');
        notesList.innerHTML = v.chefs_notes.map(n => `
          <li class="flex items-start space-x-2">
            <span class="text-[#c8102e] font-bold">—</span>
            <span>${{n}}</span>
          </li>
        `).join('');
      }} else {{
        notesBox.classList.add('hidden');
      }}

      // Flavor Axes
      const flContainer = document.getElementById('rv-flavor-axes');
      flContainer.innerHTML = v.axes.map(ax => `
        <div class="bg-white border border-[#e6e4df] rounded p-2">
          <div class="text-[10px] text-[#777777] uppercase">${{ax.name}}</div>
          <div class="text-sm font-bold text-[#111111]">${{ax.score}}/10</div>
        </div>
      `).join('');

      // Nutrition
      const nutContainer = document.getElementById('rv-nutrition-boxes');
      nutContainer.innerHTML = `
        <div class="bg-white border border-[#e6e4df] rounded p-2">
          <div class="text-[10px] text-[#777777] uppercase">Protein</div>
          <div class="text-sm font-bold text-[#111111]">${{v.macros.prot}} g</div>
        </div>
        <div class="bg-white border border-[#e6e4df] rounded p-2">
          <div class="text-[10px] text-[#777777] uppercase">Fat</div>
          <div class="text-sm font-bold text-[#111111]">${{v.macros.fat}} g</div>
        </div>
        <div class="bg-white border border-[#e6e4df] rounded p-2">
          <div class="text-[10px] text-[#777777] uppercase">Net Carbs</div>
          <div class="text-sm font-bold text-[#111111]">${{v.macros.carbs}} g</div>
        </div>
      `;
    }}

    // Initialize Home Page
    renderHome();
  </script>
</body>
</html>'''

with open(html_path, 'w', encoding='utf-8') as f:
    f.write(full_html)

print('Updated preview html with dynamic Serious Eats front page successfully!')
