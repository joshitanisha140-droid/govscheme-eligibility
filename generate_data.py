"""
generate_data.py
-----------------
One-time generator that builds schemes.json containing 100 Indian government
schemes (Central + State), each with a COMPLETE eligibility rule-set so the
eligibility_engine.py can do real matching (not just text search).

Run:  python generate_data.py
Output: schemes.json
"""

import json

# ---------------------------------------------------------------------------
# Helper to build a scheme record with sensible defaults so every scheme has
# the SAME schema (this uniform schema is what the AI eligibility agent
# reasons over).
# ---------------------------------------------------------------------------
def scheme(
    id, name, ministry, level, category, description, benefits,
    min_age=0, max_age=100, gender="Any", income_max=None,
    social_category=None, states=None, occupation=None,
    education=None, disability=False, bpl_only=False,
    student=False, farmer=False, women_only=False,
    documents=None, apply_mode="Online via official portal / CSC center",
    tags=None,
):
    return {
        "id": id,
        "name": name,
        "ministry": ministry,
        "level": level,                     # Central / State
        "category": category,               # Education, Health, Agriculture...
        "description": description,
        "benefits": benefits,
        "eligibility": {
            "min_age": min_age,
            "max_age": max_age,
            "gender": gender,                # Any / Male / Female / Transgender
            "income_max": income_max,        # annual family income cap (INR), None = no cap
            "social_category": social_category or ["General", "OBC", "SC", "ST", "EWS"],
            "states": states or ["All India"],
            "occupation": occupation or ["Any"],
            "education": education or ["Any"],
            "disability_required": disability,
            "bpl_only": bpl_only,
            "student_only": student,
            "farmer_only": farmer,
            "women_only": women_only,
        },
        "documents_required": documents or [
            "Aadhaar Card", "Income Certificate", "Residence Proof", "Bank Passbook"
        ],
        "apply_mode": apply_mode,
        "tags": tags or [],
    }


schemes = []

# ============================= 1-10: EDUCATION =============================
schemes.append(scheme(1, "PM Scholarship Scheme", "Ministry of Defence", "Central", "Education",
    "Financial assistance for higher education to wards of Ex-servicemen/serving personnel.",
    "Rs. 2500-3000 per month scholarship",
    min_age=17, max_age=30, income_max=800000, student=True,
    education=["Undergraduate", "Postgraduate", "Professional Degree"],
    documents=["Aadhaar Card", "Ex-servicemen ID", "Admission Proof", "Income Certificate"],
    tags=["scholarship", "defence", "student"]))

schemes.append(scheme(2, "National Means-cum-Merit Scholarship", "Ministry of Education", "Central", "Education",
    "Scholarship for meritorious students of economically weaker sections to prevent dropout at class 8.",
    "Rs. 12000 per year",
    min_age=13, max_age=16, income_max=350000, student=True,
    education=["Class 9-12"],
    tags=["scholarship", "school", "merit"]))

schemes.append(scheme(3, "Post Matric Scholarship for SC Students", "Ministry of Social Justice", "Central", "Education",
    "Scholarship for SC students studying post matriculation/secondary stage.",
    "Full tuition fee + maintenance allowance",
    min_age=15, max_age=35, income_max=250000, social_category=["SC"], student=True,
    tags=["scholarship", "sc", "student"]))

schemes.append(scheme(4, "Post Matric Scholarship for ST Students", "Ministry of Tribal Affairs", "Central", "Education",
    "Financial assistance for ST students pursuing post-matric education.",
    "Full tuition fee + maintenance allowance",
    min_age=15, max_age=35, income_max=250000, social_category=["ST"], student=True,
    tags=["scholarship", "st", "student"]))

schemes.append(scheme(5, "Beti Bachao Beti Padhao", "Ministry of Women & Child Development", "Central", "Education",
    "Scheme to improve child sex ratio and promote education of girl child.",
    "Awareness support, school incentives for girl child",
    min_age=0, max_age=18, gender="Female", women_only=True,
    tags=["girl child", "education", "women"]))

schemes.append(scheme(6, "Sukanya Samriddhi Yojana", "Ministry of Finance", "Central", "Education/Savings",
    "Small savings scheme for the girl child to fund her education and marriage.",
    "High interest rate savings account, tax benefits",
    min_age=0, max_age=10, gender="Female", women_only=True,
    documents=["Birth Certificate of Girl Child", "Aadhaar of Guardian", "Address Proof"],
    tags=["savings", "girl child"]))

schemes.append(scheme(7, "National Fellowship for OBC Students", "Ministry of Social Justice", "Central", "Education",
    "Fellowship for OBC students pursuing M.Phil/PhD.",
    "Monthly fellowship + contingency grant",
    min_age=21, max_age=35, income_max=600000, social_category=["OBC"], student=True,
    education=["M.Phil", "PhD"], tags=["fellowship", "obc", "research"]))

schemes.append(scheme(8, "Pragati Scholarship for Girls (AICTE)", "Ministry of Education", "Central", "Education",
    "Scholarship to support technical education of girl students.",
    "Rs. 50000 per year",
    min_age=17, max_age=30, gender="Female", income_max=800000, women_only=True,
    education=["Diploma", "Undergraduate"], student=True,
    tags=["scholarship", "technical", "girls"]))

