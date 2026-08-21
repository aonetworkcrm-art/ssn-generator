"""
╔══════════════════════════════════════════════════════════════════════════════╗
║  📊 IDENTITY ENRICHMENT — Coherent Personal Data Engine                    ║
║                                                                             ║
║  Añade datos contextuales a identidades sinteticas:                         ║
║  - Ocupacion (coherente con edad y educacion)                              ║
║  - Empresa (coherente con estado e industria)                              ║
║  - Ingresos (coherentes con edad y ocupacion)                              ║
║  - Educacion (coherente con edad)                                          ║
║  - Score crediticio (coherente con ingresos)                               ║
║  - Vivienda (coherente con ingresos)                                       ║
║  - Vehiculo (coherente con ingresos)                                       ║
║                                                                             ║
║  COHERENCE ENGINE:                                                         ║
║  Edad → Educacion → Ocupacion → Ingresos → Credit Score                   ║
║                                           → Vivienda                       ║
║                                           → Vehiculo                       ║
║  Estado → Industria → Empresa                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""

import random
from typing import Optional, List


# ─── EDUCATION LEVELS ────────────────────────────────────────────────────────
EDUCATION_LEVELS = ["High School", "Some College", "Associate", "Bachelor's", "Master's", "Doctorate"]

# Age → Education probability weights
# Format: (min_age, max_age): [(education, weight), ...]
AGE_EDUCATION_WEIGHTS = [
    (18, 22, [
        ("High School", 40), ("Some College", 40), ("Associate", 15), ("Bachelor's", 5),
    ]),
    (23, 30, [
        ("Some College", 10), ("Associate", 10), ("Bachelor's", 50), ("Master's", 25), ("Doctorate", 5),
    ]),
    (31, 50, [
        ("Some College", 8), ("Associate", 10), ("Bachelor's", 40), ("Master's", 30), ("Doctorate", 12),
    ]),
    (51, 65, [
        ("High School", 10), ("Some College", 12), ("Associate", 10), ("Bachelor's", 35), ("Master's", 25), ("Doctorate", 8),
    ]),
    (66, 120, [
        ("High School", 20), ("Some College", 15), ("Associate", 10), ("Bachelor's", 30), ("Master's", 20), ("Doctorate", 5),
    ]),
]

# ─── OCCUPATIONS BY EDUCATION ───────────────────────────────────────────────
# Format: education_level: [(occupation, min_income, max_income, category)]
OCCUPATIONS_BY_EDUCATION = {
    "High School": [
        ("Cashier", 22000, 32000, "entry"),
        ("Retail Associate", 24000, 35000, "entry"),
        ("Waiter/Waitress", 18000, 45000, "entry"),
        ("Construction Worker", 32000, 55000, "skilled"),
        ("Truck Driver", 40000, 65000, "skilled"),
        ("Warehouse Worker", 28000, 42000, "entry"),
        ("Janitor", 22000, 35000, "entry"),
        ("Security Guard", 25000, 40000, "entry"),
        ("Farm Worker", 24000, 38000, "entry"),
        ("Housekeeper", 20000, 34000, "entry"),
        ("Landscaper", 26000, 45000, "entry"),
        ("Delivery Driver", 28000, 48000, "entry"),
        ("Fast Food Worker", 18000, 28000, "entry"),
        ("Packer", 24000, 36000, "entry"),
        ("Grocery Bagger", 20000, 30000, "entry"),
    ],
    "Some College": [
        ("Administrative Assistant", 30000, 47000, "entry"),
        ("Sales Associate", 28000, 55000, "entry"),
        ("Customer Service Rep", 28000, 45000, "entry"),
        ("Medical Assistant", 32000, 48000, "skilled"),
        ("Pharmacy Technician", 30000, 44000, "skilled"),
        ("Electrician", 45000, 75000, "skilled"),
        ("Plumber", 42000, 72000, "skilled"),
        ("Police Officer", 45000, 70000, "skilled"),
        ("Firefighter", 40000, 65000, "skilled"),
        ("HVAC Technician", 40000, 65000, "skilled"),
        ("EMT", 32000, 50000, "skilled"),
        ("Barber", 25000, 45000, "entry"),
        ("Carpenter", 38000, 62000, "skilled"),
        ("Chef", 30000, 60000, "skilled"),
        ("Freight Agent", 35000, 55000, "entry"),
    ],
    "Associate": [
        ("Dental Hygienist", 55000, 85000, "professional"),
        ("Radiologic Technologist", 50000, 78000, "professional"),
        ("Web Developer", 45000, 85000, "professional"),
        ("Paralegal", 40000, 65000, "professional"),
        ("Veterinary Technician", 30000, 48000, "skilled"),
        ("HVAC Technician", 45000, 68000, "skilled"),
        ("Computer Support Specialist", 40000, 65000, "professional"),
        ("Registered Nurse (ADN)", 55000, 85000, "professional"),
        ("Dental Assistant", 35000, 55000, "skilled"),
        ("Physical Therapist Assistant", 45000, 65000, "professional"),
        ("Sonographer", 60000, 85000, "professional"),
        ("Surgical Technologist", 42000, 62000, "professional"),
        ("IT Support Specialist", 40000, 65000, "professional"),
        ("CAD Technician", 40000, 60000, "professional"),
    ],
    "Bachelor's": [
        ("Software Engineer", 65000, 130000, "professional"),
        ("Teacher", 40000, 65000, "professional"),
        ("Registered Nurse (BSN)", 58000, 95000, "professional"),
        ("Accountant", 50000, 85000, "professional"),
        ("Marketing Manager", 55000, 110000, "professional"),
        ("Financial Analyst", 55000, 95000, "professional"),
        ("Human Resources Specialist", 42000, 75000, "professional"),
        ("Social Worker", 38000, 62000, "professional"),
        ("Graphic Designer", 40000, 75000, "professional"),
        ("Real Estate Agent", 35000, 100000, "professional"),
        ("Civil Engineer", 60000, 110000, "professional"),
        ("Mechanical Engineer", 65000, 115000, "professional"),
        ("Electrical Engineer", 70000, 125000, "professional"),
        ("Business Analyst", 55000, 95000, "professional"),
        ("Sales Manager", 60000, 130000, "professional"),
        ("Project Manager", 55000, 110000, "professional"),
        ("Operations Manager", 60000, 110000, "professional"),
        ("Medical Lab Scientist", 50000, 78000, "professional"),
        ("Journalist", 35000, 70000, "professional"),
        ("Database Administrator", 60000, 105000, "professional"),
    ],
    "Master's": [
        ("Data Scientist", 80000, 150000, "advanced"),
        ("Nurse Practitioner", 95000, 135000, "advanced"),
        ("Physical Therapist", 75000, 105000, "advanced"),
        ("Psychologist", 60000, 110000, "advanced"),
        ("Social Work Supervisor", 55000, 85000, "professional"),
        ("Project Manager (PMP)", 75000, 130000, "advanced"),
        ("Speech-Language Pathologist", 65000, 95000, "professional"),
        ("Biochemist", 60000, 110000, "advanced"),
        ("Epidemiologist", 60000, 100000, "advanced"),
        ("Urban Planner", 55000, 90000, "professional"),
        ("Occupational Therapist", 70000, 100000, "advanced"),
        ("Physician Assistant", 95000, 130000, "advanced"),
        ("Statistician", 70000, 120000, "advanced"),
        ("Economist", 70000, 130000, "advanced"),
        ("Mental Health Counselor", 45000, 75000, "professional"),
    ],
    "Doctorate": [
        ("Physician (MD)", 150000, 350000, "executive"),
        ("Lawyer (JD)", 80000, 200000, "executive"),
        ("Professor (PhD)", 60000, 130000, "advanced"),
        ("Dentist (DDS)", 120000, 200000, "executive"),
        ("Pharmacist (PharmD)", 100000, 145000, "advanced"),
        ("Psychiatrist (MD)", 180000, 280000, "executive"),
        ("Research Scientist (PhD)", 70000, 140000, "advanced"),
        ("Optometrist (OD)", 95000, 140000, "advanced"),
        ("Veterinarian (DVM)", 75000, 120000, "advanced"),
        ("University Dean", 100000, 250000, "executive"),
        ("Chief Medical Officer", 200000, 400000, "executive"),
        ("Clinical Psychologist (PsyD)", 70000, 120000, "advanced"),
    ],
}

# ─── STATE INDUSTRIES ──────────────────────────────────────────────────────
# Top industries and example companies by state
STATE_INDUSTRIES = {
    "CA": {
        "industries": ["Technology", "Entertainment", "Aerospace", "Agriculture", "Healthcare"],
        "companies": [
            "Google", "Apple", "Meta", "Netflix", "Tesla", "Disney", "Intel",
            "Oracle", "Uber", "LinkedIn", "Salesforce", "Adobe", "Nvidia",
            "Boeing", "SpaceX", "Northrop Grumman", "Sony Pictures", "Activision Blizzard",
            "Kaiser Permanente", "Cedars-Sinai", "UCLA Health", "Sutter Health",
        ],
    },
    "NY": {
        "industries": ["Finance", "Media", "Fashion", "Healthcare", "Real Estate"],
        "companies": [
            "JPMorgan Chase", "Goldman Sachs", "Morgan Stanley", "Citigroup", "Bank of America",
            "The New York Times", "Warner Bros. Discovery", "NBCUniversal", "Paramount Global",
            "Columbia University", "NYU Langone Health", "Mount Sinai Health System",
            "Estee Lauder", "Ralph Lauren", "Calvin Klein",
            "New York Life Insurance", "MetLife", "American International Group",
        ],
    },
    "TX": {
        "industries": ["Energy", "Healthcare", "Technology", "Aerospace", "Manufacturing"],
        "companies": [
            "ExxonMobil", "ConocoPhillips", "Chevron", "Shell", "Valero Energy",
            "AT&T", "Texas Instruments", "Dell Technologies", "HP Inc.",
            "Southwest Airlines", "American Airlines", "Lockheed Martin",
            "Baylor Scott & White Health", "UT Southwestern Medical Center",
            "Halliburton", "Schlumberger", "Sysco", "McKesson",
        ],
    },
    "FL": {
        "industries": ["Tourism", "Real Estate", "Healthcare", "Agriculture", "Aerospace"],
        "companies": [
            "Walt Disney World", "Universal Orlando Resort", "Marriott International",
            "Darden Restaurants", "Publix", "AutoNation",
            "Baptist Health South Florida", "AdventHealth", "University of Miami Health",
            "Raytheon Technologies", "Embraer",
            "Lennar Corporation", "D.R. Horton", "Related Group",
        ],
    },
    "IL": {
        "industries": ["Finance", "Manufacturing", "Healthcare", "Education", "Transportation"],
        "companies": [
            "Boeing", "McDonald's", "United Airlines", "Abbott Laboratories", "AbbVie",
            "Caterpillar", "Deere & Company", "Walgreens Boots Alliance",
            "Allstate", "CNA Financial", "Discover Financial Services",
            "Northwestern Memorial Hospital", "University of Chicago Medical Center",
            "Molex", "Motorola Solutions", "RR Donnelley",
        ],
    },
    "WA": {
        "industries": ["Technology", "Aerospace", "Retail", "Healthcare", "Brewing"],
        "companies": [
            "Microsoft", "Amazon", "Starbucks", "Costco", "T-Mobile US",
            "Boeing", "Blue Origin", "PACCAR",
            "Providence Health & Services", "Virginia Mason Medical Center",
            "Expedia Group", "Zillow", "Tableau", "F5 Networks",
        ],
    },
    "MA": {
        "industries": ["Education", "Healthcare", "Technology", "Finance", "Biotechnology"],
        "companies": [
            "MIT", "Harvard University", "Boston University", "Northeastern University",
            "Mass General Brigham", "Boston Children's Hospital", "Dana-Farber Cancer Institute",
            "Raytheon Technologies", "General Electric", "Biogen", "Moderna",
            "State Street Corporation", "Fidelity Investments", "Liberty Mutual",
            "Wayfair", "Boston Scientific", "Thermo Fisher Scientific",
        ],
    },
    "PA": {
        "industries": ["Healthcare", "Education", "Manufacturing", "Finance", "Energy"],
        "companies": [
            "University of Pennsylvania", "Penn Medicine", "UPMC", "Jefferson Health",
            "Comcast", "Pittsburgh Plate Glass (PPG)", "Westinghouse Electric Company",
            "US Steel", "Wawa Inc.", "Giant Food Stores",
            "PNC Financial Services", "Lincoln Financial Group",
            "Eaton Corporation", "Hershey Company", "Kraft Heinz",
        ],
    },
    "GA": {
        "industries": ["Healthcare", "Logistics", "Media", "Manufacturing", "Finance"],
        "companies": [
            "Emory Healthcare", "Northside Hospital", "Wellstar Health System",
            "Delta Air Lines", "UPS", "Coca-Cola Company", "Home Depot",
            "Southern Company", "Georgia Power", "Mercedes-Benz USA",
            "AT&T Mobility", "NCR Corporation", "AGCO Corporation",
            "SunTrust (Truist)", "Global Payments",
        ],
    },
    "OH": {
        "industries": ["Manufacturing", "Healthcare", "Education", "Insurance", "Retail"],
        "companies": [
            "Procter & Gamble", "Kroger", "Cardinal Health", "Nationwide Insurance",
            "Honda of America", "General Electric Aviation", "Goodyear Tire & Rubber",
            "Cleveland Clinic", "OhioHealth", "Nationwide Children's Hospital",
            "Ohio State University", "Case Western Reserve University",
            "Sherwin-Williams", "Parker-Hannifin",
        ],
    },
    "MI": {
        "industries": ["Automotive", "Healthcare", "Insurance", "Manufacturing", "Technology"],
        "companies": [
            "General Motors", "Ford Motor Company", "Stellantis (Chrysler)",
            "Detroit Medical Center", "Beaumont Health", "Henry Ford Health System",
            "Dow Chemical", "Whirlpool Corporation", "Kellogg Company",
            "University of Michigan", "Wayne State University",
            "Quicken Loans (Rocket Companies)", "Lear Corporation",
            "Auto-Owners Insurance", "Michigan Mutual",
        ],
    },
    "NC": {
        "industries": ["Healthcare", "Education", "Technology", "Finance", "Manufacturing"],
        "companies": [
            "Duke University Health System", "UNC Health Care", "Wake Forest Baptist Health",
            "Bank of America", "Wells Fargo", "BB&T (Truist)",
            "Lenovo (North America HQ)", "SAS Institute", "Red Hat (IBM)",
            "Lowe's Home Improvement", "Food Lion",
            "Siemens Energy", "Volvo Trucks", "Cummins Inc.",
        ],
    },
    "CO": {
        "industries": ["Technology", "Healthcare", "Outdoor Recreation", "Energy", "Aerospace"],
        "companies": [
            "UCHealth", "Children's Hospital Colorado", "Denver Health",
            "Lockheed Martin Space Systems", "Ball Aerospace", "Sierra Space",
            "Arrow Electronics", "DaVita Inc.", "DISH Network",
            "Vail Resorts", "Aspen Skiing Company", "Chipotle Mexican Grill",
            "Newmont Mining", "SM Energy", "Ovintiv",
        ],
    },
    "PR": {
        "industries": ["Healthcare", "Tourism", "Finance", "Pharmaceuticals", "Education"],
        "companies": [
            "HIMA San Pablo", "Hospital Auxilio Mutuo", "University of Puerto Rico Hospital",
            "Popular Inc.", "Banco Popular", "FirstBank",
            "Merck & Co. (PR)", "Johnson & Johnson (PR)", "Bristol Myers Squibb (PR)",
            "Inter American University of Puerto Rico", "Universidad de Puerto Rico",
            "Wyndham Grand Rio Mar", "El Conquistador Resort", "Condado Vanderbilt Hotel",
            "Puerto Rico Electric Power Authority", "Puerto Rico Ports Authority",
        ],
    },
    "GU": {
        "industries": ["Tourism", "Military", "Healthcare", "Education", "Retail"],
        "companies": [
            "Guam Memorial Hospital", "Naval Hospital Guam",
            "University of Guam", "Guam Community College",
            "Hilton Guam Resort & Spa", "Dusit Thani Guam Resort", "Pacific Islands Club",
            "Andersen Air Force Base", "Naval Base Guam",
            "DFS Group (Guam)", "T Galleria Guam", "Micronesia Mall",
            "Government of Guam", "Port Authority of Guam",
        ],
    },
    "VI": {
        "industries": ["Tourism", "Healthcare", "Education", "Finance", "Retail"],
        "companies": [
            "Governor Juan F. Luis Hospital", "Schneider Regional Medical Center",
            "University of the Virgin Islands", "Antilles School",
            "Marriott's Frenchman's Cove", "The Ritz-Carlton St. Thomas", "Westin St. John Resort",
            "FirstBank Virgin Islands", "Banco Popular Virgin Islands",
            "Kmart (VI)", "Plaza Extra",
            "Virgin Islands Water and Power Authority", "Virgin Islands Port Authority",
        ],
    },
    "AZ": {
        "industries": ["Healthcare", "Technology", "Hospitality", "Mining", "Aerospace"],
        "companies": [
            "HonorHealth", "Banner Health", "Mayo Clinic (Phoenix)",
            "Intel Corporation", "Avnet", "GoDaddy",
            "Freeport-McMoRan", "ASARCO",
            "Raytheon Missiles & Defense", "Honeywell Aerospace",
            "Marriott International (Southwest)", "The Phoenician Resort",
        ],
    },
    "Default": {
        "industries": ["Healthcare", "Education", "Finance", "Manufacturing", "Retail"],
        "companies": [
            "Community Health Systems", "Regional Medical Center",
            "State University", "Community College District",
            "First National Bank", "Regional Financial Services",
            "General Manufacturing Inc.", "Precision Parts Corp",
            "RetailMax Group", "Express Distribution Co.",
            "Premier Landscaping", "City School District",
            "County Government", "Municipal Services Dept.",
        ],
    },
}

# ─── CREDIT SCORE RANGES BY INCOME ──────────────────────────────────────────
INCOME_CREDIT_SCORES = [
    (0, 30000, 500, 640),
    (30000, 55000, 580, 700),
    (55000, 85000, 620, 740),
    (85000, 130000, 680, 790),
    (130000, 200000, 720, 820),
    (200000, 1000000, 750, 850),
]

# ─── HOUSING BY INCOME ──────────────────────────────────────────────────────
INCOME_HOUSING = [
    (0, 30000, [
        ("Studio Apartment (Rent)", 0.45),
        ("1-Bedroom Apartment (Rent)", 0.35),
        ("Shared House (Rent)", 0.20),
    ]),
    (30000, 55000, [
        ("1-Bedroom Apartment (Rent)", 0.35),
        ("2-Bedroom Apartment (Rent)", 0.30),
        ("Studio Apartment (Rent)", 0.15),
        ("Small Condo (Mortgage)", 0.20),
    ]),
    (55000, 85000, [
        ("2-Bedroom Apartment (Rent)", 0.25),
        ("3-Bedroom House (Rent)", 0.15),
        ("Townhouse (Mortgage)", 0.25),
        ("Small House (Mortgage)", 0.35),
    ]),
    (85000, 130000, [
        ("3-Bedroom House (Mortgage)", 0.40),
        ("Townhouse (Mortgage)", 0.20),
        ("Condo (Mortgage)", 0.20),
        ("Luxury Apartment (Rent)", 0.20),
    ]),
    (130000, 200000, [
        ("4-Bedroom House (Mortgage)", 0.40),
        ("Luxury Townhouse (Mortgage)", 0.20),
        ("Waterfront Property (Mortgage)", 0.20),
        ("Modern Condo (Mortgage)", 0.20),
    ]),
    (200000, 1000000, [
        ("Executive Estate (Own)", 0.35),
        ("Luxury Waterfront Home (Own)", 0.25),
        ("Historic Mansion (Own)", 0.15),
        ("Modern Smart Home (Mortgage)", 0.25),
    ]),
]

# ─── VEHICLES BY INCOME ────────────────────────────────────────────────────
INCOME_VEHICLES = [
    (0, 30000, [
        ("2008-2012 Honda Civic", 0.25),
        ("2007-2011 Toyota Corolla", 0.30),
        ("2009-2013 Ford Focus", 0.20),
        ("2010-2014 Nissan Altima", 0.15),
        ("None (Public Transit)", 0.10),
    ]),
    (30000, 55000, [
        ("2015-2019 Toyota Camry", 0.25),
        ("2016-2020 Honda Accord", 0.20),
        ("2017-2021 Ford Escape", 0.20),
        ("2018-2022 Nissan Rogue", 0.15),
        ("2015-2019 Subaru Outback", 0.10),
        ("2016-2020 Hyundai Elantra", 0.10),
    ]),
    (55000, 85000, [
        ("2019-2023 Toyota RAV4", 0.20),
        ("2020-2024 Honda CR-V", 0.20),
        ("2021-2024 Ford F-150", 0.15),
        ("2020-2023 Jeep Grand Cherokee", 0.15),
        ("2021-2024 Subaru Forester", 0.10),
        ("2019-2022 BMW 3 Series", 0.10),
        ("2020-2023 Audi Q5", 0.10),
    ]),
    (85000, 130000, [
        ("2022-2024 BMW X5", 0.20),
        ("2021-2024 Mercedes-Benz GLE", 0.15),
        ("2022-2024 Lexus RX", 0.20),
        ("2023-2024 Tesla Model Y", 0.20),
        ("2022-2024 Audi Q7", 0.15),
        ("2021-2024 Porsche Cayenne", 0.10),
    ]),
    (130000, 200000, [
        ("2023-2024 Mercedes-Benz S-Class", 0.15),
        ("2024 Tesla Model S", 0.20),
        ("2023-2024 Porsche 911", 0.15),
        ("2022-2024 BMW 7 Series", 0.15),
        ("2023-2024 Range Rover Sport", 0.15),
        ("2023-2024 Lexus LS", 0.10),
        ("2024 Porsche Taycan", 0.10),
    ]),
    (200000, 1000000, [
        ("2024 Ferrari Roma", 0.10),
        ("2024 Lamborghini Urus", 0.10),
        ("2024 Rolls-Royce Ghost", 0.10),
        ("2024 Bentley Continental GT", 0.10),
        ("2024 Porsche 911 Turbo S", 0.15),
        ("2024 Mercedes-Benz Maybach", 0.15),
        ("2024 Range Rover Autobiography", 0.15),
        ("2024 BMW i7 M70", 0.15),
    ]),
]

# ─── WEIGHTED RANDOM SELECTION ──────────────────────────────────────────────

def _weighted_choice(items_with_weights: list) -> any:
    """Pick a random item from a list of (item, weight) tuples."""
    total = sum(w for _, w in items_with_weights)
    r = random.uniform(0, total)
    cumulative = 0
    for item, weight in items_with_weights:
        cumulative += weight
        if r <= cumulative:
            return item
    return items_with_weights[-1][0]


# ─── COHERENT EDUCATION SELECTION ───────────────────────────────────────────

def get_education_for_age(age: int) -> str:
    """Select an education level coherent with age."""
    for min_age, max_age, options in AGE_EDUCATION_WEIGHTS:
        if min_age <= age <= max_age:
            return _weighted_choice(options)
    return "Bachelor's"


# ─── COHERENT OCCUPATION SELECTION ─────────────────────────────────────────

def get_occupation_for_education(education: str) -> dict:
    """Select an occupation coherent with education level."""
    occupations = OCCUPATIONS_BY_EDUCATION.get(education, OCCUPATIONS_BY_EDUCATION["Some College"])
    occupation = random.choice(occupations)
    return {
        "title": occupation[0],
        "income_min": occupation[1],
        "income_max": occupation[2],
        "category": occupation[3],
    }


# ─── COHERENT INCOME GENERATION ────────────────────────────────────────────

def get_income_for_occupation(occupation_data: dict, age: int) -> int:
    """Generate a realistic income within the occupation's range, adjusted by age."""
    income_min = occupation_data["income_min"]
    income_max = occupation_data["income_max"]
    
    # Older = more experienced = higher end of range
    if age < 25:
        # Entry level: lower end
        income = int(income_min + (income_max - income_min) * random.uniform(0, 0.2))
    elif age < 35:
        # Early career: mid-lower
        income = int(income_min + (income_max - income_min) * random.uniform(0.2, 0.5))
    elif age < 50:
        # Mid career: mid-upper
        income = int(income_min + (income_max - income_min) * random.uniform(0.4, 0.75))
    elif age < 65:
        # Senior: upper end
        income = int(income_min + (income_max - income_min) * random.uniform(0.6, 0.95))
    else:
        # Retirement age: potentially part-time or consulting
        income = int(income_min + (income_max - income_min) * random.uniform(0.2, 0.6))
    
    # Round to nearest 1000
    income = round(income / 1000) * 1000
    return max(15000, income)


