"""Predefined stock mappings for Indian markets."""

STOCK_DATABASE = {
    # Banking Sector
    "HDFCBANK": {"name": "HDFC Bank", "sector": "Banking", "industry": "Private Banks"},
    "ICICIBANK": {"name": "ICICI Bank", "sector": "Banking", "industry": "Private Banks"},
    "SBIN": {"name": "State Bank of India", "sector": "Banking", "industry": "Public Banks"},
    "AXISBANK": {"name": "Axis Bank", "sector": "Banking", "industry": "Private Banks"},
    "KOTAKBANK": {"name": "Kotak Mahindra Bank", "sector": "Banking", "industry": "Private Banks"},
    "INDUSINDBK": {"name": "IndusInd Bank", "sector": "Banking", "industry": "Private Banks"},
    "BANKBARODA": {"name": "Bank of Baroda", "sector": "Banking", "industry": "Public Banks"},
    "PNB": {"name": "Punjab National Bank", "sector": "Banking", "industry": "Public Banks"},
    
    # IT Sector
    "TCS": {"name": "Tata Consultancy Services", "sector": "IT", "industry": "IT Services"},
    "INFY": {"name": "Infosys", "sector": "IT", "industry": "IT Services"},
    "WIPRO": {"name": "Wipro", "sector": "IT", "industry": "IT Services"},
    "HCLTECH": {"name": "HCL Technologies", "sector": "IT", "industry": "IT Services"},
    "TECHM": {"name": "Tech Mahindra", "sector": "IT", "industry": "IT Services"},
    "LTIM": {"name": "LTIMindtree", "sector": "IT", "industry": "IT Services"},
    
    # Energy & Oil
    "RELIANCE": {"name": "Reliance Industries", "sector": "Energy", "industry": "Oil & Gas"},
    "ONGC": {"name": "Oil and Natural Gas Corporation", "sector": "Energy", "industry": "Oil & Gas"},
    "IOC": {"name": "Indian Oil Corporation", "sector": "Energy", "industry": "Oil & Gas"},
    "BPCL": {"name": "Bharat Petroleum", "sector": "Energy", "industry": "Oil & Gas"},
    "HINDPETRO": {"name": "Hindustan Petroleum", "sector": "Energy", "industry": "Oil & Gas"},
    "GAIL": {"name": "GAIL India", "sector": "Energy", "industry": "Oil & Gas"},
    
    # Auto Sector
    "TATAMOTORS": {"name": "Tata Motors", "sector": "Auto", "industry": "Automobile"},
    "MARUTI": {"name": "Maruti Suzuki India", "sector": "Auto", "industry": "Automobile"},
    "M&M": {"name": "Mahindra & Mahindra", "sector": "Auto", "industry": "Automobile"},
    "BAJAJ-AUTO": {"name": "Bajaj Auto", "sector": "Auto", "industry": "Two Wheelers"},
    "HEROMOTOCO": {"name": "Hero MotoCorp", "sector": "Auto", "industry": "Two Wheelers"},
    "EICHERMOT": {"name": "Eicher Motors", "sector": "Auto", "industry": "Commercial Vehicles"},
    
    # Pharma Sector
    "SUNPHARMA": {"name": "Sun Pharmaceutical", "sector": "Pharma", "industry": "Pharmaceuticals"},
    "DRREDDY": {"name": "Dr. Reddy's Laboratories", "sector": "Pharma", "industry": "Pharmaceuticals"},
    "CIPLA": {"name": "Cipla", "sector": "Pharma", "industry": "Pharmaceuticals"},
    "DIVISLAB": {"name": "Divi's Laboratories", "sector": "Pharma", "industry": "Pharmaceuticals"},
    "APOLLOHOSP": {"name": "Apollo Hospitals", "sector": "Pharma", "industry": "Healthcare"},
    
    # Metals & Mining
    "TATASTEEL": {"name": "Tata Steel", "sector": "Metals", "industry": "Steel"},
    "JSWSTEEL": {"name": "JSW Steel", "sector": "Metals", "industry": "Steel"},
    "HINDALCO": {"name": "Hindalco Industries", "sector": "Metals", "industry": "Aluminium"},
    "VEDL": {"name": "Vedanta", "sector": "Metals", "industry": "Mining"},
    "SAIL": {"name": "Steel Authority of India", "sector": "Metals", "industry": "Steel"},
    "COALINDIA": {"name": "Coal India", "sector": "Metals", "industry": "Mining"},
    
    # Infrastructure
    "LT": {"name": "Larsen & Toubro", "sector": "Infrastructure", "industry": "Construction"},
    "ADANIPORTS": {"name": "Adani Ports", "sector": "Infrastructure", "industry": "Ports"},
    "ADANIENT": {"name": "Adani Enterprises", "sector": "Infrastructure", "industry": "Diversified"},
    "IRBINVIT": {"name": "IRB Infrastructure", "sector": "Infrastructure", "industry": "Roads"},
    
    # FMCG
    "HINDUNILVR": {"name": "Hindustan Unilever", "sector": "FMCG", "industry": "Consumer Goods"},
    "ITC": {"name": "ITC Limited", "sector": "FMCG", "industry": "Diversified"},
    "NESTLEIND": {"name": "Nestle India", "sector": "FMCG", "industry": "Food Products"},
    "BRITANNIA": {"name": "Britannia Industries", "sector": "FMCG", "industry": "Food Products"},
    "DABUR": {"name": "Dabur India", "sector": "FMCG", "industry": "Consumer Goods"},
    
    # Telecom
    "BHARTIARTL": {"name": "Bharti Airtel", "sector": "Telecom", "industry": "Telecom Services"},
    "IDEA": {"name": "Vodafone Idea", "sector": "Telecom", "industry": "Telecom Services"},
    
    # Real Estate
    "DLF": {"name": "DLF Limited", "sector": "Real Estate", "industry": "Realty"},
    "GODREJPROP": {"name": "Godrej Properties", "sector": "Real Estate", "industry": "Realty"},
    "PRESTIGE": {"name": "Prestige Estates", "sector": "Real Estate", "industry": "Realty"},
    
    # Cement
    "ULTRACEMCO": {"name": "UltraTech Cement", "sector": "Cement", "industry": "Cement"},
    "AMBUJACEM": {"name": "Ambuja Cements", "sector": "Cement", "industry": "Cement"},
    "SHREECEM": {"name": "Shree Cement", "sector": "Cement", "industry": "Cement"},
    
    # Power & Utilities
    "NTPC": {"name": "NTPC Limited", "sector": "Power", "industry": "Power Generation"},
    "POWERGRID": {"name": "Power Grid Corporation", "sector": "Power", "industry": "Power Transmission"},
    "TATAPOWER": {"name": "Tata Power", "sector": "Power", "industry": "Power Generation"},
    "ADANIGREEN": {"name": "Adani Green Energy", "sector": "Power", "industry": "Renewable Energy"},
    
    # Insurance
    "HDFCLIFE": {"name": "HDFC Life Insurance", "sector": "Insurance", "industry": "Life Insurance"},
    "SBILIFE": {"name": "SBI Life Insurance", "sector": "Insurance", "industry": "Life Insurance"},
    "ICICIPRULI": {"name": "ICICI Prudential Life", "sector": "Insurance", "industry": "Life Insurance"},
    
    # NBFC
    "BAJFINANCE": {"name": "Bajaj Finance", "sector": "NBFC", "industry": "Consumer Finance"},
    "BAJAJFINSV": {"name": "Bajaj Finserv", "sector": "NBFC", "industry": "Financial Services"},
    "CHOLAFIN": {"name": "Cholamandalam Finance", "sector": "NBFC", "industry": "Vehicle Finance"},
    "SHRIRAMFIN": {"name": "Shriram Finance", "sector": "NBFC", "industry": "Vehicle Finance"},
    
    # Aviation
    "INDIGO": {"name": "InterGlobe Aviation", "sector": "Aviation", "industry": "Airlines"},
    "SPICEJET": {"name": "SpiceJet", "sector": "Aviation", "industry": "Airlines"},
    
    # Consumer Tech
    "ZOMATO": {"name": "Zomato", "sector": "Consumer Tech", "industry": "Food Delivery"},
    "PAYTM": {"name": "One 97 Communications", "sector": "Consumer Tech", "industry": "Fintech"},
    
    # Chemicals
    "SRF": {"name": "SRF Limited", "sector": "Chemicals", "industry": "Specialty Chemicals"},
    "AARTIIND": {"name": "Aarti Industries", "sector": "Chemicals", "industry": "Specialty Chemicals"},
    "PIIND": {"name": "PI Industries", "sector": "Chemicals", "industry": "Agrochemicals"},
}