schemes.append(scheme(9, "Saksham Scholarship for Specially Abled", "Ministry of Education", "Central", "Education",
    "Scholarship for differently-abled students in technical education.",
    "Rs. 50000 per year",
    min_age=17, max_age=30, income_max=800000, disability=True, student=True,
    tags=["scholarship", "disability", "technical"]))

schemes.append(scheme(10, "Mid-Day Meal Scheme (PM POSHAN)", "Ministry of Education", "Central", "Education/Nutrition",
    "Free nutritious meals for school children to improve enrolment and nutrition.",
    "Free daily cooked meal at school",
    min_age=5, max_age=14, education=["Class 1-8"], student=True,
    tags=["nutrition", "school"]))

# ============================ 11-22: AGRICULTURE ============================
schemes.append(scheme(11, "PM Kisan Samman Nidhi", "Ministry of Agriculture", "Central", "Agriculture",
    "Income support to all landholding farmer families.",
    "Rs. 6000 per year in 3 installments",
    farmer=True, income_max=None,
    documents=["Aadhaar Card", "Land Records", "Bank Passbook"],
    tags=["farmer", "income support"]))

schemes.append(scheme(12, "Pradhan Mantri Fasal Bima Yojana", "Ministry of Agriculture", "Central", "Agriculture",
    "Crop insurance scheme protecting farmers against crop loss/damage.",
    "Insurance cover with subsidized premium",
    farmer=True,
    documents=["Aadhaar Card", "Land Records", "Sowing Certificate", "Bank Passbook"],
    tags=["farmer", "insurance"]))

schemes.append(scheme(13, "Kisan Credit Card Scheme", "Ministry of Agriculture", "Central", "Agriculture",
    "Easy access to credit for farmers for agricultural needs.",
    "Short-term credit up to Rs. 3 lakh at subsidized interest",
    farmer=True, min_age=18, max_age=75,
    tags=["farmer", "credit"]))

schemes.append(scheme(14, "Soil Health Card Scheme", "Ministry of Agriculture", "Central", "Agriculture",
    "Provides soil nutrient status and fertilizer recommendations to farmers.",
    "Free soil testing and health card",
    farmer=True, tags=["farmer", "soil"]))

schemes.append(scheme(15, "PM Krishi Sinchai Yojana", "Ministry of Agriculture", "Central", "Agriculture",
    "Scheme to expand irrigation coverage and improve water use efficiency.",
    "Subsidy on micro-irrigation equipment",
    farmer=True, tags=["farmer", "irrigation"]))

schemes.append(scheme(16, "Rashtriya Krishi Vikas Yojana", "Ministry of Agriculture", "Central", "Agriculture",
    "Incentivizes states to increase investment in agriculture.",
    "Financial assistance for agri infrastructure projects",
    farmer=True, tags=["farmer", "infrastructure"]))

schemes.append(scheme(17, "National Livestock Mission", "Ministry of Agriculture", "Central", "Agriculture",
    "Sustainable development of livestock sector including poultry, goat, sheep.",
    "Subsidy for entrepreneurship in livestock rearing",
    farmer=True, occupation=["Farmer", "Livestock Rearer"], tags=["livestock", "farmer"]))

schemes.append(scheme(18, "Gujarat Krishi Mahotsav Assistance", "Govt of Gujarat", "State", "Agriculture",
    "State scheme supporting Gujarat farmers with modern farming inputs.",
    "Subsidy on seeds, equipment and training",
    farmer=True, states=["Gujarat"], tags=["farmer", "gujarat"]))

schemes.append(scheme(19, "e-NAM (National Agriculture Market)", "Ministry of Agriculture", "Central", "Agriculture",
    "Online trading platform for agricultural commodities for better price discovery.",
    "Access to pan-India electronic mandi network",
    farmer=True, tags=["farmer", "market"]))

schemes.append(scheme(20, "PM Kisan Maandhan Yojana", "Ministry of Agriculture", "Central", "Agriculture/Pension",
    "Pension scheme for small and marginal farmers.",
    "Rs. 3000 monthly pension after age 60",
    farmer=True, min_age=18, max_age=40, income_max=200000,
    tags=["farmer", "pension"]))

schemes.append(scheme(21, "Paramparagat Krishi Vikas Yojana", "Ministry of Agriculture", "Central", "Agriculture",
    "Promotes organic farming practices among farmer clusters.",
    "Financial support of Rs. 50000/hectare over 3 years",
    farmer=True, tags=["organic", "farmer"]))

schemes.append(scheme(22, "Agriculture Infrastructure Fund", "Ministry of Agriculture", "Central", "Agriculture",
    "Financing facility for post-harvest management infrastructure.",
    "Interest subvention of 3% on loans up to Rs. 2 crore",
    farmer=True, occupation=["Farmer", "FPO", "Agri-entrepreneur"],
    tags=["infrastructure", "farmer"]))

# ============================== 23-34: HEALTH ==============================
schemes.append(scheme(23, "Ayushman Bharat PM-JAY", "Ministry of Health", "Central", "Health",
    "Health insurance covering secondary and tertiary hospitalization.",
    "Rs. 5 lakh health cover per family per year",
    income_max=250000, bpl_only=True,
    tags=["health insurance", "bpl"]))