# ─── COHERENT COMPANY SELECTION ────────────────────────────────────────────

def get_company_for_state(state: str, occupation_category: str) -> str:
    """Select a company coherent with the state and occupation category."""
    state_data = STATE_INDUSTRIES.get(state.upper(), STATE_INDUSTRIES["Default"])
    companies = state_data["companies"]
    
    # For executive/advanced roles, pick more prestigious companies
    if occupation_category in ("executive", "advanced"):
        # Filter to higher-tier companies (shorter names tend to be bigger brands)
        premium_pool = [c for c in companies if any(
            brand in c for brand in ["University", "Medical", "Hospital", "Health", "Institute"]
        )] or companies
        return random.choice(premium_pool)
    
    return random.choice(companies)


# ─── COHERENT CREDIT SCORE ──────────────────────────────────────────────────

def get_credit_score(income: int) -> dict:
    """Generate a realistic credit score based on income."""
    for min_inc, max_inc, min_score, max_score in INCOME_CREDIT_SCORES:
        if min_inc <= income < max_inc:
            score = random.randint(min_score, max_score)
            break
    else:
        score = random.randint(600, 750)
    
    # Categorize
    if score >= 800:
        category = "Excellent"
        label = "🌟 Excellent"
    elif score >= 740:
        category = "Very Good"
        label = "✅ Very Good"
    elif score >= 670:
        category = "Good"
        label = "👍 Good"
    elif score >= 580:
        category = "Fair"
        label = "⚠️ Fair"
    else:
        category = "Poor"
        label = "🔴 Poor"
    
    return {
        "score": score,
        "category": category,
        "label": label,
        "excellent_rating": score >= 740,
        "good_rating": score >= 670,
    }


