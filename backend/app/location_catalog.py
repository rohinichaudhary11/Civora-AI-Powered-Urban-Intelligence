"""India state/UT and major-city catalog used by the public location filters."""

LOCATION_CATALOG: dict[str, list[str]] = {
    "Andaman and Nicobar Islands": ["Port Blair", "Diglipur"],
    "Andhra Pradesh": ["Visakhapatnam", "Vijayawada", "Tirupati", "Guntur", "Nellore"],
    "Arunachal Pradesh": ["Itanagar", "Tawang", "Pasighat", "Naharlagun"],
    "Assam": ["Guwahati", "Dibrugarh", "Jorhat", "Silchar", "Tezpur"],
    "Bihar": ["Patna", "Gaya", "Muzaffarpur", "Bhagalpur", "Darbhanga"],
    "Chandigarh": ["Chandigarh"],
    "Chhattisgarh": ["Raipur", "Bhilai", "Bilaspur", "Korba", "Durg"],
    "Dadra and Nagar Haveli and Daman and Diu": ["Daman", "Diu", "Silvassa"],
    "Delhi": ["New Delhi", "Delhi"],
    "Goa": ["Panaji", "Vasco da Gama", "Margao", "Mapusa"],
    "Gujarat": ["Ahmedabad", "Surat", "Vadodara", "Rajkot", "Gandhinagar", "Bhavnagar"],
    "Haryana": ["Gurugram", "Faridabad", "Panipat", "Hisar", "Ambala", "Karnal"],
    "Himachal Pradesh": ["Shimla", "Dharamshala", "Manali", "Solan", "Mandi"],
    "Jammu and Kashmir": ["Srinagar", "Jammu", "Anantnag", "Baramulla", "Kathua"],
    "Jharkhand": ["Ranchi", "Jamshedpur", "Dhanbad", "Bokaro", "Deoghar"],
    "Karnataka": ["Bengaluru", "Mysuru", "Mangaluru", "Hubballi", "Belagavi", "Kalaburagi"],
    "Kerala": ["Kochi", "Thiruvananthapuram", "Kozhikode", "Thrissur", "Kollam", "Kannur"],
    "Ladakh": ["Leh", "Kargil"],
    "Lakshadweep": ["Kavaratti", "Agatti", "Andrott"],
    "Madhya Pradesh": ["Bhopal", "Indore", "Jabalpur", "Gwalior", "Ujjain", "Sagar"],
    "Maharashtra": ["Mumbai", "Pune", "Nagpur", "Nashik", "Aurangabad", "Thane", "Kolhapur"],
    "Manipur": ["Imphal", "Thoubal", "Churachandpur", "Ukhrul"],
    "Meghalaya": ["Shillong", "Tura", "Jowai", "Nongpoh"],
    "Mizoram": ["Aizawl", "Lunglei", "Champhai", "Kolasib"],
    "Nagaland": ["Kohima", "Dimapur", "Mokokchung", "Tuensang"],
    "Odisha": ["Bhubaneswar", "Cuttack", "Rourkela", "Berhampur", "Sambalpur", "Puri"],
    "Puducherry": ["Puducherry", "Karaikal", "Mahe", "Yanam"],
    "Punjab": ["Amritsar", "Ludhiana", "Jalandhar", "Patiala", "Bathinda", "Mohali"],
    "Rajasthan": ["Jaipur", "Jodhpur", "Udaipur", "Kota", "Ajmer", "Bikaner"],
    "Sikkim": ["Gangtok", "Namchi", "Gyalshing", "Mangan"],
    "Tamil Nadu": ["Chennai", "Coimbatore", "Madurai", "Tiruchirappalli", "Salem", "Tirunelveli", "Vellore"],
    "Telangana": ["Hyderabad", "Warangal", "Nizamabad", "Karimnagar", "Khammam"],
    "Tripura": ["Agartala", "Udaipur", "Dharmanagar", "Kailashahar"],
    "Uttar Pradesh": ["Lucknow", "Meerut", "Kanpur", "Agra", "Varanasi", "Prayagraj", "Ghaziabad", "Noida", "Gorakhpur"],
    "Uttarakhand": ["Dehradun", "Haridwar", "Rishikesh", "Haldwani", "Nainital", "Roorkee"],
    "West Bengal": ["Kolkata", "Howrah", "Durgapur", "Siliguri", "Asansol", "Kharagpur"],
}

STATE_CENTERS: dict[str, tuple[float, float]] = {
    "Andaman and Nicobar Islands": (11.6234, 92.7265), "Andhra Pradesh": (16.5062, 80.6480), "Arunachal Pradesh": (27.0844, 93.6053),
    "Assam": (26.1445, 91.7362), "Bihar": (25.5941, 85.1376), "Chandigarh": (30.7333, 76.7794), "Chhattisgarh": (21.2514, 81.6296),
    "Dadra and Nagar Haveli and Daman and Diu": (20.3974, 72.8328), "Delhi": (28.6139, 77.2090), "Goa": (15.4909, 73.8278),
    "Gujarat": (23.0225, 72.5714), "Haryana": (29.0588, 76.0856), "Himachal Pradesh": (31.1048, 77.1734), "Jammu and Kashmir": (34.0837, 74.7973),
    "Jharkhand": (23.3441, 85.3096), "Karnataka": (12.9716, 77.5946), "Kerala": (9.9312, 76.2673), "Ladakh": (34.1526, 77.5771),
    "Lakshadweep": (10.5667, 72.6417), "Madhya Pradesh": (23.2599, 77.4126), "Maharashtra": (19.0760, 72.8777), "Manipur": (24.8170, 93.9368),
    "Meghalaya": (25.5788, 91.8933), "Mizoram": (23.7271, 92.7176), "Nagaland": (25.6751, 94.1086), "Odisha": (20.2961, 85.8245),
    "Puducherry": (11.9416, 79.8083), "Punjab": (30.9010, 75.8573), "Rajasthan": (26.9124, 75.7873), "Sikkim": (27.3389, 88.6065),
    "Tamil Nadu": (13.0827, 80.2707), "Telangana": (17.3850, 78.4867), "Tripura": (23.8315, 91.2868), "Uttar Pradesh": (26.8467, 80.9462),
    "Uttarakhand": (30.3165, 78.0322), "West Bengal": (22.5726, 88.3639),
}

def build_city_catalog() -> list[tuple[str, str, str, float, float, str]]:
    catalog = []
    for state, cities in LOCATION_CATALOG.items():
        latitude, longitude = STATE_CENTERS[state]
        for index, city in enumerate(cities):
            # Synthetic coordinates keep demo markers distributed without claiming live city data.
            offset = (index - (len(cities) - 1) / 2) * 0.045
            pincode = str(100000 + len(catalog)).zfill(6)
            catalog.append((state, city, city, round(latitude + offset, 4), round(longitude + offset, 4), pincode))
    return catalog