schemes.append(scheme(24, "Janani Suraksha Yojana", "Ministry of Health", "Central", "Health",
    "Safe motherhood intervention promoting institutional delivery among poor pregnant women.",
    "Cash assistance for institutional delivery",
    gender="Female", women_only=True, income_max=250000,
    tags=["maternity", "women"]))

schemes.append(scheme(25, "Pradhan Mantri Matru Vandana Yojana", "Ministry of Women & Child Development", "Central", "Health",
    "Maternity benefit for pregnant and lactating mothers.",
    "Rs. 5000 in installments for first living child",
    gender="Female", women_only=True,
    tags=["maternity", "women"]))

schemes.append(scheme(26, "National Health Mission", "Ministry of Health", "Central", "Health",
    "Universal access to equitable, affordable healthcare services.",
    "Free diagnostics, medicines at public health facilities",
    tags=["health", "universal"]))

schemes.append(scheme(27, "Rashtriya Bal Swasthya Karyakram", "Ministry of Health", "Central", "Health",
    "Child health screening and early intervention services.",
    "Free screening & treatment for birth defects, deficiencies",
    min_age=0, max_age=18, tags=["child health"]))

schemes.append(scheme(28, "PM National Dialysis Programme", "Ministry of Health", "Central", "Health",
    "Free dialysis services for poor patients at district hospitals.",
    "Free dialysis sessions",
    income_max=250000, bpl_only=True, tags=["health", "dialysis"]))

schemes.append(scheme(29, "Mission Indradhanush", "Ministry of Health", "Central", "Health",
    "Immunization program to cover unvaccinated/partially vaccinated children and pregnant women.",
    "Free vaccination",
    max_age=2, tags=["immunization", "child"]))

schemes.append(scheme(30, "Gujarat Mukhyamantri Amrutam Yojana", "Govt of Gujarat", "State", "Health",
    "Cashless health insurance for BPL and lower middle-class families in Gujarat.",
    "Cover up to Rs. 5 lakh for treatment",
    states=["Gujarat"], income_max=400000, tags=["health insurance", "gujarat"]))

schemes.append(scheme(31, "National Programme for Elderly (NPHCE)", "Ministry of Health", "Central", "Health",
    "Dedicated healthcare facilities for senior citizens.",
    "Free geriatric OPD, medicines and aids",
    min_age=60, tags=["senior citizen", "health"]))

schemes.append(scheme(32, "PM Surakshit Matritva Abhiyan", "Ministry of Health", "Central", "Health",
    "Free ante-natal checkups for pregnant women on 9th of every month.",
    "Free ANC checkups",
    gender="Female", women_only=True, tags=["maternity"]))

schemes.append(scheme(33, "Deendayal Antyodaya Yojana Health Cover", "Ministry of Rural Development", "Central", "Health",
    "Health support component for self-help group members below poverty line.",
    "Subsidized health check-ups",
    income_max=200000, bpl_only=True, tags=["health", "shg"]))

schemes.append(scheme(34, "National Tobacco Control Programme", "Ministry of Health", "Central", "Health",
    "De-addiction and awareness support against tobacco use.",
    "Free counselling & de-addiction support",
    tags=["health", "de-addiction"]))

# ============================ 35-46: EMPLOYMENT/SKILL =======================
schemes.append(scheme(35, "PM Kaushal Vikas Yojana", "Ministry of Skill Development", "Central", "Employment",
    "Free skill training and certification for youth to improve employability.",
    "Free training + certificate + placement assistance",
    min_age=15, max_age=45, education=["Any"],
    tags=["skill", "employment", "youth"]))

schemes.append(scheme(36, "MGNREGA", "Ministry of Rural Development", "Central", "Employment",
    "Guarantees 100 days of wage employment per year to rural households.",
    "100 days guaranteed wage employment",
    min_age=18, occupation=["Rural Labourer", "Any"],
    tags=["employment", "rural"]))

schemes.append(scheme(37, "PM Employment Generation Programme", "Ministry of MSME", "Central", "Employment",
    "Credit-linked subsidy for setting up micro-enterprises.",
    "Subsidy up to 35% of project cost",
    min_age=18, max_age=50, education=["Class 8 pass"],
    tags=["self-employment", "msme"]))

schemes.append(scheme(38, "Startup India Seed Fund Scheme", "Ministry of Commerce", "Central", "Employment",
    "Financial assistance to startups for proof of concept and market entry.",
    "Grant/debt up to Rs. 20 lakh",
    min_age=18, occupation=["Entrepreneur"], tags=["startup", "entrepreneur"]))

schemes.append(scheme(39, "Stand Up India Scheme", "Ministry of Finance", "Central", "Employment",
    "Bank loans for SC/ST and women entrepreneurs to set up greenfield enterprises.",
    "Loan between Rs. 10 lakh to Rs. 1 crore",
    min_age=18, social_category=["SC", "ST"], occupation=["Entrepreneur"],
    tags=["entrepreneur", "sc", "st", "women"]))