# ─── COHERENT HOUSING ──────────────────────────────────────────────────────

def get_housing(income: int) -> str:
    """Select a housing type coherent with income."""
    for min_inc, max_inc, options in INCOME_HOUSING:
        if min_inc <= income < max_inc:
            return _weighted_choice(options)
    return "3-Bedroom House (Mortgage)"


# ─── COHERENT VEHICLE ──────────────────────────────────────────────────────

def get_vehicle(income: int) -> str:
    """Select a vehicle coherent with income."""
    for min_inc, max_inc, options in INCOME_VEHICLES:
        if min_inc <= income < max_inc:
            return _weighted_choice(options)
    return "2020-2023 Toyota Camry"


# ─── ENRICHMENT FUNCTIONS ───────────────────────────────────────────────────

def enrich_identity(identity: dict) -> dict:
    """
    Take an existing identity dict and add enrichment data.
    
    The enrichment is coherent with the identity's age, state, etc.
    
    Args:
        identity: Dict with at minimum 'age' and 'address.state'
    
    Returns:
        dict with added enrichment fields
    """
    enriched = dict(identity)  # Copy
    
    age = identity.get("age", 35)
    state = "Unknown"
    if "address" in identity:
        state = identity["address"].get("state", "Unknown")
    elif "state" in identity:
        state = identity["state"]
    
    # 1. Determine education (coherent with age)
    education = get_education_for_age(age)
    enriched["education"] = education
    
    # 2. Determine occupation (coherent with education)
    occupation_data = get_occupation_for_education(education)
    enriched["occupation"] = occupation_data["title"]
    enriched["occupation_category"] = occupation_data["category"]
    
    # 3. Determine income (coherent with age + occupation)
    income = get_income_for_occupation(occupation_data, age)
    enriched["income"] = income
    enriched["income_formatted"] = f"${income:,}/year"
    
    # 4. Company (coherent with state + occupation)
    company = get_company_for_state(state, occupation_data["category"])
    enriched["company"] = company
    enriched["industry"] = "Unknown"
    state_data = STATE_INDUSTRIES.get(state.upper(), STATE_INDUSTRIES.get("Default"))
    if state_data and "industries" in state_data:
        industry = random.choice(state_data["industries"])
        enriched["industry"] = industry
    
    # 5. Credit score (coherent with income)
    credit = get_credit_score(income)
    enriched["credit_score"] = credit["score"]
    enriched["credit_category"] = credit["category"]
    enriched["credit_label"] = credit["label"]
    enriched["credit_good"] = credit["good_rating"]
    
    # 6. Housing (coherent with income)
    housing = get_housing(income)
    enriched["housing"] = housing
    housing_parts = housing.split(" (")
    enriched["housing_type"] = housing_parts[0] if housing_parts else housing
    enriched["housing_status"] = housing_parts[1].rstrip(")") if len(housing_parts) > 1 else "Unknown"
    
    # 7. Vehicle (coherent with income)
    vehicle = get_vehicle(income)
    enriched["vehicle"] = vehicle
    
    return enriched


