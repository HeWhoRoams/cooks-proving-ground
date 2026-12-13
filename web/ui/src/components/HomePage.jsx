import React, { useState } from 'react';

const CATEGORIES = [
  'All Recipes',
  'Noodles & Southeast Asian',
  'Beef & Hearty Roasts',
  'Seafood & Coastal',
  'Soups, Stews & Braises',
  'Tailgate, Smoke & Grill',
  'Weeknight Fast',
  'Low-Carb & Keto',
];

const VARIANT_LABELS = {
  baseline: 'Classic',
  weeknight: 'Weeknight Quick',
  marriage: 'Elevated Restaurant',
  keto: 'Low-Carb / Keto',
  dairyfree: 'Dairy-Free',
  vegetarian: 'Vegetarian',
  vegan: '100% Plant-Based',
};

export default function HomePage({ dishes, onSelectDish }) {
  const [selectedCategory, setSelectedCategory] = useState('All Recipes');
  const [searchQuery, setSearchQuery] = useState('');

  // Filter dishes by search and category
  const filteredDishes = dishes.filter((dish) => {
    const matchesSearch =
      dish.title.toLowerCase().includes(searchQuery.toLowerCase()) ||
      dish.description.toLowerCase().includes(searchQuery.toLowerCase()) ||
      dish.category.toLowerCase().includes(searchQuery.toLowerCase());

    if (!matchesSearch) return false;

    if (selectedCategory === 'All Recipes') return true;
    if (selectedCategory === 'Weeknight Fast') {
      return dish.available_variants.includes('weeknight');
    }
    if (selectedCategory === 'Low-Carb & Keto') {
      return dish.available_variants.includes('keto');
    }
    return dish.category.toLowerCase() === selectedCategory.toLowerCase();
  });

  const featuredDish = dishes.length > 0 ? dishes[0] : null;

  return (
    <div className="min-h-screen bg-[#fbfaf8] text-eats-charcoal flex flex-col font-sans">
      {/* Serious Eats Editorial Masthead */}
      <header className="border-b border-eats-border bg-white sticky top-0 z-40 shadow-2xs">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 py-4 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <div className="text-3xl sm:text-4xl font-serif font-black tracking-tighter text-eats-black cursor-pointer" onClick={() => onSelectDish('')}>
              COOK'S <span className="text-eats-red">PROVING GROUND</span>
            </div>
            <div className="text-[10px] uppercase font-mono tracking-widest text-eats-muted">
              Empirical Gastronomy &amp; Flavor Trials • Powered by AutoMise
            </div>
          </div>

          {/* Search Bar */}
          <div className="relative w-full sm:w-72">
            <input
              type="text"
              placeholder="Search recipes, ingredients..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="w-full bg-[#fbfaf8] border border-stone-300 hover:border-eats-black text-eats-black text-xs rounded px-3 py-2 pl-8 focus:ring-1 focus:ring-eats-red focus:border-eats-red outline-none transition"
            />
            <div className="absolute inset-y-0 left-0 pl-2.5 flex items-center pointer-events-none text-stone-400 text-xs">
              🔍
            </div>
            {searchQuery && (
              <button
                onClick={() => setSearchQuery('')}
                className="absolute inset-y-0 right-0 pr-2.5 flex items-center text-xs text-stone-400 hover:text-stone-700"
              >
                ✕
              </button>
            )}
          </div>
        </div>

        {/* Serious Eats Category Navigation Bar */}
        <div className="border-t border-stone-100 bg-white">
          <div className="max-w-6xl mx-auto px-4 sm:px-6 flex items-center space-x-1 sm:space-x-3 overflow-x-auto py-2 text-xs font-semibold uppercase tracking-wider text-stone-600 no-scrollbar">
            {CATEGORIES.map((cat) => (
              <button
                key={cat}
                onClick={() => setSelectedCategory(cat)}
                className={`px-3 py-1.5 rounded whitespace-nowrap transition ${
                  selectedCategory === cat
                    ? 'bg-eats-red text-white'
                    : 'hover:text-eats-red hover:bg-stone-50'
                }`}
              >
                {cat}
              </button>
            ))}
          </div>
        </div>
      </header>

      {/* Main Content Area */}
      <main className="flex-1 max-w-6xl w-full mx-auto px-4 sm:px-6 py-8 space-y-12">
        {/* Lead Hero Editorial Spotlight */}
        {featuredDish && !searchQuery && selectedCategory === 'All Recipes' && (
          <section className="bg-white border border-eats-border rounded-lg overflow-hidden shadow-xs hover:border-stone-400 transition">
            <div className="p-6 sm:p-10 space-y-4">
              <div className="flex flex-wrap items-center justify-between gap-2 border-b border-stone-100 pb-3">
                <span className="text-xs font-mono font-bold tracking-widest uppercase text-eats-red">
                  {featuredDish.kicker || 'FEATURED RECIPE • PROVING GROUND'}
                </span>
                <span className="text-[11px] font-mono text-eats-muted">
                  {featuredDish.category}
                </span>
              </div>

              <h1
                onClick={() => onSelectDish(featuredDish.slug)}
                className="text-3xl sm:text-5xl font-serif font-bold text-eats-black tracking-tight leading-tight hover:text-eats-red transition cursor-pointer"
              >
                {featuredDish.title}
              </h1>

              <div className="flex flex-wrap items-center gap-x-4 text-xs text-eats-muted">
                <span>By <strong className="text-eats-black">Cook's Proving Ground</strong></span>
                <span>•</span>
                <span>Rigorously tested for home cooks</span>
              </div>

              <p className="text-base sm:text-lg text-eats-ink font-serif leading-relaxed max-w-4xl">
                {featuredDish.description}
              </p>

              {/* Serious Eats "Why This Recipe Works" Callout */}
              {featuredDish.why_it_works_highlight && (
                <div className="bg-[#fcfbf9] border-l-4 border-eats-red border-y border-r border-eats-border rounded-r p-4 text-xs sm:text-sm font-serif text-eats-charcoal space-y-1">
                  <span className="font-mono uppercase font-bold text-[10px] text-eats-red block tracking-wider">
                    Why This Recipe Works
                  </span>
                  <p className="italic">
                    "{featuredDish.why_it_works_highlight}"
                  </p>
                </div>
              )}

              {/* Recipe Quick Metrics & Variant Chips */}
              <div className="pt-2 flex flex-wrap items-center justify-between gap-4 border-t border-stone-100">
                <div className="flex flex-wrap items-center gap-x-6 gap-y-2 text-xs">
                  <div>
                    <span className="text-eats-muted uppercase tracking-wider text-[10px] block font-mono">Active Prep</span>
                    <span className="font-semibold text-eats-black">{featuredDish.active_time}</span>
                  </div>
                  <div>
                    <span className="text-eats-muted uppercase tracking-wider text-[10px] block font-mono">Cook Time</span>
                    <span className="font-semibold text-eats-black">{featuredDish.total_time}</span>
                  </div>
                  <div>
                    <span className="text-eats-muted uppercase tracking-wider text-[10px] block font-mono">Yield</span>
                    <span className="font-semibold text-eats-black">{featuredDish.default_servings} servings</span>
                  </div>
                  {featuredDish.calories && (
                    <div>
                      <span className="text-eats-muted uppercase tracking-wider text-[10px] block font-mono">Calories</span>
                      <span className="font-semibold text-eats-black">{featuredDish.calories} kcal</span>
                    </div>
                  )}
                </div>

                <button
                  onClick={() => onSelectDish(featuredDish.slug)}
                  className="px-5 py-2.5 rounded bg-eats-red hover:bg-eats-red-dark text-white font-semibold text-xs tracking-wider uppercase transition shadow-xs flex items-center space-x-2"
                >
                  <span>Explore Recipe &amp; Variations</span>
                  <span>→</span>
                </button>
              </div>

              {/* Dietary Variant Badges */}
              <div className="pt-2 flex flex-wrap items-center gap-1.5 text-[11px]">
                <span className="font-mono text-eats-muted uppercase text-[10px] mr-1">Available In:</span>
                {featuredDish.available_variants
                  .filter((v) => v !== 'original')
                  .map((v) => (
                    <span
                      key={v}
                      className="px-2 py-0.5 rounded bg-stone-100 border border-stone-200 text-stone-700 font-medium"
                    >
                      {VARIANT_LABELS[v] || v}
                    </span>
                  ))}
              </div>
            </div>
          </section>
        )}

        {/* Recipe Grid Header */}
        <div className="space-y-4">
          <div className="flex items-baseline justify-between border-b-2 border-eats-black pb-2">
            <h2 className="text-2xl sm:text-3xl font-serif font-bold text-eats-black tracking-tight">
              {searchQuery ? `Search Results for "${searchQuery}"` : selectedCategory}
            </h2>
            <span className="text-xs font-mono uppercase tracking-wider text-eats-muted">
              {filteredDishes.length} {filteredDishes.length === 1 ? 'Recipe' : 'Recipes'} Tested
            </span>
          </div>

          {filteredDishes.length === 0 ? (
            <div className="bg-white border border-eats-border rounded-lg p-12 text-center space-y-3">
              <p className="font-serif text-lg text-stone-500">
                No recipes found matching your criteria.
              </p>
              <button
                onClick={() => {
                  setSelectedCategory('All Recipes');
                  setSearchQuery('');
                }}
                className="text-xs font-semibold uppercase tracking-wider text-eats-red hover:underline"
              >
                Clear all filters
              </button>
            </div>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
              {filteredDishes.map((dish) => (
                <article
                  key={dish.slug}
                  onClick={() => onSelectDish(dish.slug)}
                  className="bg-white border border-eats-border hover:border-eats-red rounded-lg p-6 sm:p-7 shadow-xs hover:shadow-sm transition cursor-pointer flex flex-col justify-between space-y-4 group"
                >
                  <div className="space-y-3">
                    <div className="flex items-center justify-between text-xs">
                      {dish.kicker && (
                        <span className="font-mono font-bold tracking-wider uppercase text-eats-red text-[11px]">
                          {dish.kicker}
                        </span>
                      )}
                      <span className="font-mono text-eats-muted text-[10px]">
                        {dish.category}
                      </span>
                    </div>

                    <h3 className="text-xl sm:text-2xl font-serif font-bold text-eats-black group-hover:text-eats-red transition leading-snug">
                      {dish.title}
                    </h3>

                    <p className="text-sm font-serif text-eats-charcoal line-clamp-3 leading-relaxed">
                      {dish.description}
                    </p>
                  </div>

                  <div className="space-y-3 pt-3 border-t border-stone-100">
                    {/* Timing & Calories */}
                    <div className="grid grid-cols-2 sm:grid-cols-4 gap-2 text-xs text-eats-muted font-mono">
                      <div>Prep: <strong className="text-eats-black">{dish.active_time}</strong></div>
                      <div>Cook: <strong className="text-eats-black">{dish.total_time}</strong></div>
                      <div>Yield: <strong className="text-eats-black">{dish.default_servings} serv</strong></div>
                      {dish.calories && (
                        <div><strong className="text-eats-black">{dish.calories}</strong> kcal</div>
                      )}
                    </div>

                    {/* Variant Pills */}
                    <div className="flex flex-wrap items-center gap-1.5 text-[10px]">
                      {dish.available_variants
                        .filter((v) => v !== 'original' && v !== 'field_notes')
                        .map((v) => (
                          <span
                            key={v}
                            className="px-2 py-0.5 rounded bg-stone-50 border border-stone-200 text-stone-600 font-medium"
                          >
                            {VARIANT_LABELS[v] || v}
                          </span>
                        ))}
                    </div>

                    <div className="pt-1 flex items-center text-xs font-semibold uppercase tracking-wider text-eats-red group-hover:translate-x-1 transition-transform">
                      <span>View Full Recipe &amp; Method</span>
                      <span className="ml-1">→</span>
                    </div>
                  </div>
                </article>
              ))}
            </div>
          )}
        </div>

        {/* Culinary Science & Proving Ground Highlights */}
        <section className="bg-white border border-eats-border rounded-lg p-6 sm:p-8 space-y-6">
          <div className="border-b border-stone-100 pb-3 flex items-baseline justify-between">
            <h2 className="text-xl sm:text-2xl font-serif font-bold text-eats-black tracking-tight">
              Culinary Science &amp; Test Kitchen Principles
            </h2>
            <span className="text-[11px] font-mono text-eats-muted uppercase tracking-wider">
              The Proving Ground Philosophy
            </span>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-6 text-xs sm:text-sm text-eats-charcoal font-serif">
            <div className="space-y-2 border-l-2 border-eats-red pl-4">
              <h3 className="font-bold font-serif text-base text-eats-black">
                1. Maillard Fond &amp; Deep Caramelization
              </h3>
              <p className="text-stone-600 leading-relaxed text-xs">
                Hard-searing proteins over dry, high heat causes amino acids and sugars to recombine into hundreds of savory flavor compounds that form the bedrock of complex braises.
              </p>
            </div>

            <div className="space-y-2 border-l-2 border-stone-300 pl-4">
              <h3 className="font-bold font-serif text-base text-eats-black">
                2. Moisture Barriers in Stuffed Meats
              </h3>
              <p className="text-stone-600 leading-relaxed text-xs">
                Enclosing melting cheese inside steamed allium petals prevents hot steam from escaping and stops dairy fat blowouts before the exterior bacon or crust has crisped.
              </p>
            </div>

            <div className="space-y-2 border-l-2 border-stone-300 pl-4">
              <h3 className="font-bold font-serif text-base text-eats-black">
                3. Toasting Whole Dried Chiles
              </h3>
              <p className="text-stone-600 leading-relaxed text-xs">
                Gently dry-roasting whole dried Mexican chiles in a Dutch oven awakens delicate volatile essential oils, unlocking deep dried-fruit and smoky notes without scorching.
              </p>
            </div>
          </div>
        </section>

        {/* Editorial Test Kitchen Dispatch Box */}
        <section className="bg-stone-100 border border-stone-200 rounded-lg p-6 sm:p-8 flex flex-col sm:flex-row items-center justify-between gap-6">
          <div className="space-y-1 max-w-xl text-center sm:text-left">
            <h3 className="text-lg font-serif font-bold text-eats-black">
              The Test Kitchen Dispatch
            </h3>
            <p className="text-xs text-stone-600 font-serif leading-relaxed">
              Every recipe in Cook's Proving Ground is systematically developed, cross-tested for weeknight cooking and dietary modifications, and scaled for real home cooks.
            </p>
          </div>

          <div className="flex items-center space-x-2 w-full sm:w-auto">
            <input
              type="email"
              placeholder="Enter your email"
              className="bg-white border border-stone-300 text-xs rounded px-3 py-2 text-eats-black outline-none focus:border-eats-red w-full sm:w-56"
            />
            <button className="px-4 py-2 bg-eats-red hover:bg-eats-red-dark text-white font-semibold text-xs rounded uppercase tracking-wider transition shrink-0">
              Subscribe
            </button>
          </div>
        </section>
      </main>

      {/* Proving Ground Editorial Footer */}
      <footer className="border-t border-eats-border bg-white py-10 text-center text-xs text-eats-muted">
        <div className="max-w-6xl mx-auto px-4 space-y-4">
          <div className="text-lg font-serif font-bold text-eats-black tracking-tight">
            COOK'S <span className="text-eats-red">PROVING GROUND</span>
          </div>
          <p className="max-w-md mx-auto text-xs text-stone-500 font-serif leading-relaxed">
            Definitive recipes, flavor trials, and empirical kitchen technique, tested and tailored for home cooks.
          </p>
          <div className="text-[11px] font-mono text-stone-400 pt-2 border-t border-stone-100">
            © 2026 Cook's Proving Ground. Powered by AutoMise Engine.
          </div>
        </div>
      </footer>
    </div>
  );
}