schemes.append(scheme(40, "Deen Dayal Upadhyaya Grameen Kaushalya Yojana", "Ministry of Rural Development", "Central", "Employment",
    "Skill training for rural poor youth for placement in the private sector.",
    "Free residential skill training + placement",
    min_age=15, max_age=35, income_max=200000, occupation=["Rural Youth"],
    tags=["skill", "rural", "youth"]))

schemes.append(scheme(41, "Atmanirbhar Bharat Rozgar Yojana", "Ministry of Labour", "Central", "Employment",
    "Incentive to employers for creating new employment.",
    "EPF contribution support for new employees",
    min_age=18, tags=["employment", "epf"]))

schemes.append(scheme(42, "National Career Service Scheme", "Ministry of Labour", "Central", "Employment",
    "Online job matching and career counselling platform.",
    "Free job matching, career counselling",
    tags=["employment", "career"]))

schemes.append(scheme(43, "Mudra Yojana", "Ministry of Finance", "Central", "Employment",
    "Collateral-free loans to micro/small enterprises.",
    "Loan up to Rs. 10 lakh",
    min_age=18, occupation=["Entrepreneur", "Small Business Owner"],
    tags=["loan", "msme", "entrepreneur"]))

schemes.append(scheme(44, "Gujarat Mukhyamantri Yuva Swavalamban Yojana", "Govt of Gujarat", "State", "Employment",
    "Financial help for higher education & self-employment of Gujarat youth.",
    "Tuition fee assistance and loan subsidy",
    states=["Gujarat"], min_age=17, max_age=30, income_max=600000,
    tags=["youth", "gujarat", "education"]))

schemes.append(scheme(45, "PM SVANidhi", "Ministry of Housing & Urban Affairs", "Central", "Employment",
    "Micro-credit facility for street vendors.",
    "Working capital loan up to Rs. 50000",
    occupation=["Street Vendor"], min_age=18, tags=["street vendor", "loan"]))

schemes.append(scheme(46, "Skill India Digital Hub", "Ministry of Skill Development", "Central", "Employment",
    "Digital platform for skilling, upskilling and job opportunities.",
    "Free access to skilling courses & job listings",
    min_age=15, tags=["skill", "digital"]))

# ============================= 47-58: HOUSING ===============================
schemes.append(scheme(47, "PM Awas Yojana (Urban)", "Ministry of Housing & Urban Affairs", "Central", "Housing",
    "Affordable housing for urban poor and middle-income groups.",
    "Interest subsidy on home loans / financial assistance",
    income_max=1800000, tags=["housing", "urban"]))

schemes.append(scheme(48, "PM Awas Yojana (Gramin)", "Ministry of Rural Development", "Central", "Housing",
    "Housing for rural houseless and those living in kutcha houses.",
    "Financial assistance of Rs. 1.2 lakh for house construction",
    income_max=None, bpl_only=True, occupation=["Rural Household"],
    tags=["housing", "rural"]))

schemes.append(scheme(49, "Credit Linked Subsidy Scheme (CLSS)", "Ministry of Housing & Urban Affairs", "Central", "Housing",
    "Interest subsidy for first-time home buyers under PMAY.",
    "Subsidy up to Rs. 2.67 lakh on home loan",
    income_max=1800000, tags=["housing", "loan"]))

schemes.append(scheme(50, "Gujarat Mukhyamantri Gruh Yojana", "Govt of Gujarat", "State", "Housing",
    "Affordable housing scheme for EWS/LIG families in Gujarat.",
    "Subsidized housing units",
    states=["Gujarat"], income_max=600000, tags=["housing", "gujarat"]))

schemes.append(scheme(51, "Rajiv Awas Yojana", "Ministry of Housing & Urban Affairs", "Central", "Housing",
    "Slum redevelopment and affordable housing for slum dwellers.",
    "In-situ housing redevelopment",
    bpl_only=True, tags=["housing", "slum"]))

schemes.append(scheme(52, "Affordable Rental Housing Complexes", "Ministry of Housing & Urban Affairs", "Central", "Housing",
    "Affordable rental housing for urban migrants and poor.",
    "Subsidized rental housing units",
    occupation=["Migrant Worker", "Urban Poor"], tags=["housing", "rental"]))

schemes.append(scheme(53, "Indira Awaas Yojana", "Ministry of Rural Development", "Central", "Housing",
    "Predecessor scheme for housing to rural BPL households (legacy beneficiaries).",
    "Financial assistance for house construction",
    bpl_only=True, tags=["housing", "rural", "legacy"]))

schemes.append(scheme(54, "PMAY Middle Income Group Scheme", "Ministry of Housing & Urban Affairs", "Central", "Housing",
    "Interest subsidy for middle income home buyers.",
    "Interest subsidy 3-4% on home loan",
    income_max=1800000, tags=["housing", "mig"]))

schemes.append(scheme(55, "Deendayal Antyodaya Yojana Housing Support", "Ministry of Rural Development", "Central", "Housing",
    "Housing support for SHG members below poverty line.",
    "Subsidized housing loan through SHG",
    bpl_only=True, gender="Female", tags=["housing", "shg", "women"]))

schemes.append(scheme(56, "Gujarat 1 Lakh Housing Scheme for Urban Poor", "Govt of Gujarat", "State", "Housing",
    "State housing units allotment for economically weaker urban families.",
    "Allotment of low-cost housing units",
    states=["Gujarat"], income_max=300000, tags=["housing", "gujarat", "urban poor"]))