def enrich_identity_batch(identities: List[dict]) -> List[dict]:
    """Enrich multiple identities."""
    return [enrich_identity(id) for id in identities]


def generate_enriched_identity(
    state: Optional[str] = None,
    age_range: tuple = (18, 80),
    include_ssn: bool = True,
) -> dict:
    """
    Generate a fully enriched identity from scratch.
    
    Combines identity generation with enrichment in one step.
    
    Args:
        state: Optional state code
        age_range: Tuple of (min_age, max_age)
        include_ssn: Include SSN
    
    Returns:
        dict with full identity + enrichment data
    """
    from .identity_generator import generate_identity
    
    identity = generate_identity(
        state=state,
        include_ssn=include_ssn,
        age_range=age_range,
    )
    
    return enrich_identity(identity)


def generate_enriched_batch(
    count: int = 10,
    state: Optional[str] = None,
    age_range: tuple = (18, 80),
    include_ssn: bool = True,
    unique: bool = True,
) -> List[dict]:
    """
    Generate multiple fully enriched identities.
    
    Args:
        count: Number of profiles
        state: Optional state filter
        age_range: Age range tuple
        include_ssn: Include SSN
        unique: Ensure unique profiles
    
    Returns:
        List of enriched identity dicts
    """
    from .identity_generator import generate_identity_batch
    
    identities = generate_identity_batch(
        count=count,
        state=state,
        include_ssn=include_ssn,
        age_range=age_range,
        unique=unique,
    )
    
    return enrich_identity_batch(identities)