# Sector to stocks mapping
SECTOR_STOCKS = {}
for symbol, info in STOCK_DATABASE.items():
    sector = info["sector"]
    if sector not in SECTOR_STOCKS:
        SECTOR_STOCKS[sector] = []
    SECTOR_STOCKS[sector].append(symbol)

# Company name variations for entity matching
COMPANY_ALIASES = {
    "HDFC Bank": "HDFCBANK",
    "HDFC": "HDFCBANK",
    "ICICI Bank": "ICICIBANK",
    "ICICI": "ICICIBANK",
    "State Bank of India": "SBIN",
    "SBI": "SBIN",
    "Axis Bank": "AXISBANK",
    "TCS": "TCS",
    "Tata Consultancy Services": "TCS",
    "Tata Consultancy": "TCS",
    "Infosys": "INFY",
    "Wipro": "WIPRO",
    "Reliance Industries": "RELIANCE",
    "Reliance": "RELIANCE",
    "RIL": "RELIANCE",
    "ONGC": "ONGC",
    "Oil and Natural Gas Corporation": "ONGC",
    "Tata Motors": "TATAMOTORS",
    "Maruti Suzuki": "MARUTI",
    "Maruti": "MARUTI",
    "Sun Pharma": "SUNPHARMA",
    "Sun Pharmaceutical": "SUNPHARMA",
    "Dr. Reddy's": "DRREDDY",
    "Dr Reddy's": "DRREDDY",
    "Dr. Reddy's Laboratories": "DRREDDY",
    "Tata Steel": "TATASTEEL",
    "JSW Steel": "JSWSTEEL",
    "L&T": "LT",
    "Larsen & Toubro": "LT",
    "Adani Ports": "ADANIPORTS",
    "Hindustan Unilever": "HINDUNILVR",
    "HUL": "HINDUNILVR",
    "ITC": "ITC",
    "Bharti Airtel": "BHARTIARTL",
    "Airtel": "BHARTIARTL",
    "Vodafone Idea": "IDEA",
    "VI": "IDEA",
    "DLF": "DLF",
    "UltraTech Cement": "ULTRACEMCO",
    "UltraTech": "ULTRACEMCO",
    "NTPC": "NTPC",
    "Tata Power": "TATAPOWER",
    "HDFC Life": "HDFCLIFE",
    "Bajaj Finance": "BAJFINANCE",
    "IndiGo": "INDIGO",
    "Zomato": "ZOMATO",
    "Blinkit": "ZOMATO",
    "Hindalco": "HINDALCO",
    "Vedanta": "VEDL",
    "SAIL": "SAIL",
    "Cipla": "CIPLA",
    "Godrej Properties": "GODREJPROP",
    "Prestige Estates": "PRESTIGE",
    "Ambuja Cements": "AMBUJACEM",
    "Shree Cement": "SHREECEM",
    "SBI Life": "SBILIFE",
    "ICICI Prudential": "ICICIPRULI",
    "Cholamandalam": "CHOLAFIN",
    "Shriram Finance": "SHRIRAMFIN",
    "SpiceJet": "SPICEJET",
    "Air India": "INDIGO",  # Simplified mapping
    "SRF": "SRF",
    "Aarti Industries": "AARTIIND",
    "PI Industries": "PIIND",
    "Nestle India": "NESTLEIND",
    "Nestle": "NESTLEIND",
    "Kesoram": "ULTRACEMCO",  # Maps to acquirer
}