schemes.append(scheme(57, "National Urban Livelihoods Mission Shelter Component", "Ministry of Housing & Urban Affairs", "Central", "Housing",
    "Night shelters for urban homeless.",
    "Free shelter facilities",
    bpl_only=True, tags=["shelter", "homeless"]))

schemes.append(scheme(58, "PMAY Light House Projects", "Ministry of Housing & Urban Affairs", "Central", "Housing",
    "Innovative fast-track construction technology housing for EWS.",
    "Ready-to-move EWS housing units",
    income_max=300000, tags=["housing", "technology"]))

# ============================= 59-70: WOMEN/CHILD ===========================
schemes.append(scheme(59, "Ujjwala Yojana", "Ministry of Petroleum", "Central", "Women & Child",
    "Free LPG connections to women from BPL households.",
    "Free LPG gas connection with first refill",
    gender="Female", bpl_only=True, women_only=True, tags=["lpg", "women", "bpl"]))

schemes.append(scheme(60, "Mahila Shakti Kendra", "Ministry of Women & Child Development", "Central", "Women & Child",
    "Empowerment of rural women through community participation.",
    "Skill development, employment & digital literacy support",
    gender="Female", women_only=True, tags=["women", "empowerment"]))

schemes.append(scheme(61, "One Stop Centre Scheme", "Ministry of Women & Child Development", "Central", "Women & Child",
    "Support for women affected by violence, providing medical, legal and counselling aid.",
    "Free medical, legal, police & counselling assistance",
    gender="Female", women_only=True, tags=["women safety"]))

schemes.append(scheme(62, "Working Women Hostel Scheme", "Ministry of Women & Child Development", "Central", "Women & Child",
    "Safe accommodation for working women away from home.",
    "Subsidized hostel accommodation",
    gender="Female", women_only=True, occupation=["Working Woman"], tags=["women", "hostel"]))

schemes.append(scheme(63, "Mahila E-Haat", "Ministry of Women & Child Development", "Central", "Women & Child",
    "Online marketing platform for women entrepreneurs.",
    "Free online selling platform",
    gender="Female", women_only=True, occupation=["Entrepreneur"], tags=["women", "entrepreneur"]))

schemes.append(scheme(64, "ICDS (Anganwadi Services)", "Ministry of Women & Child Development", "Central", "Women & Child",
    "Supplementary nutrition, health checkup for children and mothers.",
    "Free nutrition, immunization, pre-school education",
    max_age=6, tags=["child", "nutrition"]))

schemes.append(scheme(65, "Nirbhaya Fund Schemes", "Ministry of Women & Child Development", "Central", "Women & Child",
    "Safety infrastructure and support services for women.",
    "Safety infrastructure & helpline support",
    gender="Female", women_only=True, tags=["women safety"]))

schemes.append(scheme(66, "Gujarat Vahli Dikri Yojana", "Govt of Gujarat", "State", "Women & Child",
    "Financial assistance for girl child's education and marriage in Gujarat.",
    "Rs. 1,10,000 cumulative benefit",
    states=["Gujarat"], gender="Female", income_max=200000, women_only=True,
    tags=["girl child", "gujarat"]))

schemes.append(scheme(67, "Balika Samriddhi Yojana", "Ministry of Women & Child Development", "Central", "Women & Child",
    "Financial assistance at birth and during schooling of girl child in BPL families.",
    "Birth grant + annual scholarships",
    gender="Female", bpl_only=True, women_only=True, tags=["girl child", "bpl"]))

schemes.append(scheme(68, "SNEH Scheme Gujarat", "Govt of Gujarat", "State", "Women & Child",
    "Nutrition support for adolescent girls in Gujarat.",
    "Free nutrition supplements",
    states=["Gujarat"], gender="Female", min_age=11, max_age=19, women_only=True,
    tags=["gujarat", "nutrition", "adolescent"]))

schemes.append(scheme(69, "Swadhar Greh Scheme", "Ministry of Women & Child Development", "Central", "Women & Child",
    "Rehabilitation of women in difficult circumstances.",
    "Shelter, food, clothing & counselling",
    gender="Female", women_only=True, tags=["women", "rehabilitation"]))

schemes.append(scheme(70, "PM Vaya Vandana Yojana", "Ministry of Finance", "Central", "Women & Child/Pension",
    "Pension scheme (also open to women) for senior citizens with guaranteed returns.",
    "Guaranteed pension on investment",
    min_age=60, tags=["pension", "senior citizen"]))

# ============================ 71-82: SENIOR/DISABILITY =======================
schemes.append(scheme(71, "Indira Gandhi National Old Age Pension Scheme", "Ministry of Rural Development", "Central", "Senior Citizen",
    "Monthly pension for elderly BPL citizens.",
    "Rs. 200-500 monthly pension",
    min_age=60, bpl_only=True, tags=["pension", "elderly", "bpl"]))

schemes.append(scheme(72, "Atal Pension Yojana", "Ministry of Finance", "Central", "Senior Citizen/Pension",
    "Guaranteed pension scheme for unorganized sector workers.",
    "Pension Rs. 1000-5000 per month after 60",
    min_age=18, max_age=40, occupation=["Unorganized Sector Worker"],
    tags=["pension", "unorganized sector"]))

