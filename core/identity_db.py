"""
╔══════════════════════════════════════════════════════════════════════════════╗
║  IDENTITY DB — Name, City, ZIP, and Area Code databases by US State        ║
║                                                                             ║
║  Datos sinteticos para generar identidades realistas y coherentes.         ║
║  Organizado por estado para mantener coherencia geografica.                ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""

import random
from typing import Optional

# ─── FIRST NAMES ────────────────────────────────────────────────────────────
FIRST_NAMES_MALE = [
    "James", "Robert", "John", "Michael", "David", "William", "Richard", "Joseph",
    "Thomas", "Christopher", "Daniel", "Paul", "Mark", "Donald", "George", "Kenneth",
    "Steven", "Edward", "Brian", "Ronald", "Anthony", "Kevin", "Jason", "Jeffrey",
    "Ryan", "Jacob", "Nicholas", "Eric", "Jonathan", "Stephen", "Larry", "Justin",
    "Scott", "Brandon", "Benjamin", "Samuel", "Raymond", "Gregory", "Frank", "Alexander",
    "Patrick", "Jack", "Dennis", "Jerry", "Tyler", "Aaron", "Jose", "Nathan", "Henry",
    "Douglas", "Peter", "Adam", "Zachary", "Walter", "Kyle", "Ethan", "Jeremy", "Harold",
    "Keith", "Christian", "Roger", "Noah", "Gerald", "Carl", "Dylan", "Arthur", "Austin",
    "Sean", "Terry", "Ethan", "Joe", "Albert", "Liam", "Willie", "Gabriel", "Bruce",
    "Juan", "Logan", "Ralph", "Roy", "Eugene", "Louis", "Billy", "Mason", "Jordan",
    "Bobby", "Philip", "Johnny", "Lucas", "Randy", "Vincent", "Victor", "Danny", "Rodney",
    "Todd", "Cameron", "Luke", "Cody", "Manuel", "Eddie", "Xavier",
]

FIRST_NAMES_FEMALE = [
    "Mary", "Patricia", "Jennifer", "Linda", "Barbara", "Elizabeth", "Susan", "Jessica",
    "Sarah", "Karen", "Lisa", "Nancy", "Betty", "Margaret", "Sandra", "Ashley",
    "Dorothy", "Kimberly", "Emily", "Donna", "Michelle", "Carol", "Amanda", "Melissa",
    "Deborah", "Stephanie", "Rebecca", "Sharon", "Laura", "Cynthia", "Kathleen", "Amy",
    "Angela", "Shirley", "Anna", "Brenda", "Pamela", "Emma", "Nicole", "Helen",
    "Samantha", "Katherine", "Christine", "Debra", "Rachel", "Carolyn", "Janet", "Catherine",
    "Maria", "Olivia", "Heather", "Diane", "Julie", "Joyce", "Victoria", "Kelly",
    "Christina", "Ruth", "Joan", "Virginia", "Rose", "Megan", "Kayla", "Irene",
    "Lauren", "Hannah", "Evelyn", "Judith", "Martha", "Cheryl", "Mildred", "Beverly",
    "Andrea", "Frances", "Diana", "Jacqueline", "Ruby", "Lori", "Teresa", "Gloria",
    "Ella", "Marilyn", "Kathryn", "Avery", "Sara", "Janice", "Grace", "Abigail",
    "Jean", "Alice", "Julia", "Madison", "Sophia", "Mia", "Chloe", "Isabella",
    "Charlotte", "Lily",
]

LAST_NAMES = [
    "Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis",
    "Rodriguez", "Martinez", "Hernandez", "Lopez", "Gonzalez", "Wilson", "Anderson",
    "Thomas", "Taylor", "Moore", "Jackson", "Martin", "Lee", "Perez", "Thompson",
    "White", "Harris", "Sanchez", "Clark", "Ramirez", "Lewis", "Robinson", "Walker",
    "Young", "Allen", "King", "Wright", "Scott", "Torres", "Nguyen", "Hill", "Flores",
    "Green", "Adams", "Nelson", "Baker", "Hall", "Rivera", "Campbell", "Mitchell",
    "Carter", "Roberts", "Gomez", "Phillips", "Evans", "Turner", "Diaz", "Parker",
    "Cruz", "Edwards", "Collins", "Reyes", "Stewart", "Morris", "Morales", "Murphy",
    "Cook", "Rogers", "Gutierrez", "Ortiz", "Morgan", "Cooper", "Peterson", "Bailey",
    "Reed", "Kelly", "Howard", "Ramos", "Kim", "Cox", "Ward", "Richardson", "Watson",
    "Brooks", "Chavez", "Wood", "James", "Bennett", "Gray", "Mendoza", "Ruiz",
    "Hughes", "Price", "Alvarez", "Castillo", "Sanders", "Patel", "Myers", "Long",
    "Ross", "Foster", "Jimenez", "Powell", "Jenkins", "Perry", "Russell", "Sullivan",
    "Bell", "Coleman", "Butler", "Henderson", "Barnes", "Coleman", "Patterson",
    "Jordan", "Reynolds", "Hamilton", "Graham", "Kim", "Gonzales", "Alexander",
    "Freeman", "Stone", "Willis", "Obrien", "Jensen", "Hart", "Wheeler", "Duncan",
    "Knight", "Bradley", "Bishop", "Carr", "Larson", "Greene", "Hansen", "Welch",
    "Fowler", "Garrett", "Harper", "Little", "Woods", "Schmidt", "Hart", "Burns",
    "Olson", "Marsh", "Chapman", "Hunt", "Lee", "Pierce", "Lynch", "Hopkins",
    "Barnett", "Barton", "Clayton", "Stephens", "Hicks", "Gardner", "Warren",
    "Boyd", "Hayes", "Mason", "Fox", "Murray", "Gordon", "Bowman", "West",
    "Sims", "Hale", "Vaughn", "Adkins", "Lucas", "Webb", "Dalton", "Byrd",
    "Carpenter", "Cross", "Newman", "Hoffman", "Porter", "Bush", "Dawson",
    "Joseph", "Lyons", "Parks", "Casey", "Brady", "Blake", "Dunn", "Lambert",
]

# ─── STREET NAMES ──────────────────────────────────────────────────────────
STREET_NAMES = [
    "Main", "Oak", "Pine", "Maple", "Elm", "Cedar", "Birch", "Walnut",
    "Cherry", "Willow", "Ash", "Poplar", "Spruce", "Beech", "Hemlock",
    "Park", "Highland", "Sunset", "Meadow", "River", "Lake", "Hill",
    "Forest", "Valley", "Ridge", "Spring", "Summer", "Autumn", "Winter",
    "Washington", "Lincoln", "Jefferson", "Madison", "Monroe", "Adams",
    "Franklin", "Hamilton", "Jackson", "Grant", "Sherman", "Harrison",
    "First", "Second", "Third", "Fourth", "Fifth", "Sixth", "Seventh",
    "Eighth", "Ninth", "Tenth", "Church", "School", "State", "Center",
    "Broad", "Market", "Water", "Bridge", "Mill", "Railroad", "Front",
    "Liberty", "Union", "Locust", "Chestnut", "Mulberry", "Maple", "Sycamore",
    "Academy", "Arlington", "Belmont", "Beverly", "Cambridge", "Chatham",
    "Clinton", "College", "Columbia", "Concord", "Cottage", "Crest",
    "Deer", "Devon", "Douglas", "Edgewood", "Fairfield", "Fairview",
    "Fern", "Franklin", "Gardner", "Garfield", "Glen", "Granite",
    "Greenwood", "Grove", "Hancock", "Harrison", "Hazel", "Hemlock",
    "Holly", "Hudson", "Huntington", "Irving", "Ivy", "Jefferson", "Juniper",
    "King", "Kingston", "Knox", "Laurel", "Lincoln", "Linden", "Madison",
    "Magnolia", "Marion", "Marshall", "Mayflower", "Monroe", "Morris",
]

STREET_TYPES = ["St", "Ave", "Blvd", "Dr", "Ln", "Rd", "Way", "Pl", "Ct", "Cir", "Ter", "Pkwy"]

# ─── CITIES BY STATE ───────────────────────────────────────────────────────
# (state_code, city, zip_start, zip_end)
CITIES_BY_STATE = {
    "AL": [
        ("Birmingham", 35201, 35299), ("Montgomery", 36101, 36199), ("Mobile", 36601, 36699),
        ("Huntsville", 35801, 35899), ("Tuscaloosa", 35401, 35499), ("Auburn", 36830, 36832),
        ("Dothan", 36301, 36305), ("Decatur", 35601, 35603), ("Florence", 35630, 35634),
    ],
    "AK": [
        ("Anchorage", 99501, 99524), ("Fairbanks", 99701, 99712), ("Juneau", 99801, 99803),
        ("Wasilla", 99654, 99654), ("Sitka", 99835, 99835), ("Ketchikan", 99901, 99901),
    ],
    "AZ": [
        ("Phoenix", 85001, 85099), ("Tucson", 85701, 85799), ("Mesa", 85201, 85216),
        ("Chandler", 85224, 85286), ("Scottsdale", 85250, 85271), ("Glendale", 85301, 85312),
        ("Tempe", 85280, 85289), ("Flagstaff", 86001, 86004), ("Prescott", 86301, 86305),
    ],
    "AR": [
        ("Little Rock", 72201, 72299), ("Fort Smith", 72901, 72919), ("Fayetteville", 72701, 72704),
        ("Springdale", 72762, 72766), ("Jonesboro", 72401, 72404), ("Conway", 72032, 72035),
    ],
    "CA": [
        ("Los Angeles", 90001, 90099), ("San Diego", 92101, 92199), ("San Jose", 95101, 95199),
        ("San Francisco", 94101, 94199), ("Fresno", 93701, 93799), ("Sacramento", 94201, 94299),
        ("Long Beach", 90801, 90899), ("Oakland", 94601, 94699), ("Bakersfield", 93301, 93399),
        ("Anaheim", 92801, 92899), ("Riverside", 92501, 92599), ("Stockton", 95201, 95299),
        ("Irvine", 92602, 92697), ("Santa Ana", 92701, 92799), ("San Bernardino", 92401, 92499),
    ],
    "CO": [
        ("Denver", 80201, 80299), ("Colorado Springs", 80901, 80999), ("Aurora", 80010, 80019),
        ("Fort Collins", 80521, 80528), ("Lakewood", 80214, 80235), ("Boulder", 80301, 80310),
    ],
    "CT": [
        ("Bridgeport", 6601, 6699), ("New Haven", 6501, 6599), ("Hartford", 6101, 6199),
        ("Stamford", 6901, 6999), ("Waterbury", 6701, 6799), ("Norwalk", 6850, 6860),
    ],
    "DE": [
        ("Wilmington", 19801, 19899), ("Dover", 19901, 19906), ("Newark", 19711, 19718),
        ("Middletown", 19709, 19709), ("Smyrna", 19977, 19977),
    ],
    "DC": [
        ("Washington", 20001, 20099), ("Washington", 20201, 20599),
    ],
    "FL": [
        ("Miami", 33101, 33199), ("Jacksonville", 32099, 32299), ("Tampa", 33601, 33699),
        ("Orlando", 32801, 32899), ("St. Petersburg", 33701, 33799), ("Hialeah", 33002, 33018),
        ("Fort Lauderdale", 33301, 33399), ("Tallahassee", 32301, 32399), ("Cape Coral", 33904, 33993),
        ("Port St. Lucie", 34950, 34990), ("Gainesville", 32601, 32614), ("West Palm Beach", 33401, 33422),
    ],
    "GA": [
        ("Atlanta", 30301, 30399), ("Augusta", 30901, 30999), ("Columbus", 31901, 31999),
        ("Savannah", 31401, 31499), ("Macon", 31201, 31299), ("Athens", 30601, 30609),
        ("Valdosta", 31601, 31606), ("Albany", 31701, 31708),
    ],
    "HI": [
        ("Honolulu", 96801, 96899), ("Hilo", 96720, 96721), ("Kailua", 96734, 96734),
        ("Pearl City", 96782, 96782), ("Waipahu", 96797, 96797),
    ],
    "ID": [
        ("Boise", 83701, 83799), ("Meridian", 83642, 83646), ("Nampa", 83651, 83687),
        ("Idaho Falls", 83401, 83406), ("Pocatello", 83201, 83209),
    ],
    "IL": [
        ("Chicago", 60601, 60699), ("Aurora", 60502, 60507), ("Naperville", 60540, 60568),
        ("Joliet", 60431, 60436), ("Rockford", 61101, 61199), ("Springfield", 62701, 62799),
        ("Peoria", 61601, 61699), ("Champaign", 61820, 61826), ("Evanston", 60201, 60209),
    ],
    "IN": [
        ("Indianapolis", 46201, 46299), ("Fort Wayne", 46801, 46899), ("Evansville", 47701, 47799),
        ("South Bend", 46601, 46699), ("Carmel", 46032, 46033), ("Bloomington", 47401, 47408),
        ("Gary", 46401, 46411), ("Lafayette", 47901, 47909),
    ],
    "IA": [
        ("Des Moines", 50301, 50399), ("Cedar Rapids", 52401, 52499), ("Davenport", 52801, 52809),
        ("Sioux City", 51101, 51111), ("Iowa City", 52240, 52246), ("Council Bluffs", 51501, 51503),
    ],
    "KS": [
        ("Wichita", 67201, 67299), ("Overland Park", 66201, 66299), ("Kansas City", 66101, 66199),
        ("Topeka", 66601, 66699), ("Olathe", 66051, 66063), ("Lawrence", 66044, 66049),
    ],
    "KY": [
        ("Louisville", 40201, 40299), ("Lexington", 40502, 40599), ("Bowling Green", 42101, 42104),
        ("Covington", 41011, 41019), ("Frankfort", 40601, 40604), ("Owensboro", 42301, 42304),
    ],
    "LA": [
        ("New Orleans", 70112, 70199), ("Baton Rouge", 70801, 70899), ("Shreveport", 71101, 71199),
        ("Lafayette", 70501, 70509), ("Lake Charles", 70601, 70602), ("Kenner", 70062, 70065),
    ],
    "ME": [
        ("Portland", 4101, 4112), ("Lewiston", 4240, 4243), ("Bangor", 4401, 4402),
        ("Augusta", 4330, 4338), ("Brunswick", 4011, 4011),
    ],
    "MD": [
        ("Baltimore", 21201, 21299), ("Columbia", 21044, 21046), ("Germantown", 20874, 20876),
        ("Silver Spring", 20901, 20918), ("Waldorf", 20601, 20604), ("Annapolis", 21401, 21412),
        ("Rockville", 20847, 20857), ("Frederick", 21701, 21709),
    ],
    "MA": [
        ("Boston", 2101, 2199), ("Worcester", 1601, 1699), ("Springfield", 1101, 1199),
        ("Cambridge", 2138, 2142), ("Lowell", 1850, 1854), ("Quincy", 2169, 2269),
        ("Newton", 2458, 2468), ("Brockton", 2301, 2305),
    ],
    "MI": [
        ("Detroit", 48201, 48299), ("Grand Rapids", 49501, 49599), ("Warren", 48088, 48093),
        ("Sterling Heights", 48310, 48314), ("Ann Arbor", 48103, 48109), ("Lansing", 48901, 48999),
        ("Flint", 48501, 48599), ("Dearborn", 48120, 48128),
    ],
    "MN": [
        ("Minneapolis", 55401, 55499), ("St. Paul", 55101, 55199), ("Rochester", 55901, 55906),
        ("Duluth", 55801, 55812), ("Bloomington", 55420, 55438), ("Plymouth", 55441, 55447),
    ],
    "MS": [
        ("Jackson", 39201, 39299), ("Gulfport", 39501, 39507), ("Southaven", 38671, 38672),
        ("Biloxi", 39530, 39535), ("Hattiesburg", 39401, 39407),
    ],
    "MO": [
        ("Kansas City", 64101, 64199), ("St. Louis", 63101, 63199), ("Springfield", 65801, 65899),
        ("Columbia", 65201, 65205), ("Independence", 64050, 64058), ("St. Charles", 63301, 63304),
    ],
    "MT": [
        ("Billings", 59101, 59108), ("Missoula", 59801, 59808), ("Great Falls", 59401, 59406),
        ("Bozeman", 59715, 59719), ("Helena", 59601, 59626),
    ],
    "NE": [
        ("Omaha", 68101, 68199), ("Lincoln", 68501, 68599), ("Bellevue", 68005, 68005),
        ("Grand Island", 68801, 68803), ("Fremont", 68025, 68026),
    ],
    "NV": [
        ("Las Vegas", 88901, 89199), ("Henderson", 89002, 89099), ("Reno", 89501, 89599),
        ("Sparks", 89431, 89437), ("Carson City", 89701, 89706),
    ],
    "NH": [
        ("Manchester", 3101, 3110), ("Nashua", 3060, 3064), ("Concord", 3301, 3305),
        ("Derry", 3038, 3038), ("Rochester", 3867, 3869),
    ],
    "NJ": [
        ("Newark", 7101, 7199), ("Jersey City", 7097, 7399), ("Paterson", 7501, 7544),
        ("Elizabeth", 7201, 7208), ("Edison", 8817, 8820), ("Trenton", 8601, 8699),
        ("Camden", 8101, 8110), ("Clifton", 7011, 7015),
    ],
    "NM": [
        ("Albuquerque", 87101, 87199), ("Las Cruces", 88001, 88012), ("Santa Fe", 87501, 87509),
        ("Rio Rancho", 87124, 87144), ("Roswell", 88201, 88203),
    ],
    "NY": [
        ("New York", 10001, 10299), ("Buffalo", 14201, 14299), ("Rochester", 14601, 14699),
        ("Syracuse", 13201, 13299), ("Albany", 12201, 12299), ("Yonkers", 10701, 10710),
        ("Mount Vernon", 10550, 10553), ("White Plains", 10601, 10610),
    ],
    "NC": [
        ("Charlotte", 28201, 28299), ("Raleigh", 27601, 27699), ("Greensboro", 27401, 27499),
        ("Durham", 27701, 27799), ("Winston-Salem", 27101, 27199), ("Fayetteville", 28301, 28314),
        ("Cary", 27511, 27519), ("Wilmington", 28401, 28412),
    ],
    "ND": [
        ("Fargo", 58102, 58109), ("Bismarck", 58501, 58507), ("Grand Forks", 58201, 58208),
        ("Minot", 58701, 58708), ("Williston", 58801, 58802),
    ],
    "OH": [
        ("Columbus", 43085, 43299), ("Cleveland", 44101, 44199), ("Cincinnati", 45201, 45299),
        ("Toledo", 43601, 43699), ("Akron", 44301, 44399), ("Dayton", 45401, 45499),
        ("Youngstown", 44501, 44599), ("Canton", 44701, 44799),
    ],
    "OK": [
        ("Oklahoma City", 73101, 73199), ("Tulsa", 74101, 74199), ("Norman", 73019, 73072),
        ("Broken Arrow", 74011, 74014), ("Edmond", 73003, 73083),
    ],
    "OR": [
        ("Portland", 97201, 97299), ("Salem", 97301, 97399), ("Eugene", 97401, 97499),
        ("Gresham", 97030, 97080), ("Hillsboro", 97123, 97124), ("Beaverton", 97075, 97078),
    ],
    "PA": [
        ("Philadelphia", 19019, 19199), ("Pittsburgh", 15106, 15299), ("Allentown", 18101, 18109),
        ("Erie", 16501, 16565), ("Reading", 19601, 19612), ("Scranton", 18501, 18519),
        ("Lancaster", 17601, 17699), ("Harrisburg", 17101, 17199),
    ],
    "RI": [
        ("Providence", 2901, 2999), ("Cranston", 2910, 2921), ("Warwick", 2886, 2889),
        ("Pawtucket", 2860, 2862), ("East Providence", 2914, 2916),
    ],
    "SC": [
        ("Columbia", 29201, 29299), ("Charleston", 29401, 29499), ("Greenville", 29601, 29617),
        ("Spartanburg", 29301, 29307), ("Rock Hill", 29730, 29734), ("Mount Pleasant", 29464, 29466),
    ],
    "SD": [
        ("Sioux Falls", 57101, 57199), ("Rapid City", 57701, 57709), ("Aberdeen", 57401, 57402),
        ("Brookings", 57006, 57007), ("Watertown", 57201, 57201),
    ],
    "TN": [
        ("Nashville", 37201, 37299), ("Memphis", 37501, 38199), ("Knoxville", 37901, 37999),
        ("Chattanooga", 37401, 37499), ("Clarksville", 37040, 37044), ("Murfreesboro", 37127, 37133),
        ("Franklin", 37064, 37069),
    ],
    "TX": [
        ("Houston", 77001, 77099), ("San Antonio", 78201, 78299), ("Dallas", 75201, 75299),
        ("Austin", 73301, 78799), ("Fort Worth", 76101, 76199), ("El Paso", 79901, 79999),
        ("Arlington", 76001, 76019), ("Corpus Christi", 78401, 78499), ("Plano", 75023, 75094),
        ("Lubbock", 79401, 79499), ("Irving", 75014, 75063), ("Garland", 75040, 75049),
    ],
    "UT": [
        ("Salt Lake City", 84101, 84199), ("West Valley City", 84119, 84199),
        ("Provo", 84601, 84606), ("St. George", 84770, 84791), ("Ogden", 84401, 84409),
    ],
    "VT": [
        ("Burlington", 5401, 5408), ("Montpelier", 5601, 5609), ("Rutland", 5701, 5702),
        ("South Burlington", 5403, 5407), ("Barre", 5641, 5641),
    ],
    "VA": [
        ("Virginia Beach", 23450, 23499), ("Norfolk", 23501, 23599), ("Richmond", 23173, 23299),
        ("Alexandria", 22301, 22399), ("Chesapeake", 23320, 23328), ("Arlington", 22201, 22219),
        ("Newport News", 23601, 23609), ("Hampton", 23661, 23670),
    ],
    "WA": [
        ("Seattle", 98101, 98199), ("Spokane", 99201, 99299), ("Tacoma", 98401, 98499),
        ("Vancouver", 98660, 98687), ("Bellevue", 98004, 98009), ("Everett", 98201, 98213),
    ],
    "WV": [
        ("Charleston", 25301, 25399), ("Huntington", 25701, 25799), ("Morgantown", 26501, 26508),
        ("Wheeling", 26003, 26003), ("Parkersburg", 26101, 26105),
    ],
    "WI": [
        ("Milwaukee", 53201, 53299), ("Madison", 53701, 53799), ("Green Bay", 54301, 54399),
        ("Kenosha", 53140, 53144), ("Racine", 53401, 53408), ("Appleton", 54911, 54915),
    ],
    "WY": [
        ("Cheyenne", 82001, 82010), ("Casper", 82601, 82609), ("Laramie", 82070, 82073),
        ("Gillette", 82716, 82718), ("Rock Springs", 82901, 82902),
    ],
    "PR": [
        ("San Juan", 901, 999), ("Bayamon", 956, 961), ("Ponce", 716, 733),
        ("Carolina", 979, 987),
    ],
    "GU": [("Hagatna", 96910, 96932)],
    "VI": [("Charlotte Amalie", 801, 804)],
    "AS": [("Pago Pago", 96799, 96799)],
    "MP": [("Saipan", 96950, 96950)],
    "MIL": [("APO", 9001, 9999), ("FPO", 9501, 9999)],
}

# ─── PHONE AREA CODES BY STATE ────────────────────────────────────────────
AREA_CODES_BY_STATE = {
    "AL": [205, 251, 256, 334, 659, 938],
    "AK": [907],
    "AZ": [480, 520, 602, 623, 928],
    "AR": [479, 501, 870],
    "CA": [209, 213, 310, 323, 408, 415, 424, 442, 510, 530, 559, 562, 619, 626, 650, 657, 661, 669, 707, 714, 747, 760, 805, 818, 820, 831, 840, 858, 909, 916, 919, 925, 949, 951],
    "CO": [303, 719, 720, 970],
    "CT": [203, 475, 860, 959],
    "DE": [302],
    "DC": [202, 771],
    "FL": [239, 305, 321, 352, 386, 407, 561, 689, 727, 754, 772, 786, 813, 850, 863, 904, 941, 954],
    "GA": [229, 404, 470, 478, 678, 706, 762, 770, 912],
    "HI": [808],
    "ID": [208, 986],
    "IL": [217, 224, 309, 312, 331, 447, 464, 618, 630, 708, 730, 773, 779, 815, 847, 861, 872],
    "IN": [219, 260, 317, 463, 574, 765, 812, 930],
    "IA": [319, 515, 563, 641, 712],
    "KS": [316, 620, 785, 913],
    "KY": [270, 364, 502, 606, 859],
    "LA": [225, 318, 337, 504, 985],
    "ME": [207],
    "MD": [240, 301, 410, 443, 667],
    "MA": [339, 351, 413, 508, 617, 774, 781, 857, 978],
    "MI": [231, 248, 269, 313, 517, 586, 616, 734, 810, 906, 947, 989],
    "MN": [218, 320, 507, 612, 651, 763, 952],
    "MS": [228, 601, 662, 769],
    "MO": [314, 417, 573, 636, 660, 816, 975],
    "MT": [406],
    "NE": [308, 402, 531],
    "NV": [702, 725, 775],
    "NH": [603],
    "NJ": [201, 551, 609, 640, 732, 848, 856, 862, 908, 973],
    "NM": [505, 575],
    "NY": [212, 315, 332, 347, 516, 518, 585, 607, 631, 646, 680, 716, 718, 838, 845, 914, 917, 929, 934],
    "NC": [252, 336, 704, 743, 828, 910, 919, 980, 984],
    "ND": [701],
    "OH": [216, 234, 283, 330, 380, 419, 440, 513, 567, 614, 740, 937],
    "OK": [405, 539, 580, 918],
    "OR": [458, 503, 541, 971],
    "PA": [215, 267, 272, 412, 484, 570, 610, 717, 724, 814, 835, 878],
    "RI": [401],
    "SC": [803, 843, 854, 864],
    "SD": [605],
    "TN": [423, 615, 629, 731, 865, 901, 931],
    "TX": [210, 214, 254, 281, 325, 346, 361, 409, 430, 432, 469, 512, 682, 713, 726, 737, 806, 817, 830, 832, 903, 915, 936, 940, 945, 956, 972, 979],
    "UT": [385, 435, 801],
    "VT": [802],
    "VA": [276, 434, 540, 571, 703, 757, 804, 826, 948],
    "WA": [206, 253, 360, 425, 509, 564],
    "WV": [304, 681],
    "WI": [262, 414, 534, 608, 715, 920],
    "WY": [307],
    "PR": [787, 939],
    "GU": [671],
    "VI": [340],
    "AS": [684],
    "MP": [670],
}

# ─── HELPER FUNCTIONS ──────────────────────────────────────────────────────

def get_random_first_name(male: Optional[bool] = None) -> str:
    """Get a random first name."""
    if male is None:
        male = random.random() < 0.5
    pool = FIRST_NAMES_MALE if male else FIRST_NAMES_FEMALE
    return random.choice(pool)


def get_random_last_name() -> str:
    """Get a random last name."""
    return random.choice(LAST_NAMES)


def get_random_address(state: str) -> dict:
    """
    Generate a realistic street address for a given state.
    
    Returns:
        dict with street, city, state, zip
    """
    cities = CITIES_BY_STATE.get(state.upper())
    if not cities:
        return {"street": "123 Main St", "city": "Anytown", "state": state, "zip": "00000"}
    
    city, zip_start, zip_end = random.choice(cities)
    street_num = random.randint(100, 9999)
    street_name = random.choice(STREET_NAMES)
    street_type = random.choice(STREET_TYPES)
    zip_code = random.randint(zip_start, zip_end)
    
    return {
        "street": f"{street_num} {street_name} {street_type}",
        "city": city,
        "state": state,
        "zip": f"{zip_code:05d}",
    }


def get_random_phone(state: str) -> str:
    """
    Generate a realistic US phone number for a given state.
    Format: (XXX) XXX-XXXX
    """
    area_codes = AREA_CODES_BY_STATE.get(state.upper(), [555])
    area = random.choice(area_codes)
    prefix = random.randint(200, 999)
    line = random.randint(1000, 9999)
    return f"({area}) {prefix}-{line:04d}"


def get_random_email(first_name: str, last_name: str) -> str:
    """Generate a realistic email address."""
    domains = [
        "gmail.com", "yahoo.com", "outlook.com", "hotmail.com", "icloud.com",
        "aol.com", "protonmail.com", "mail.com", "live.com", "msn.com",
        "att.net", "verizon.net", "comcast.net", "sbcglobal.net", "earthlink.net",
    ]
    domain = random.choice(domains)
    # Random format
    fmt = random.randint(0, 3)
    if fmt == 0:
        return f"{first_name.lower()}.{last_name.lower()}@{domain}"
    elif fmt == 1:
        return f"{first_name.lower()}{last_name.lower()}{random.randint(1, 99)}@{domain}"
    elif fmt == 2:
        return f"{first_name[0].lower()}{last_name.lower()}@{domain}"
    else:
        return f"{last_name.lower()}.{first_name.lower()}{random.randint(10, 99)}@{domain}"
