"""Seed data: Toronto grocery stores, product catalog, and a price matrix.

IMPORTANT — the prices here are ILLUSTRATIVE SAMPLE DATA, not live prices.
They are generated deterministically from each chain's real-world pricing
*positioning* (discount vs. premium) so the comparison engine has realistic,
stable numbers to work with. Store names/addresses/locations are real places
near postal code M5E 0C5 in downtown Toronto (verified via web search).

To go live, replace `PriceProvider` in providers.py with something that pulls
real prices — nothing else in the app needs to change.
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from typing import Optional


# --------------------------------------------------------------------------- #
# Stores — real, verified locations near M5E 0C5 (The Esplanade / St. Lawrence)
# --------------------------------------------------------------------------- #
@dataclass(frozen=True)
class Store:
    id: str
    name: str
    chain: str
    address: str
    lat: float
    lng: float
    hours: str
    # Per-category price multiplier expressing this chain's positioning.
    # 1.00 == baseline; <1 cheaper, >1 pricier.
    category_mult: dict = field(default_factory=dict)
    overall_mult: float = 1.0
    # Product ids this store does NOT carry (to demo missing-item handling).
    not_carried: frozenset = frozenset()


STORES: list[Store] = [
    Store(
        id="rabba-front",
        name="Rabba Fine Foods",
        chain="Rabba",
        address="106 Front St E, Toronto",
        lat=43.6497, lng=-79.3690,
        hours="Open 24 hours",
        overall_mult=1.20,
        category_mult={"produce": 1.15, "meat": 1.18, "pantry": 1.22},
        not_carried=frozenset({
            "potatoes-10lb", "olive-oil-1l", "salmon-fillet-lb", "shrimp-340g",
            "goat-meat-lb", "lamb-leg-lb", "toor-dal", "urad-dal", "chana-dal",
            "asafoetida", "saffron", "tandoori-masala", "kasuri-methi",
        }),
    ),
    Store(
        id="metro-front",
        name="Metro",
        chain="Metro",
        address="80 Front St E, Toronto",
        lat=43.6490, lng=-79.3714,
        hours="8am – 11pm",
        overall_mult=1.05,
        category_mult={"produce": 1.03, "meat": 1.06},
    ),
    Store(
        id="loblaws-jarvis",
        name="Loblaws (Lower Jarvis)",
        chain="Loblaws",
        address="10 Lower Jarvis St, Toronto",
        lat=43.6467, lng=-79.3688,
        hours="7am – 10pm",
        overall_mult=1.02,
        category_mult={"produce": 1.00, "meat": 1.00},
    ),
    Store(
        id="stlawrence-market",
        name="St. Lawrence Market",
        chain="St. Lawrence Market",
        address="93 Front St E, Toronto",
        lat=43.6488, lng=-79.3716,
        hours="Tue–Sat, closed Sun/Mon",
        overall_mult=1.00,
        category_mult={"produce": 0.90, "meat": 0.95, "seafood": 0.90,
                       "dairy": 1.05, "bakery": 0.92},
        not_carried=frozenset({
            "orange-juice-175", "spaghetti-900g", "sugar-2kg", "corn-flakes",
            "cheerios", "frozen-pizza", "frozen-fries", "instant-noodles",
            "paper-towels", "toilet-paper", "dish-soap", "laundry-detergent",
            "aluminum-foil", "garbage-bags", "coca-cola", "sprite", "ginger-ale",
        }),
    ),
    Store(
        id="farmboy-sugarwharf",
        name="Farm Boy (Sugar Wharf)",
        chain="Farm Boy",
        address="100 Queens Quay E, Toronto",
        lat=43.6437, lng=-79.3722,
        hours="8am – 10pm",
        overall_mult=1.03,
        category_mult={"produce": 0.98, "meat": 1.02, "bakery": 0.95},
        not_carried=frozenset({
            "goat-meat-lb", "mustard-oil", "asafoetida", "kasuri-methi",
            "tandoori-masala", "chaat-masala", "toilet-paper", "laundry-detergent",
        }),
    ),
    Store(
        id="nofrills-front",
        name="Rocco's No Frills",
        chain="No Frills",
        address="200 Front St E, Toronto",
        lat=43.6512, lng=-79.3665,
        hours="8am – 9pm",
        overall_mult=0.90,
        category_mult={"produce": 0.92, "pantry": 0.88, "meat": 0.93},
    ),
    Store(
        id="tt-cherry",
        name="T&T Supermarket",
        chain="T&T",
        address="222 Cherry St, Toronto",
        lat=43.6520, lng=-79.3540,
        hours="9am – 10pm",
        overall_mult=0.95,
        category_mult={"produce": 0.85, "meat": 0.90, "pantry": 0.88,
                       "dairy": 1.00, "seafood": 0.85, "spices": 0.88,
                       "frozen": 0.90, "snacks": 0.90},
    ),
    Store(
        id="longos-maple",
        name="Longo's (Maple Leaf Square)",
        chain="Longo's",
        address="15 York St, Toronto",
        lat=43.6432, lng=-79.3800,
        hours="7am – 11pm",
        overall_mult=1.10,
        category_mult={"produce": 1.05, "meat": 1.08, "bakery": 1.06},
    ),
    Store(
        id="loblaws-carlton",
        name="Loblaws (Maple Leaf Gardens)",
        chain="Loblaws",
        address="60 Carlton St, Toronto",
        lat=43.6626, lng=-79.3800,
        hours="7am – 11pm",
        overall_mult=1.02,
        category_mult={"produce": 1.00, "meat": 1.00},
    ),
]


# --------------------------------------------------------------------------- #
# Product catalog
# --------------------------------------------------------------------------- #
@dataclass(frozen=True)
class Product:
    id: str
    name: str
    category: str
    unit: str          # the sold unit, e.g. "4 L jug", "per lb"
    icon: str
    base_price: float  # baseline CAD price before store positioning


# Categories used for pricing positioning + search: produce, dairy, meat,
# seafood, bakery, pantry, spices, snacks, beverages, frozen, household.
PRODUCTS: list[Product] = [
    # ----------------------------- Produce -------------------------------- #
    Product("bananas-lb", "Bananas", "produce", "per lb", "🍌", 0.79),
    Product("apples-gala-lb", "Gala Apples", "produce", "per lb", "🍎", 1.79),
    Product("apples-honeycrisp-lb", "Honeycrisp Apples", "produce", "per lb", "🍎", 2.99),
    Product("oranges-lb", "Oranges", "produce", "per lb", "🍊", 1.49),
    Product("mandarins-2lb", "Mandarins", "produce", "2 lb bag", "🍊", 4.99),
    Product("lemons-each", "Lemon", "produce", "each", "🍋", 0.79),
    Product("limes-each", "Lime", "produce", "each", "🍋", 0.69),
    Product("grapes-lb", "Green Grapes", "produce", "per lb", "🍇", 2.99),
    Product("strawberries-1lb", "Strawberries", "produce", "1 lb", "🍓", 4.99),
    Product("blueberries-pint", "Blueberries", "produce", "1 pint", "🫐", 3.99),
    Product("raspberries-pint", "Raspberries", "produce", "1 pint", "🍓", 4.49),
    Product("watermelon-each", "Watermelon", "produce", "each", "🍉", 6.99),
    Product("cantaloupe-each", "Cantaloupe", "produce", "each", "🍈", 3.99),
    Product("pineapple-each", "Pineapple", "produce", "each", "🍍", 3.49),
    Product("mango-each", "Mango", "produce", "each", "🥭", 1.49),
    Product("pears-lb", "Bartlett Pears", "produce", "per lb", "🍐", 1.99),
    Product("peaches-lb", "Peaches", "produce", "per lb", "🍑", 2.49),
    Product("kiwi-each", "Kiwi", "produce", "each", "🥝", 0.69),
    Product("pomegranate-each", "Pomegranate", "produce", "each", "🔴", 2.99),
    Product("avocado-each", "Avocado", "produce", "each", "🥑", 1.49),
    Product("tomatoes-lb", "Tomatoes", "produce", "per lb", "🍅", 1.99),
    Product("roma-tomatoes-lb", "Roma Tomatoes", "produce", "per lb", "🍅", 1.79),
    Product("cherry-tomatoes-pint", "Cherry Tomatoes", "produce", "1 pint", "🍅", 3.49),
    Product("onions-3lb", "Yellow Onions", "produce", "3 lb bag", "🧅", 3.49),
    Product("red-onions-lb", "Red Onions", "produce", "per lb", "🧅", 1.49),
    Product("green-onions-bunch", "Green Onions", "produce", "bunch", "🌿", 0.99),
    Product("garlic-each", "Garlic", "produce", "per head", "🧄", 0.79),
    Product("ginger-lb", "Ginger Root", "produce", "per lb", "🫚", 3.99),
    Product("potatoes-10lb", "Russet Potatoes", "produce", "10 lb bag", "🥔", 5.99),
    Product("sweet-potato-lb", "Sweet Potato", "produce", "per lb", "🍠", 1.79),
    Product("carrots-2lb", "Carrots", "produce", "2 lb bag", "🥕", 2.29),
    Product("celery-each", "Celery", "produce", "bunch", "🥬", 2.49),
    Product("cucumber-each", "Cucumber", "produce", "each", "🥒", 1.29),
    Product("bell-pepper-green", "Green Bell Pepper", "produce", "each", "🫑", 1.29),
    Product("bell-pepper-red", "Red Bell Pepper", "produce", "each", "🫑", 1.99),
    Product("broccoli-each", "Broccoli", "produce", "each", "🥦", 2.49),
    Product("cauliflower-each", "Cauliflower", "produce", "each", "🥦", 3.49),
    Product("cabbage-each", "Green Cabbage", "produce", "each", "🥬", 2.99),
    Product("baby-spinach-142g", "Baby Spinach", "produce", "142 g box", "🥬", 3.99),
    Product("kale-bunch", "Kale", "produce", "bunch", "🥬", 2.49),
    Product("romaine-each", "Romaine Lettuce", "produce", "each", "🥬", 2.29),
    Product("iceberg-each", "Iceberg Lettuce", "produce", "each", "🥬", 1.99),
    Product("mushrooms-227g", "White Mushrooms", "produce", "227 g", "🍄", 2.49),
    Product("zucchini-lb", "Zucchini", "produce", "per lb", "🥒", 1.99),
    Product("eggplant-each", "Eggplant", "produce", "each", "🍆", 1.99),
    Product("green-beans-lb", "Green Beans", "produce", "per lb", "🫛", 2.99),
    Product("corn-each", "Corn on the Cob", "produce", "each", "🌽", 0.79),
    Product("jalapeno-lb", "Jalapeño Peppers", "produce", "per lb", "🌶️", 2.49),
    Product("green-chili-lb", "Green Chilies", "produce", "per lb", "🌶️", 3.49),
    Product("cilantro-bunch", "Cilantro", "produce", "bunch", "🌿", 0.99),
    Product("parsley-bunch", "Parsley", "produce", "bunch", "🌿", 0.99),
    Product("mint-bunch", "Mint", "produce", "bunch", "🌿", 1.29),
    Product("okra-lb", "Okra (Bhindi)", "produce", "per lb", "🫛", 3.99),
    Product("bitter-gourd-lb", "Bitter Gourd (Karela)", "produce", "per lb", "🥒", 3.49),
    Product("bok-choy-lb", "Bok Choy", "produce", "per lb", "🥬", 2.49),

    # ------------------------------ Dairy & Eggs -------------------------- #
    Product("milk-2pct-4l", "2% Milk", "dairy", "4 L jug", "🥛", 5.99),
    Product("milk-whole-4l", "Whole Milk", "dairy", "4 L jug", "🥛", 5.99),
    Product("milk-skim-4l", "Skim Milk", "dairy", "4 L jug", "🥛", 5.99),
    Product("lactose-free-milk-2l", "Lactose-Free Milk", "dairy", "2 L", "🥛", 4.99),
    Product("almond-milk-1.75l", "Almond Milk", "dairy", "1.75 L", "🥛", 3.99),
    Product("oat-milk-1.75l", "Oat Milk", "dairy", "1.75 L", "🥛", 4.49),
    Product("soy-milk-1.75l", "Soy Milk", "dairy", "1.75 L", "🥛", 3.79),
    Product("eggs-dozen", "Large Eggs", "dairy", "dozen", "🥚", 4.29),
    Product("eggs-18", "Large Eggs", "dairy", "18 pack", "🥚", 6.49),
    Product("butter-454g", "Butter", "dairy", "454 g", "🧈", 5.49),
    Product("margarine-454g", "Margarine", "dairy", "454 g tub", "🧈", 3.49),
    Product("cheddar-400g", "Cheddar Cheese", "dairy", "400 g block", "🧀", 6.99),
    Product("mozzarella-400g", "Mozzarella", "dairy", "400 g", "🧀", 6.49),
    Product("parmesan-250g", "Parmesan", "dairy", "250 g", "🧀", 7.99),
    Product("feta-200g", "Feta Cheese", "dairy", "200 g", "🧀", 4.99),
    Product("cream-cheese-250g", "Cream Cheese", "dairy", "250 g", "🧀", 3.99),
    Product("cottage-cheese-500g", "Cottage Cheese", "dairy", "500 g", "🧀", 4.49),
    Product("paneer-340g", "Paneer", "dairy", "340 g", "🧀", 5.99),
    Product("greek-yogurt-750g", "Greek Yogurt", "dairy", "750 g", "🥣", 4.99),
    Product("plain-yogurt-750g", "Plain Yogurt", "dairy", "750 g", "🥣", 3.49),
    Product("sour-cream-500ml", "Sour Cream", "dairy", "500 ml", "🥣", 3.29),
    Product("heavy-cream-473ml", "Whipping Cream", "dairy", "473 ml", "🥛", 4.29),
    Product("ghee-500g", "Ghee (Clarified Butter)", "dairy", "500 g", "🧈", 9.99),
    Product("tofu-350g", "Firm Tofu", "dairy", "350 g", "🧊", 2.99),

    # ------------------------------ Meat & Poultry ------------------------ #
    Product("chicken-breast-lb", "Chicken Breast", "meat", "per lb", "🍗", 6.99),
    Product("chicken-thighs-lb", "Chicken Thighs", "meat", "per lb", "🍖", 4.49),
    Product("chicken-drumsticks-lb", "Chicken Drumsticks", "meat", "per lb", "🍗", 3.49),
    Product("chicken-wings-lb", "Chicken Wings", "meat", "per lb", "🍗", 5.49),
    Product("whole-chicken-each", "Whole Chicken", "meat", "each (~1.5 kg)", "🐔", 9.99),
    Product("ground-chicken-lb", "Ground Chicken", "meat", "per lb", "🍗", 4.99),
    Product("ground-beef-lb", "Lean Ground Beef", "meat", "per lb", "🥩", 5.99),
    Product("ground-turkey-lb", "Ground Turkey", "meat", "per lb", "🦃", 5.49),
    Product("ground-pork-lb", "Ground Pork", "meat", "per lb", "🥓", 4.49),
    Product("ribeye-steak-lb", "Ribeye Steak", "meat", "per lb", "🥩", 16.99),
    Product("sirloin-steak-lb", "Sirloin Steak", "meat", "per lb", "🥩", 11.99),
    Product("stewing-beef-lb", "Stewing Beef", "meat", "per lb", "🥩", 6.99),
    Product("pork-chops-lb", "Pork Chops", "meat", "per lb", "🥩", 4.99),
    Product("pork-tenderloin-lb", "Pork Tenderloin", "meat", "per lb", "🥩", 5.99),
    Product("bacon-375g", "Bacon", "meat", "375 g", "🥓", 6.49),
    Product("back-bacon-375g", "Peameal (Back) Bacon", "meat", "375 g", "🥓", 7.49),
    Product("breakfast-sausage-lb", "Breakfast Sausage", "meat", "per lb", "🌭", 4.99),
    Product("italian-sausage-lb", "Italian Sausage", "meat", "per lb", "🌭", 5.49),
    Product("hot-dogs-450g", "Hot Dogs", "meat", "450 g", "🌭", 4.29),
    Product("lamb-leg-lb", "Lamb (Leg)", "meat", "per lb", "🍖", 9.99),
    Product("ground-lamb-lb", "Ground Lamb", "meat", "per lb", "🍖", 8.99),
    Product("goat-meat-lb", "Goat Meat", "meat", "per lb", "🍖", 9.49),
    Product("deli-ham-175g", "Sliced Deli Ham", "meat", "175 g", "🍖", 4.49),
    Product("deli-turkey-175g", "Sliced Deli Turkey", "meat", "175 g", "🦃", 4.99),
    Product("pepperoni-250g", "Pepperoni", "meat", "250 g", "🍕", 4.99),
    Product("salami-200g", "Salami", "meat", "200 g", "🍖", 5.49),

    # -------------------------------- Seafood ----------------------------- #
    Product("salmon-fillet-lb", "Atlantic Salmon", "seafood", "per lb", "🐟", 12.99),
    Product("smoked-salmon-140g", "Smoked Salmon", "seafood", "140 g", "🐟", 7.99),
    Product("tilapia-lb", "Tilapia Fillet", "seafood", "per lb", "🐟", 7.99),
    Product("cod-lb", "Cod Fillet", "seafood", "per lb", "🐟", 11.99),
    Product("basa-lb", "Basa Fillet", "seafood", "per lb", "🐟", 5.99),
    Product("tuna-steak-lb", "Tuna Steak", "seafood", "per lb", "🐟", 13.99),
    Product("shrimp-340g", "Frozen Shrimp", "seafood", "340 g", "🦐", 11.99),
    Product("scallops-340g", "Scallops", "seafood", "340 g", "🐚", 14.99),
    Product("mussels-lb", "Mussels", "seafood", "per lb", "🦪", 4.99),
    Product("crab-legs-lb", "Crab Legs", "seafood", "per lb", "🦀", 18.99),
    Product("tilapia-frozen-800g", "Frozen Tilapia", "seafood", "800 g bag", "🐟", 9.99),

    # -------------------------------- Bakery ------------------------------ #
    Product("bread-white", "White Bread", "bakery", "675 g loaf", "🍞", 3.29),
    Product("bread-whole-wheat", "Whole Wheat Bread", "bakery", "675 g loaf", "🍞", 3.49),
    Product("bread-multigrain", "Multigrain Bread", "bakery", "600 g loaf", "🍞", 3.99),
    Product("bagels-6", "Bagels", "bakery", "6 pack", "🥯", 3.49),
    Product("english-muffins-6", "English Muffins", "bakery", "6 pack", "🍞", 3.29),
    Product("hamburger-buns-8", "Hamburger Buns", "bakery", "8 pack", "🍔", 2.99),
    Product("hot-dog-buns-8", "Hot Dog Buns", "bakery", "8 pack", "🌭", 2.99),
    Product("tortillas-10", "Flour Tortillas", "bakery", "10 pack", "🫓", 3.49),
    Product("naan-4", "Naan", "bakery", "4 pack", "🫓", 3.99),
    Product("pita-6", "Pita Bread", "bakery", "6 pack", "🫓", 2.99),
    Product("roti-10", "Roti / Chapati", "bakery", "10 pack", "🫓", 3.49),
    Product("croissants-4", "Croissants", "bakery", "4 pack", "🥐", 3.99),
    Product("dinner-rolls-12", "Dinner Rolls", "bakery", "12 pack", "🍞", 3.29),
    Product("baguette-each", "Baguette", "bakery", "each", "🥖", 2.49),
    Product("muffins-6", "Blueberry Muffins", "bakery", "6 pack", "🧁", 4.99),
    Product("donuts-6", "Donuts", "bakery", "6 pack", "🍩", 4.49),

    # ---------------------- Pantry: grains & pasta ------------------------ #
    Product("rice-basmati-2kg", "Basmati Rice", "pantry", "2 kg", "🍚", 10.99),
    Product("rice-basmati-10kg", "Basmati Rice", "pantry", "10 kg bag", "🍚", 34.99),
    Product("rice-white-2kg", "Long Grain White Rice", "pantry", "2 kg", "🍚", 5.99),
    Product("rice-brown-2kg", "Brown Rice", "pantry", "2 kg", "🍚", 6.49),
    Product("rice-jasmine-2kg", "Jasmine Rice", "pantry", "2 kg", "🍚", 7.99),
    Product("spaghetti-900g", "Spaghetti", "pantry", "900 g", "🍝", 2.49),
    Product("penne-900g", "Penne Pasta", "pantry", "900 g", "🍝", 2.49),
    Product("macaroni-900g", "Macaroni", "pantry", "900 g", "🍝", 2.49),
    Product("egg-noodles-340g", "Egg Noodles", "pantry", "340 g", "🍜", 2.29),
    Product("rice-noodles-400g", "Rice Noodles", "pantry", "400 g", "🍜", 2.99),
    Product("instant-noodles", "Instant Noodles", "pantry", "5 pack", "🍜", 3.49),
    Product("quinoa-900g", "Quinoa", "pantry", "900 g", "🌾", 8.99),
    Product("couscous-500g", "Couscous", "pantry", "500 g", "🌾", 3.49),
    Product("oats-rolled-1kg", "Rolled Oats", "pantry", "1 kg", "🌾", 4.49),
    Product("oats-steelcut-1kg", "Steel Cut Oats", "pantry", "1 kg", "🌾", 5.49),
    Product("flour-ap-2.5kg", "All-Purpose Flour", "pantry", "2.5 kg", "🌾", 4.99),
    Product("flour-whole-wheat-2.5kg", "Whole Wheat Flour", "pantry", "2.5 kg", "🌾", 5.49),
    Product("atta-flour-5kg", "Atta (Chapati Flour)", "pantry", "5 kg", "🌾", 12.99),
    Product("besan-1kg", "Besan (Gram Flour)", "pantry", "1 kg", "🌾", 4.49),
    Product("semolina-1kg", "Sooji (Semolina)", "pantry", "1 kg", "🌾", 3.49),
    Product("cornmeal-1kg", "Cornmeal", "pantry", "1 kg", "🌽", 3.29),
    Product("poha-1kg", "Poha (Flattened Rice)", "pantry", "1 kg", "🍚", 3.99),

    # ---------------------- Pantry: lentils & beans ----------------------- #
    Product("toor-dal", "Toor Dal (Split Pigeon Peas)", "pantry", "2 kg", "🫘", 7.99),
    Product("moong-dal", "Moong Dal (Split Mung)", "pantry", "2 kg", "🫘", 7.49),
    Product("masoor-dal", "Masoor Dal (Red Lentils)", "pantry", "2 kg", "🫘", 6.99),
    Product("chana-dal", "Chana Dal (Split Chickpeas)", "pantry", "2 kg", "🫘", 6.99),
    Product("urad-dal", "Urad Dal (Black Gram)", "pantry", "2 kg", "🫘", 7.49),
    Product("rajma-dry", "Rajma (Dry Kidney Beans)", "pantry", "1 kg", "🫘", 4.99),
    Product("kabuli-chana", "Chickpeas (Dry, Kabuli Chana)", "pantry", "1 kg", "🫘", 3.99),
    Product("black-beans-dry", "Black Beans (Dry)", "pantry", "900 g", "🫘", 3.49),
    Product("green-lentils-dry", "Green Lentils (Dry)", "pantry", "900 g", "🫘", 3.29),
    Product("split-peas-dry", "Split Peas (Dry)", "pantry", "900 g", "🫘", 2.99),

    # ---------------------- Pantry: canned & jarred ----------------------- #
    Product("canned-diced-tomatoes", "Diced Tomatoes (Canned)", "pantry", "796 ml", "🥫", 1.79),
    Product("tomato-paste-can", "Tomato Paste", "pantry", "156 ml", "🥫", 1.29),
    Product("tomato-sauce-can", "Tomato Sauce", "pantry", "680 ml", "🥫", 1.99),
    Product("pasta-sauce-jar", "Pasta Sauce (Marinara)", "pantry", "650 ml", "🫙", 3.49),
    Product("canned-corn", "Corn (Canned)", "pantry", "341 ml", "🥫", 1.49),
    Product("canned-chickpeas", "Chickpeas (Canned)", "pantry", "540 ml", "🥫", 1.49),
    Product("canned-black-beans", "Black Beans (Canned)", "pantry", "540 ml", "🥫", 1.49),
    Product("canned-kidney-beans", "Kidney Beans (Canned)", "pantry", "540 ml", "🥫", 1.49),
    Product("canned-tuna", "Canned Tuna", "pantry", "170 g", "🥫", 1.99),
    Product("canned-salmon", "Canned Salmon", "pantry", "213 g", "🥫", 3.99),
    Product("canned-soup", "Canned Soup", "pantry", "540 ml", "🥫", 1.99),
    Product("baked-beans-can", "Baked Beans", "pantry", "398 ml", "🥫", 1.99),
    Product("coconut-milk-can", "Coconut Milk", "pantry", "400 ml", "🥥", 2.49),
    Product("pickles-jar", "Dill Pickles", "pantry", "1 L jar", "🥒", 3.99),
    Product("olives-jar", "Green Olives", "pantry", "375 ml", "🫒", 3.99),

    # ------------------ Pantry: oils, condiments, sauces ------------------ #
    Product("olive-oil-1l", "Olive Oil", "pantry", "1 L", "🫒", 12.99),
    Product("vegetable-oil-3l", "Vegetable Oil", "pantry", "3 L", "🛢️", 8.99),
    Product("canola-oil-3l", "Canola Oil", "pantry", "3 L", "🛢️", 8.49),
    Product("sunflower-oil-1l", "Sunflower Oil", "pantry", "1 L", "🛢️", 4.99),
    Product("coconut-oil-500ml", "Coconut Oil", "pantry", "500 ml", "🥥", 7.99),
    Product("mustard-oil-1l", "Mustard Oil", "pantry", "1 L", "🛢️", 6.99),
    Product("sesame-oil-250ml", "Sesame Oil", "pantry", "250 ml", "🛢️", 5.49),
    Product("ketchup-1l", "Ketchup", "pantry", "1 L", "🍅", 4.49),
    Product("mustard-400ml", "Mustard", "pantry", "400 ml", "🌭", 2.99),
    Product("mayonnaise-890ml", "Mayonnaise", "pantry", "890 ml", "🫙", 5.99),
    Product("soy-sauce-500ml", "Soy Sauce", "pantry", "500 ml", "🍶", 3.49),
    Product("hot-sauce-148ml", "Hot Sauce", "pantry", "148 ml", "🌶️", 2.99),
    Product("sriracha-435ml", "Sriracha", "pantry", "435 ml", "🌶️", 4.49),
    Product("bbq-sauce-425ml", "BBQ Sauce", "pantry", "425 ml", "🍖", 3.49),
    Product("ranch-dressing-475ml", "Ranch Dressing", "pantry", "475 ml", "🥗", 3.99),
    Product("white-vinegar-1l", "White Vinegar", "pantry", "1 L", "🫙", 2.49),
    Product("apple-cider-vinegar-500ml", "Apple Cider Vinegar", "pantry", "500 ml", "🍎", 4.49),
    Product("honey-500g", "Honey", "pantry", "500 g", "🍯", 6.99),
    Product("maple-syrup-500ml", "Maple Syrup", "pantry", "500 ml", "🍁", 9.99),
    Product("peanut-butter-1kg", "Peanut Butter", "pantry", "1 kg", "🥜", 5.99),
    Product("jam-strawberry-500ml", "Strawberry Jam", "pantry", "500 ml", "🍓", 3.99),
    Product("nutella-725g", "Hazelnut Spread", "pantry", "725 g", "🍫", 6.99),
    Product("tahini-500g", "Tahini", "pantry", "500 g", "🫙", 6.49),
    Product("salsa-jar", "Salsa", "pantry", "418 ml", "🍅", 3.49),
    Product("mango-pickle-jar", "Mango Pickle (Achaar)", "pantry", "400 g", "🥭", 4.99),
    Product("tamarind-paste-227g", "Tamarind Paste", "pantry", "227 g", "🫙", 3.49),

    # ----------------------- Spices & seasonings -------------------------- #
    Product("salt-1kg", "Table Salt", "spices", "1 kg", "🧂", 1.49),
    Product("black-pepper-100g", "Black Pepper", "spices", "100 g", "🧂", 3.99),
    Product("turmeric-200g", "Turmeric Powder (Haldi)", "spices", "200 g", "🧂", 2.99),
    Product("cumin-powder-200g", "Cumin Powder (Jeera)", "spices", "200 g", "🧂", 3.49),
    Product("coriander-powder-200g", "Coriander Powder (Dhania)", "spices", "200 g", "🧂", 2.99),
    Product("garam-masala-100g", "Garam Masala", "spices", "100 g", "🧂", 3.99),
    Product("red-chili-powder-200g", "Red Chili Powder", "spices", "200 g", "🌶️", 3.29),
    Product("curry-powder-100g", "Curry Powder", "spices", "100 g", "🧂", 2.99),
    Product("cumin-seeds-200g", "Cumin Seeds (Jeera)", "spices", "200 g", "🧂", 3.49),
    Product("mustard-seeds-200g", "Mustard Seeds (Rai)", "spices", "200 g", "🧂", 2.49),
    Product("fenugreek-seeds-200g", "Fenugreek Seeds (Methi)", "spices", "200 g", "🧂", 2.49),
    Product("cardamom-50g", "Green Cardamom (Elaichi)", "spices", "50 g", "🧂", 6.99),
    Product("cinnamon-100g", "Cinnamon", "spices", "100 g", "🧂", 3.49),
    Product("cloves-50g", "Cloves (Laung)", "spices", "50 g", "🧂", 4.49),
    Product("bay-leaves-25g", "Bay Leaves (Tej Patta)", "spices", "25 g", "🌿", 2.49),
    Product("asafoetida", "Asafoetida (Hing)", "spices", "50 g", "🧂", 4.99),
    Product("fennel-seeds-200g", "Fennel Seeds (Saunf)", "spices", "200 g", "🧂", 2.99),
    Product("tandoori-masala", "Tandoori Masala", "spices", "100 g", "🧂", 3.99),
    Product("chaat-masala", "Chaat Masala", "spices", "100 g", "🧂", 3.49),
    Product("kasuri-methi", "Kasuri Methi (Dried Fenugreek)", "spices", "100 g", "🌿", 3.29),
    Product("ginger-garlic-paste-750g", "Ginger-Garlic Paste", "spices", "750 g", "🫙", 4.99),
    Product("paprika-100g", "Paprika", "spices", "100 g", "🌶️", 3.49),
    Product("oregano-40g", "Dried Oregano", "spices", "40 g", "🌿", 2.99),
    Product("basil-dried-40g", "Dried Basil", "spices", "40 g", "🌿", 2.99),
    Product("cayenne-100g", "Cayenne Pepper", "spices", "100 g", "🌶️", 3.29),
    Product("garlic-powder-100g", "Garlic Powder", "spices", "100 g", "🧂", 3.29),
    Product("onion-powder-100g", "Onion Powder", "spices", "100 g", "🧂", 3.29),
    Product("chili-flakes-100g", "Chili Flakes", "spices", "100 g", "🌶️", 2.99),
    Product("saffron", "Saffron (Kesar)", "spices", "1 g", "🌸", 8.99),

    # ------------------------- Baking & sugar ----------------------------- #
    Product("sugar-2kg", "Granulated Sugar", "pantry", "2 kg", "🍬", 3.99),
    Product("brown-sugar-1kg", "Brown Sugar", "pantry", "1 kg", "🍬", 3.29),
    Product("icing-sugar-1kg", "Icing Sugar", "pantry", "1 kg", "🍬", 3.29),
    Product("jaggery-1kg", "Jaggery (Gur)", "pantry", "1 kg", "🟤", 4.49),
    Product("baking-powder-450g", "Baking Powder", "pantry", "450 g", "🧁", 3.49),
    Product("baking-soda-500g", "Baking Soda", "pantry", "500 g", "🧁", 1.99),
    Product("vanilla-extract-100ml", "Vanilla Extract", "pantry", "100 ml", "🍦", 4.99),
    Product("yeast-113g", "Active Dry Yeast", "pantry", "113 g", "🍞", 3.49),
    Product("cocoa-powder-227g", "Cocoa Powder", "pantry", "227 g", "🍫", 4.99),
    Product("chocolate-chips-300g", "Chocolate Chips", "pantry", "300 g", "🍫", 3.99),
    Product("cornstarch-454g", "Cornstarch", "pantry", "454 g", "🌽", 2.49),

    # -------------------------------- Snacks ------------------------------ #
    Product("potato-chips-200g", "Potato Chips", "snacks", "200 g", "🥔", 3.99),
    Product("ketchup-chips-200g", "Ketchup Chips", "snacks", "200 g", "🍟", 3.99),
    Product("tortilla-chips-300g", "Tortilla Chips", "snacks", "300 g", "🌽", 3.99),
    Product("pretzels-350g", "Pretzels", "snacks", "350 g", "🥨", 3.49),
    Product("popcorn-microwave", "Microwave Popcorn", "snacks", "3 pack", "🍿", 3.29),
    Product("crackers-200g", "Crackers", "snacks", "200 g", "🍘", 2.99),
    Product("chocolate-chip-cookies", "Chocolate Chip Cookies", "snacks", "300 g", "🍪", 3.49),
    Product("oreos-303g", "Oreo Cookies", "snacks", "303 g", "🍪", 3.99),
    Product("digestive-biscuits", "Digestive Biscuits", "snacks", "400 g", "🍪", 2.99),
    Product("marie-biscuits", "Marie Biscuits", "snacks", "300 g", "🍪", 2.49),
    Product("granola-bars-6", "Granola Bars", "snacks", "6 pack", "🍫", 3.49),
    Product("chocolate-bar-100g", "Chocolate Bar", "snacks", "100 g", "🍫", 2.49),
    Product("mixed-nuts-300g", "Mixed Nuts", "snacks", "300 g", "🥜", 7.99),
    Product("almonds-400g", "Almonds", "snacks", "400 g", "🥜", 7.49),
    Product("cashews-400g", "Cashews", "snacks", "400 g", "🥜", 8.99),
    Product("peanuts-400g", "Roasted Peanuts", "snacks", "400 g", "🥜", 3.99),
    Product("raisins-375g", "Raisins", "snacks", "375 g", "🍇", 3.99),
    Product("trail-mix-400g", "Trail Mix", "snacks", "400 g", "🥜", 6.49),
    Product("bhujia-400g", "Bhujia / Namkeen", "snacks", "400 g", "🥨", 4.49),
    Product("papadum-200g", "Papadum", "snacks", "200 g", "🫓", 3.49),

    # ------------------------------ Beverages ----------------------------- #
    Product("orange-juice-175", "Orange Juice", "beverages", "1.75 L", "🧃", 4.99),
    Product("apple-juice-2l", "Apple Juice", "beverages", "2 L", "🧃", 3.49),
    Product("cranberry-juice-1.75l", "Cranberry Juice", "beverages", "1.75 L", "🧃", 4.49),
    Product("mango-juice-1l", "Mango Juice", "beverages", "1 L", "🥭", 2.99),
    Product("coca-cola", "Coca-Cola", "beverages", "12 × 355 ml", "🥤", 7.49),
    Product("sprite", "Sprite", "beverages", "12 × 355 ml", "🥤", 7.49),
    Product("ginger-ale", "Ginger Ale", "beverages", "12 × 355 ml", "🥤", 7.49),
    Product("bottled-water-24", "Bottled Water", "beverages", "24 × 500 ml", "💧", 3.99),
    Product("sparkling-water-12", "Sparkling Water", "beverages", "12 pack", "💧", 5.99),
    Product("coffee-ground-300g", "Ground Coffee", "beverages", "300 g", "☕", 8.99),
    Product("instant-coffee-200g", "Instant Coffee", "beverages", "200 g", "☕", 9.99),
    Product("black-tea-100", "Black Tea Bags", "beverages", "100 bags", "🍵", 4.99),
    Product("green-tea-100", "Green Tea Bags", "beverages", "100 bags", "🍵", 5.49),
    Product("masala-chai-tea", "Masala Chai Tea", "beverages", "100 bags", "🍵", 5.99),
    Product("hot-chocolate-500g", "Hot Chocolate Mix", "beverages", "500 g", "☕", 5.49),
    Product("energy-drink-4", "Energy Drink", "beverages", "4 pack", "🥤", 9.99),
    Product("sports-drink-6", "Sports Drink", "beverages", "6 pack", "🥤", 6.99),
    Product("coconut-water-1l", "Coconut Water", "beverages", "1 L", "🥥", 3.99),
    Product("lassi-mango-1l", "Mango Lassi", "beverages", "1 L", "🥭", 4.49),
    Product("iced-tea-2l", "Iced Tea", "beverages", "2 L", "🧉", 2.99),

    # -------------------------------- Frozen ------------------------------ #
    Product("frozen-peas-750g", "Frozen Peas", "frozen", "750 g", "🟢", 3.49),
    Product("frozen-corn-750g", "Frozen Corn", "frozen", "750 g", "🌽", 3.49),
    Product("frozen-mixed-veg-750g", "Frozen Mixed Vegetables", "frozen", "750 g", "🥦", 3.99),
    Product("frozen-spinach-500g", "Frozen Spinach", "frozen", "500 g", "🥬", 2.99),
    Product("frozen-berries-600g", "Frozen Mixed Berries", "frozen", "600 g", "🫐", 5.99),
    Product("frozen-pizza", "Frozen Pizza", "frozen", "each", "🍕", 5.99),
    Product("frozen-fries-1kg", "Frozen French Fries", "frozen", "1 kg", "🍟", 3.99),
    Product("frozen-chicken-nuggets", "Chicken Nuggets", "frozen", "900 g", "🍗", 8.99),
    Product("frozen-fish-fillets", "Frozen Fish Fillets", "frozen", "700 g", "🐟", 8.49),
    Product("ice-cream-1.5l", "Vanilla Ice Cream", "frozen", "1.5 L", "🍦", 5.99),
    Product("frozen-waffles-10", "Frozen Waffles", "frozen", "10 pack", "🧇", 3.49),
    Product("frozen-samosas", "Frozen Samosas", "frozen", "20 pack", "🥟", 6.99),
    Product("frozen-paratha-5", "Frozen Paratha", "frozen", "5 pack", "🫓", 3.99),
    Product("frozen-naan-5", "Frozen Naan", "frozen", "5 pack", "🫓", 4.49),
    Product("frozen-dumplings", "Frozen Dumplings", "frozen", "1 kg", "🥟", 8.99),
    Product("frozen-garlic-bread", "Frozen Garlic Bread", "frozen", "each", "🥖", 3.49),

    # ----------------------------- Breakfast ------------------------------ #
    Product("corn-flakes", "Corn Flakes", "pantry", "525 g", "🥣", 4.49),
    Product("cheerios", "Cheerios", "pantry", "500 g", "🥣", 5.49),
    Product("granola-cereal-500g", "Granola", "pantry", "500 g", "🥣", 5.99),
    Product("pancake-mix-905g", "Pancake Mix", "pantry", "905 g", "🥞", 4.49),
    Product("oatmeal-packets-8", "Instant Oatmeal", "pantry", "8 packets", "🥣", 3.99),

    # ------------------------- Household staples --------------------------- #
    Product("paper-towels-6", "Paper Towels", "household", "6 rolls", "🧻", 8.99),
    Product("toilet-paper-12", "Toilet Paper", "household", "12 rolls", "🧻", 9.99),
    Product("dish-soap-740ml", "Dish Soap", "household", "740 ml", "🧴", 3.49),
    Product("laundry-detergent-2l", "Laundry Detergent", "household", "2 L", "🧴", 11.99),
    Product("hand-soap-500ml", "Hand Soap", "household", "500 ml", "🧼", 2.99),
    Product("aluminum-foil", "Aluminum Foil", "household", "30 m", "🥡", 4.49),
    Product("plastic-wrap", "Plastic Wrap", "household", "60 m", "🥡", 3.99),
    Product("garbage-bags-40", "Garbage Bags", "household", "40 pack", "🗑️", 6.99),
    Product("ziploc-bags-50", "Ziploc Bags", "household", "50 pack", "🥡", 4.99),
    Product("napkins-200", "Paper Napkins", "household", "200 pack", "🧻", 3.49),
    Product("batteries-aa-8", "AA Batteries", "household", "8 pack", "🔋", 8.99),
    Product("batteries-aaa-8", "AAA Batteries", "household", "8 pack", "🔋", 8.99),
    Product("light-bulbs-4", "LED Light Bulbs", "household", "4 pack", "💡", 9.99),
    Product("matches-10", "Matches", "household", "10 boxes", "🔥", 2.49),
    Product("candles-unscented", "Tea Light Candles", "household", "50 pack", "🕯️", 4.99),

    # --------------------------- Cleaning --------------------------------- #
    Product("all-purpose-cleaner", "All-Purpose Cleaner", "cleaning", "946 ml", "🧴", 3.99),
    Product("glass-cleaner", "Glass Cleaner", "cleaning", "765 ml", "🧴", 3.79),
    Product("bleach-1.8l", "Bleach", "cleaning", "1.8 L", "🧴", 3.49),
    Product("toilet-bowl-cleaner", "Toilet Bowl Cleaner", "cleaning", "710 ml", "🧴", 3.29),
    Product("floor-cleaner", "Floor Cleaner", "cleaning", "1.4 L", "🧴", 4.99),
    Product("dishwasher-pods-40", "Dishwasher Pods", "cleaning", "40 pack", "🧼", 9.99),
    Product("fabric-softener-2l", "Fabric Softener", "cleaning", "2 L", "🧴", 6.99),
    Product("disinfecting-wipes", "Disinfecting Wipes", "cleaning", "75 count", "🧻", 4.99),
    Product("sponges-6", "Scrub Sponges", "cleaning", "6 pack", "🧽", 3.49),
    Product("air-freshener", "Air Freshener", "cleaning", "each", "🌬️", 3.99),

    # ----------------------- Personal care -------------------------------- #
    Product("shampoo-400ml", "Shampoo", "personal-care", "400 ml", "🧴", 5.99),
    Product("conditioner-400ml", "Conditioner", "personal-care", "400 ml", "🧴", 5.99),
    Product("body-wash-500ml", "Body Wash", "personal-care", "500 ml", "🧴", 5.49),
    Product("bar-soap-8", "Bar Soap", "personal-care", "8 pack", "🧼", 6.49),
    Product("toothpaste-130ml", "Toothpaste", "personal-care", "130 ml", "🪥", 3.49),
    Product("toothbrush-4", "Toothbrushes", "personal-care", "4 pack", "🪥", 5.99),
    Product("mouthwash-1l", "Mouthwash", "personal-care", "1 L", "🧴", 5.99),
    Product("deodorant", "Deodorant", "personal-care", "each", "🧴", 4.99),
    Product("razors-4", "Disposable Razors", "personal-care", "4 pack", "🪒", 7.99),
    Product("shaving-cream", "Shaving Cream", "personal-care", "300 ml", "🧴", 4.49),
    Product("body-lotion-400ml", "Body Lotion", "personal-care", "400 ml", "🧴", 5.99),
    Product("hand-sanitizer-500ml", "Hand Sanitizer", "personal-care", "500 ml", "🧴", 4.49),
    Product("lip-balm", "Lip Balm", "personal-care", "each", "💄", 2.99),
    Product("cotton-swabs-500", "Cotton Swabs", "personal-care", "500 pack", "🧫", 2.99),
    Product("facial-tissue-6", "Facial Tissue", "personal-care", "6 boxes", "🧻", 7.99),
    Product("sanitary-pads-36", "Sanitary Pads", "personal-care", "36 pack", "🩹", 7.49),
    Product("tampons-36", "Tampons", "personal-care", "36 pack", "🩹", 7.99),

    # ---------------------- Health / pharmacy ----------------------------- #
    Product("acetaminophen-100", "Pain Relief (Acetaminophen)", "health", "100 tablets", "💊", 9.99),
    Product("ibuprofen-100", "Ibuprofen", "health", "100 tablets", "💊", 10.99),
    Product("cold-medicine", "Cold & Flu Medicine", "health", "each", "💊", 8.99),
    Product("antacid-100", "Antacid Tablets", "health", "100 tablets", "💊", 6.99),
    Product("cough-drops-30", "Cough Drops", "health", "30 pack", "💊", 3.49),
    Product("bandages-100", "Bandages", "health", "100 pack", "🩹", 4.99),
    Product("rubbing-alcohol-500ml", "Rubbing Alcohol", "health", "500 ml", "🧴", 3.49),
    Product("multivitamin-100", "Multivitamin", "health", "100 tablets", "💊", 12.99),
    Product("vitamin-c-100", "Vitamin C", "health", "100 tablets", "💊", 8.99),
    Product("vitamin-d-100", "Vitamin D", "health", "100 tablets", "💊", 9.99),

    # ------------------------------- Baby --------------------------------- #
    Product("diapers-size3", "Diapers (Size 3)", "baby", "~60 pack", "🧷", 19.99),
    Product("baby-wipes-400", "Baby Wipes", "baby", "400 pack", "🧻", 9.99),
    Product("baby-formula-900g", "Baby Formula", "baby", "900 g", "🍼", 28.99),
    Product("baby-food-jar", "Baby Food (Purée)", "baby", "128 ml", "🍼", 1.49),
    Product("baby-shampoo-400ml", "Baby Shampoo", "baby", "400 ml", "🧴", 5.49),

    # -------------------------------- Pet --------------------------------- #
    Product("dog-food-dry-7kg", "Dry Dog Food", "pet", "7 kg", "🐕", 24.99),
    Product("dog-treats", "Dog Treats", "pet", "each", "🦴", 5.99),
    Product("cat-food-dry-3kg", "Dry Cat Food", "pet", "3 kg", "🐈", 16.99),
    Product("cat-food-wet-12", "Wet Cat Food", "pet", "12 pack", "🐈", 11.99),
    Product("cat-litter-7kg", "Cat Litter", "pet", "7 kg", "🐈", 9.99),
]

PRODUCTS_BY_ID = {p.id: p for p in PRODUCTS}
STORES_BY_ID = {s.id: s for s in STORES}

# Sanity check: product ids must be unique.
assert len(PRODUCTS_BY_ID) == len(PRODUCTS), "duplicate product id detected"


# --------------------------------------------------------------------------- #
# Deterministic price generation
# --------------------------------------------------------------------------- #
def _jitter(store_id: str, product_id: str) -> float:
    """Stable per-(store, product) multiplier in ~[0.95, 1.05].

    Uses a hash so results never change between runs (important for a demo),
    while still giving each store its own little quirks per item.
    """
    h = hashlib.sha256(f"{store_id}:{product_id}".encode()).hexdigest()
    frac = int(h[:8], 16) / 0xFFFFFFFF  # 0..1
    return 0.95 + frac * 0.10


def price_for(store: Store, product: Product) -> Optional[float]:
    """Illustrative price for a product at a store, or None if not carried."""
    if product.id in store.not_carried:
        return None
    cat_mult = store.category_mult.get(product.category, 1.0)
    raw = product.base_price * store.overall_mult * cat_mult * _jitter(store.id, product.id)
    # Round to a realistic .x9 / .x5 feel.
    return round(raw + 0.005, 2)