schemes.append(scheme(73, "Rashtriya Vayoshri Yojana", "Ministry of Social Justice", "Central", "Senior Citizen",
    "Free aids and assistive living devices for senior citizens BPL.",
    "Free walking sticks, hearing aids, wheelchairs etc.",
    min_age=60, bpl_only=True, tags=["elderly", "assistive devices"]))

schemes.append(scheme(74, "Disability Pension Scheme", "Ministry of Social Justice", "Central", "Disability",
    "Monthly pension for persons with severe disability.",
    "Rs. 300-500 monthly pension",
    disability=True, income_max=200000, tags=["disability", "pension"]))

schemes.append(scheme(75, "ADIP Scheme (Assistive Devices)", "Ministry of Social Justice", "Central", "Disability",
    "Assistance to disabled persons for purchase of aids/appliances.",
    "Free/subsidized assistive devices",
    disability=True, income_max=300000, tags=["disability", "devices"]))

schemes.append(scheme(76, "Deendayal Disabled Rehabilitation Scheme", "Ministry of Social Justice", "Central", "Disability",
    "Rehabilitation support through NGOs for disabled persons.",
    "Free rehabilitation & vocational training",
    disability=True, tags=["disability", "rehabilitation"]))

schemes.append(scheme(77, "National Handicapped Finance Development Corp Loan", "Ministry of Social Justice", "Central", "Disability",
    "Concessional loans for self-employment of persons with disabilities.",
    "Loan up to Rs. 25 lakh at subsidized interest",
    disability=True, min_age=18, occupation=["Entrepreneur"], tags=["disability", "loan"]))

schemes.append(scheme(78, "Sugamya Bharat Abhiyan", "Ministry of Social Justice", "Central", "Disability",
    "Accessibility campaign for creating barrier-free environment.",
    "Access to accessible public infrastructure",
    disability=True, tags=["disability", "accessibility"]))

schemes.append(scheme(79, "Gujarat Divyang Sahay Yojana", "Govt of Gujarat", "State", "Disability",
    "Financial assistance to persons with disabilities in Gujarat.",
    "Monthly assistance Rs. 1000-1500",
    states=["Gujarat"], disability=True, income_max=300000, tags=["disability", "gujarat"]))

schemes.append(scheme(80, "National Trust Niramaya Health Scheme", "Ministry of Social Justice", "Central", "Disability",
    "Health insurance for persons with Autism, Cerebral Palsy, MR, Multiple Disability.",
    "Health insurance cover up to Rs. 1 lakh",
    disability=True, tags=["disability", "health insurance"]))

schemes.append(scheme(81, "Senior Citizen Savings Scheme", "Ministry of Finance", "Central", "Senior Citizen",
    "High interest savings scheme for senior citizens.",
    "Attractive fixed interest rate on deposit",
    min_age=60, tags=["savings", "senior citizen"]))

schemes.append(scheme(82, "Varishtha Pension Bima Yojana", "Ministry of Finance", "Central", "Senior Citizen",
    "Pension scheme providing assured returns to elderly.",
    "Guaranteed monthly pension",
    min_age=60, tags=["pension", "senior citizen"]))

# ============================= 83-94: FINANCE/SOCIAL =========================
schemes.append(scheme(83, "PM Jan Dhan Yojana", "Ministry of Finance", "Central", "Financial Inclusion",
    "Universal access to banking with zero-balance savings account.",
    "Free bank account, RuPay card, accident insurance",
    min_age=10, tags=["banking", "financial inclusion"]))

schemes.append(scheme(84, "PM Jeevan Jyoti Bima Yojana", "Ministry of Finance", "Central", "Insurance",
    "Life insurance scheme with low annual premium.",
    "Rs. 2 lakh life cover at Rs. 436/year premium",
    min_age=18, max_age=50, tags=["insurance", "life"]))

schemes.append(scheme(85, "PM Suraksha Bima Yojana", "Ministry of Finance", "Central", "Insurance",
    "Accidental insurance scheme at very low premium.",
    "Rs. 2 lakh accident cover at Rs. 20/year premium",
    min_age=18, max_age=70, tags=["insurance", "accident"]))

schemes.append(scheme(86, "PM Vaya Vandana Yojana - Finance", "Ministry of Finance", "Central", "Financial Inclusion",
    "Financial product for senior citizen income security.",
    "Guaranteed pension on lump sum investment",
    min_age=60, tags=["finance", "senior citizen"]))

schemes.append(scheme(87, "Sovereign Gold Bond Scheme", "Ministry of Finance", "Central", "Financial Inclusion",
    "Government securities denominated in gold for investors.",
    "Interest + market-linked gold value returns",
    min_age=18, tags=["investment", "gold"]))

schemes.append(scheme(88, "National Pension System (NPS)", "Ministry of Finance", "Central", "Pension",
    "Voluntary, defined contribution pension scheme.",
    "Market-linked retirement corpus with tax benefit",
    min_age=18, max_age=70, tags=["pension", "retirement"]))