# Regulator mappings
REGULATORS = {
    "RBI": {"name": "Reserve Bank of India", "impacts": ["Banking", "NBFC", "Insurance"]},
    "Reserve Bank of India": {"name": "Reserve Bank of India", "impacts": ["Banking", "NBFC", "Insurance"]},
    "Reserve Bank": {"name": "Reserve Bank of India", "impacts": ["Banking", "NBFC", "Insurance"]},
    "Central Bank": {"name": "Reserve Bank of India", "impacts": ["Banking", "NBFC", "Insurance"]},
    "SEBI": {"name": "Securities and Exchange Board of India", "impacts": ["All"]},
    "Securities and Exchange Board": {"name": "Securities and Exchange Board of India", "impacts": ["All"]},
    "IRDAI": {"name": "Insurance Regulatory and Development Authority", "impacts": ["Insurance"]},
    "PFRDA": {"name": "Pension Fund Regulatory", "impacts": ["Insurance", "NBFC"]},
    "MCA": {"name": "Ministry of Corporate Affairs", "impacts": ["All"]},
    "FDA": {"name": "US Food and Drug Administration", "impacts": ["Pharma"]},
    "US FDA": {"name": "US Food and Drug Administration", "impacts": ["Pharma"]},
}

# Sector keywords for classification
SECTOR_KEYWORDS = {
    "Banking": ["bank", "banking", "loan", "credit", "deposit", "npa", "interest rate", "repo rate", "lending"],
    "IT": ["software", "it services", "digital", "cloud", "ai", "technology", "tech"],
    "Energy": ["oil", "gas", "petroleum", "crude", "refinery", "fuel", "energy"],
    "Auto": ["automobile", "car", "vehicle", "ev", "electric vehicle", "auto", "two-wheeler", "motorcycle"],
    "Pharma": ["pharma", "drug", "medicine", "fda", "healthcare", "hospital", "generic"],
    "Metals": ["steel", "metal", "aluminium", "mining", "iron", "copper", "zinc"],
    "Infrastructure": ["infrastructure", "construction", "port", "road", "highway", "railway"],
    "FMCG": ["fmcg", "consumer goods", "food", "beverage", "retail"],
    "Telecom": ["telecom", "5g", "spectrum", "mobile", "cellular", "broadband"],
    "Real Estate": ["real estate", "property", "housing", "residential", "commercial property"],
    "Cement": ["cement", "construction material"],
    "Power": ["power", "electricity", "solar", "renewable", "wind", "generation"],
    "Insurance": ["insurance", "premium", "life insurance", "health insurance"],
    "NBFC": ["nbfc", "non-banking", "finance company", "consumer finance"],
    "Aviation": ["aviation", "airline", "aircraft", "flight", "airport"],
    "Chemicals": ["chemical", "specialty chemical", "agrochemical"],
}