schemes.append(scheme(89, "Stand Up India Women Entrepreneur Loan", "Ministry of Finance", "Central", "Financial Inclusion",
    "Bank loan facility exclusively promoting women entrepreneurs.",
    "Loan between Rs. 10 lakh to Rs. 1 crore",
    gender="Female", women_only=True, occupation=["Entrepreneur"],
    tags=["women", "entrepreneur", "loan"]))

schemes.append(scheme(90, "Varishtha Nagrik Kalyan Yojana Gujarat", "Govt of Gujarat", "State", "Senior Citizen",
    "State welfare scheme for senior citizens of Gujarat.",
    "Concessions in travel, healthcare & utility bills",
    states=["Gujarat"], min_age=60, tags=["senior citizen", "gujarat"]))

schemes.append(scheme(91, "Credit Guarantee Fund Scheme for MSE", "Ministry of MSME", "Central", "Financial Inclusion",
    "Collateral-free credit to micro and small enterprises.",
    "Loan guarantee cover up to Rs. 2 crore",
    occupation=["Entrepreneur", "MSME Owner"], tags=["msme", "credit"]))

schemes.append(scheme(92, "Interest Subvention Scheme for MSMEs", "Ministry of MSME", "Central", "Financial Inclusion",
    "Interest subsidy on incremental credit for MSMEs.",
    "2% interest subvention on loans",
    occupation=["MSME Owner"], tags=["msme", "subsidy"]))

schemes.append(scheme(93, "PM Vishwakarma Yojana", "Ministry of MSME", "Central", "Financial Inclusion",
    "Support for traditional artisans and craftspeople.",
    "Toolkit incentive + collateral-free loan up to Rs. 3 lakh",
    min_age=18, occupation=["Artisan", "Craftsperson"], tags=["artisan", "loan"]))

schemes.append(scheme(94, "PM Street Vendor Digital Payment Incentive", "Ministry of Housing & Urban Affairs", "Central", "Financial Inclusion",
    "Cashback incentive to street vendors for digital transactions.",
    "Monthly cashback up to Rs. 100",
    occupation=["Street Vendor"], tags=["street vendor", "digital payment"]))

# =============================== 95-100: MISC =================================
schemes.append(scheme(95, "One Nation One Ration Card", "Ministry of Food & Consumer Affairs", "Central", "Food Security",
    "Portability of ration card benefits across India.",
    "Subsidized foodgrains from any FPS in India",
    bpl_only=True, tags=["food security", "ration"]))

schemes.append(scheme(96, "PM Ujjwala 2.0", "Ministry of Petroleum", "Central", "Women & Child",
    "Extension of LPG scheme covering migrant families without address proof.",
    "Free LPG connection + first refill + stove",
    gender="Female", bpl_only=True, women_only=True, tags=["lpg", "migrant", "women"]))

schemes.append(scheme(97, "Digital India Land Records Modernization", "Ministry of Rural Development", "Central", "Governance",
    "Digitization of land records for transparency.",
    "Free digital land record access",
    occupation=["Landowner"], tags=["land records", "digital"]))

schemes.append(scheme(98, "Gujarat Kisan Parivahan Yojana", "Govt of Gujarat", "State", "Agriculture",
    "Subsidy on vehicles for farmers to transport produce.",
    "Subsidy on purchase of transport vehicle",
    states=["Gujarat"], farmer=True, tags=["farmer", "gujarat", "transport"]))

schemes.append(scheme(99, "Digital Saksharta Abhiyan (DISHA)", "Ministry of Electronics & IT", "Central", "Education",
    "Digital literacy training for rural households.",
    "Free digital literacy training & certification",
    tags=["digital literacy", "rural"]))

schemes.append(scheme(100, "Gujarat Vidyalaxmi Bond Yojana", "Govt of Gujarat", "State", "Education",
    "Education bond scheme for girl child of BPL families in Gujarat.",
    "Bond maturing to Rs. 25000-50000 for education",
    states=["Gujarat"], gender="Female", bpl_only=True, women_only=True,
    tags=["girl child", "gujarat", "bpl", "education"]))

assert len(schemes) == 100, f"Expected 100 schemes, got {len(schemes)}"

# ---------------------------------------------------------------------------
# Official government links for every scheme (by id). Where a scheme-specific
# page is not certain, the ministry/state's official portal is used instead —
# still an authentic .gov.in / official source, not a random third party site.
# NOTE: government URLs occasionally change; verify before including in a
# final report/citation.
# ---------------------------------------------------------------------------
OFFICIAL_URLS = {
    1: "https://ksb.gov.in/pm-scholarship-scheme.htm",
    2: "https://scholarships.gov.in/",
    3: "https://scholarships.gov.in/",
    4: "https://scholarships.gov.in/",
    5: "https://wcd.nic.in/bbbp-schemes",
    6: "https://www.indiapost.gov.in/Financial/pages/content/sukanya-samriddhi-account.aspx",
    7: "https://scholarships.gov.in/",
    8: "https://www.aicte-pragati-saksham-gov.in/",
    9: "https://www.aicte-pragati-saksham-gov.in/",
    10: "https://pmposhan.education.gov.in/",
    11: "https://pmkisan.gov.in/",
    12: "https://pmfby.gov.in/",
    13: "https://www.jansamarth.in/",
    14: "https://soilhealth.dac.gov.in/",
    15: "https://pmksy.gov.in/",
    16: "https://rkvy.nic.in/",
    17: "https://dahd.nic.in/schemes/programmes/national-livestock-mission",
    18: "https://ikhedut.gujarat.gov.in/",
    19: "https://www.enam.gov.in/",
    20: "https://maandhan.in/",
    21: "https://pgsindia-ncof.gov.in/PKVY/index.aspx",
    22: "https://agriinfra.dac.gov.in/",
    23: "https://pmjay.gov.in/",
    24: "https://nhm.gov.in/",
    25: "https://pmmvy.wcd.gov.in/",
    26: "https://nhm.gov.in/",
    27: "https://nhm.gov.in/",
    28: "https://nhm.gov.in/",
    29: "https://main.mohfw.gov.in/",
    30: "https://www.magujarat.com/",
    31: "https://main.mohfw.gov.in/services/programmes/national-programme-health-care-elderly-nphce",
    32: "https://pmsma.mohfw.gov.in/",
    33: "https://nrlm.gov.in/",
    34: "https://ntcp.mohfw.gov.in/",
    35: "https://www.pmkvyofficial.org/",
    36: "https://nrega.nic.in/",
    37: "https://www.kviconline.gov.in/pmegpeportal/pmegphome/index.jsp",
    38: "https://seedfund.startupindia.gov.in/",
    39: "https://www.standupmitra.in/",
    40: "https://ddugky.gov.in/",
    41: "https://labour.gov.in/abry",
    42: "https://www.ncs.gov.in/",
    43: "https://www.mudra.org.in/",
    44: "https://mysy.guj.nic.in/",
    45: "https://pmsvanidhi.mohua.gov.in/",
    46: "https://www.skillindiadigital.gov.in/",
    47: "https://pmaymis.gov.in/",
    48: "https://pmayg.nic.in/",
    49: "https://pmaymis.gov.in/",
    50: "https://gujarathousingboard.gujarat.gov.in/",
    51: "https://mohua.gov.in/",
    52: "https://arhc.mohua.gov.in/",
    53: "https://pmayg.nic.in/",
    54: "https://pmaymis.gov.in/",
    55: "https://nrlm.gov.in/",
    56: "https://gujarathousingboard.gujarat.gov.in/",
    57: "https://nulm.gov.in/",
    58: "https://pmaymis.gov.in/",
    59: "https://www.pmuy.gov.in/",
    60: "https://wcd.nic.in/schemes/mahila-shakti-kendra-msk",
    61: "https://wcd.nic.in/schemes/one-stop-centre-scheme-1",
    62: "https://wcd.nic.in/schemes/working-women-hostel",
    63: "http://mahilaehaat-rmk.gov.in/",
    64: "https://icds-wcd.nic.in/",
    65: "https://wcd.nic.in/schemes/nirbhaya-fund",
    66: "https://wcd.gujarat.gov.in/",
    67: "https://wcd.nic.in/",
    68: "https://wcd.gujarat.gov.in/",
    69: "https://wcd.nic.in/schemes/swadhar-greh",
    70: "https://www.licindia.in/Products/Pension-Plans/Pradhan-Mantri-Vaya-Vandana-Yojana",
    71: "https://nsap.nic.in/",
    72: "https://npscra.nsdl.co.in/scheme-details.php",
    73: "https://socialjustice.gov.in/",
    74: "https://nsap.nic.in/",
    75: "https://disabilityaffairs.gov.in/content/page/adip.php",
    76: "https://disabilityaffairs.gov.in/content/page/ddrs.php",
    77: "https://www.nhfdc.nic.in/",
    78: "https://sugamyabharatapp.in/",
    79: "https://sje.gujarat.gov.in/",
    80: "https://thenationaltrust.gov.in/content/scheme/niramaya.php",
    81: "https://www.indiapost.gov.in/Financial/pages/content/post-office-saving-schemes.aspx",
    82: "https://www.licindia.in/",
    83: "https://pmjdy.gov.in/",
    84: "https://www.jansuraksha.gov.in/",
    85: "https://www.jansuraksha.gov.in/",
    86: "https://www.licindia.in/",
    87: "https://www.rbi.org.in/",
    88: "https://npscra.nsdl.co.in/",
    89: "https://www.standupmitra.in/",
    90: "https://sje.gujarat.gov.in/",
    91: "https://www.cgtmse.in/",
    92: "https://msme.gov.in/",
    93: "https://pmvishwakarma.gov.in/",
    94: "https://pmsvanidhi.mohua.gov.in/",
    95: "https://nfsa.gov.in/",
    96: "https://www.pmuy.gov.in/",
    97: "https://dilrmp.gov.in/",
    98: "https://ikhedut.gujarat.gov.in/",
    99: "https://www.pmgdisha.in/",
    100: "https://wcd.gujarat.gov.in/",
}
DEFAULT_URL = "https://www.myscheme.gov.in/"  # govt's own scheme-discovery portal, used as safe fallback

for s in schemes:
    s["official_url"] = OFFICIAL_URLS.get(s["id"], DEFAULT_URL)

with open("schemes.json", "w", encoding="utf-8") as f:
    json.dump(schemes, f, indent=2, ensure_ascii=False)

print(f"Generated {len(schemes)} schemes -> schemes.json")
