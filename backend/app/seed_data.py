from sqlalchemy.orm import Session

from app.auth import hash_password
from app.models import Attraction, Destination, Hotel, Restaurant, User, UserPreference


DESTINATIONS_SEED = [
    {
        "slug": "chikkamagaluru",
        "name": "Chikkamagaluru",
        "state": "Karnataka",
        "country": "India",
        "region_scope": "karnataka",
        "location_label": "Chikkamagaluru District, Western Ghats",
        "category": "Mountains",
        "tags": ["Mountains", "Waterfalls", "Adventure", "Wildlife"],
        "short_description": "Misty coffee estates, Karnataka's highest peak Mullayanagiri, and emerald Western Ghats valleys.",
        "overview": (
            "Known as the Coffee Land of Karnataka, Chikkamagaluru sits in the Baba Budangiri range of the Western Ghats. "
            "It offers cool mountain weather, heritage coffee plantations, cloud-kissed trekking peaks, and roaring monsoon waterfalls."
        ),
        "history": (
            "According to regional history, 17th-century Sufi saint Baba Budan brought seven coffee beans from Mocha (Yemen) "
            "and planted them in the Chandradrona hills, establishing India's first coffee cultivation."
        ),
        "best_time_to_visit": "September to March",
        "estimated_budget_inr": 7500,
        "ideal_days": 3,
        "latitude": 13.3161,
        "longitude": 75.7720,
        "image_url": "https://images.unsplash.com/photo-1596895111956-bf1cf0599ce5?auto=format&fit=crop&w=1200&q=80",
        "gallery_urls": [
            "https://images.unsplash.com/photo-1596895111956-bf1cf0599ce5?auto=format&fit=crop&w=1200&q=80",
            "https://images.unsplash.com/photo-1501785888041-af3ef285b470?auto=format&fit=crop&w=1200&q=80"
        ],
        "rating": 4.8,
        "attractions": [
            {
                "name": "Mullayanagiri Peak",
                "category": "Mountains",
                "description": "Highest peak in Karnataka (1,930 m) featuring panoramic ridge trails and a hilltop Shiva shrine.",
                "visit_duration_hours": 3.0,
                "entry_fee_inr": 0,
                "best_time_of_day": "Early Morning",
                "latitude": 13.3909,
                "longitude": 75.7214,
                "timings": "06:00 AM - 06:00 PM",
                "tips": "Carry a windbreaker; morning mist clears around 8 AM."
            },
            {
                "name": "Hebbe Falls",
                "category": "Waterfalls",
                "description": "Two-tiered 168-metre waterfall inside the Bhadra forest reserve reached via coffee estates and 4x4 jeep tracks.",
                "visit_duration_hours": 3.5,
                "entry_fee_inr": 400,
                "best_time_of_day": "Morning",
                "latitude": 13.5419,
                "longitude": 75.7254,
                "timings": "07:30 AM - 04:30 PM",
                "tips": "Authorized forest jeeps operate from Kemmannugundi road."
            },
            {
                "name": "Baba Budangiri (Datta Peetha)",
                "category": "Mountains",
                "description": "Sacred mountain range with dramatic shola grasslands, caves, and views over the Western Ghats.",
                "visit_duration_hours": 2.5,
                "entry_fee_inr": 0,
                "best_time_of_day": "Morning",
                "latitude": 13.4357,
                "longitude": 75.7745,
                "timings": "06:00 AM - 05:30 PM",
                "tips": "Combine with nearby Manikyadhara Falls."
            },
            {
                "name": "Bhadra Wildlife Sanctuary (Muthodi)",
                "category": "Wildlife",
                "description": "Project Tiger reserve rich in Malabar giant squirrels, gaur, elephants, and hornbills.",
                "visit_duration_hours": 3.0,
                "entry_fee_inr": 350,
                "best_time_of_day": "Early Morning",
                "latitude": 13.5750,
                "longitude": 75.6317,
                "timings": "06:30 AM - 09:30 AM, 03:30 PM - 06:00 PM",
                "tips": "Book forest safari slots at the Muthodi gate in advance."
            }
        ],
        "hotels": [
            {
                "name": "Zostel / Coffee Estate Homestay Reference",
                "tier": "budget",
                "approx_price_per_night_inr": 1400,
                "rating": 4.4,
                "amenities": ["Wi-Fi", "Estate Walk", "Home-cooked Malnad Breakfast"],
                "address": "KM Road, Chikkamagaluru",
                "latitude": 13.3240,
                "longitude": 75.7640,
                "note": "Reference budget stay estimate; verify live availability and tariffs directly."
            },
            {
                "name": "Serai & Boutique Plantation Villa Reference",
                "tier": "mid",
                "approx_price_per_night_inr": 3800,
                "rating": 4.7,
                "amenities": ["Coffee Plantation Trail", "Pool", "Parking", "Restaurant"],
                "address": "Mugthihalli Post, Chikkamagaluru",
                "latitude": 13.3465,
                "longitude": 75.7520,
                "note": "Reference mid-range plantation resort estimate; verify live rates before booking."
            }
        ],
        "restaurants": [
            {
                "name": "Town Canteen",
                "cuisine": "South Indian & Malnad",
                "price_range": "Budget",
                "avg_cost_for_two_inr": 350,
                "specialty_dish": "Benne Masala Dosa & Filter Coffee",
                "rating": 4.6,
                "address": "MG Road, Chikkamagaluru",
                "latitude": 13.3182,
                "longitude": 75.7751
            },
            {
                "name": "Siri Cafe & Coffee Barn",
                "cuisine": "Malnad & Continental",
                "price_range": "Moderate",
                "avg_cost_for_two_inr": 700,
                "specialty_dish": "Akki Roti & Estate Arabica",
                "rating": 4.5,
                "address": "Belur-Chikkamagaluru Highway",
                "latitude": 13.2850,
                "longitude": 75.7920
            }
        ]
    },
    {
        "slug": "coorg",
        "name": "Coorg",
        "state": "Karnataka",
        "country": "India",
        "region_scope": "karnataka",
        "location_label": "Kodagu District, Western Ghats",
        "category": "Mountains",
        "tags": ["Mountains", "Waterfalls", "Adventure", "Wildlife"],
        "short_description": "Rolling spice and coffee hills, Kodava heritage, misty viewpoints, and lush river valleys.",
        "overview": (
            "Often called the Scotland of India, Coorg (Kodagu) is famous for terraced coffee estates, pepper vines, "
            "river rafting on the Barapole, Abbey Falls, and the sacred origin of the Kaveri river at Talacauvery."
        ),
        "history": (
            "Kodagu has a distinct martial and cultural heritage shaped by the Haleri kings of Madikeri (1600–1834) "
            "and the indigenous Kodava community known for hospitality, Pandi curry, and Puthari harvest traditions."
        ),
        "best_time_to_visit": "October to April",
        "estimated_budget_inr": 9000,
        "ideal_days": 3,
        "latitude": 12.4244,
        "longitude": 75.7382,
        "image_url": "https://images.unsplash.com/photo-1582510003544-4d00b7f74220?auto=format&fit=crop&w=1200&q=80",
        "gallery_urls": [
            "https://images.unsplash.com/photo-1582510003544-4d00b7f74220?auto=format&fit=crop&w=1200&q=80",
            "https://images.unsplash.com/photo-1464822759023-fed622ff2c3b?auto=format&fit=crop&w=1200&q=80"
        ],
        "rating": 4.8,
        "attractions": [
            {
                "name": "Abbey Falls",
                "category": "Waterfalls",
                "description": "Scenic 70-foot waterfall framed by cardamom and coffee plantations near Madikeri.",
                "visit_duration_hours": 1.5,
                "entry_fee_inr": 30,
                "best_time_of_day": "Morning",
                "latitude": 12.4586,
                "longitude": 75.7165,
                "timings": "09:00 AM - 05:00 PM",
                "tips": "Walk carefully on the hanging bridge during monsoon."
            },
            {
                "name": "Raja's Seat",
                "category": "Mountains",
                "description": "Historic sunset garden overlooking deep green valleys where Kodagu kings watched the dusk.",
                "visit_duration_hours": 1.5,
                "entry_fee_inr": 20,
                "best_time_of_day": "Sunset",
                "latitude": 12.4150,
                "longitude": 75.7367,
                "timings": "05:30 AM - 08:00 PM",
                "tips": "Arrive 45 minutes before sunset for unobstructed views."
            },
            {
                "name": "Dubare Elephant Camp",
                "category": "Wildlife",
                "description": "Forest river camp along the Kaveri offering ethical elephant observation and coracle rides.",
                "visit_duration_hours": 2.5,
                "entry_fee_inr": 100,
                "best_time_of_day": "Morning",
                "latitude": 12.3716,
                "longitude": 75.9022,
                "timings": "09:00 AM - 11:00 AM, 04:30 PM - 05:30 PM",
                "tips": "Morning session gives the best riverfront experience."
            },
            {
                "name": "Mandalpatti Viewpoint",
                "category": "Adventure",
                "description": "High-altitude 4x4 ridge trail opening to sweeping Pushpagiri forest panoramas.",
                "visit_duration_hours": 3.0,
                "entry_fee_inr": 50,
                "best_time_of_day": "Early Morning",
                "latitude": 12.5480,
                "longitude": 75.7024,
                "timings": "06:00 AM - 06:00 PM",
                "tips": "Hire a local 4WD jeep from Madikeri for the steep last 4 km."
            }
        ],
        "hotels": [
            {
                "name": "Madikeri Hilltop Homestay Reference",
                "tier": "budget",
                "approx_price_per_night_inr": 1600,
                "rating": 4.5,
                "amenities": ["Valley View", "Breakfast", "Parking"],
                "address": "Stuart Hill, Madikeri",
                "latitude": 12.4210,
                "longitude": 75.7412,
                "note": "Reference homestay estimate; verify live availability before booking."
            },
            {
                "name": "Kushalnagar Riverside Retreat Reference",
                "tier": "mid",
                "approx_price_per_night_inr": 4200,
                "rating": 4.7,
                "amenities": ["Spa", "Coffee Tasting", "Restaurant", "Wi-Fi"],
                "address": "Suntikoppa-Madikeri Road",
                "latitude": 12.4450,
                "longitude": 75.8150,
                "note": "Reference mid-range resort estimate; confirm live pricing."
            }
        ],
        "restaurants": [
            {
                "name": "Coorg Cuisine",
                "cuisine": "Authentic Kodava",
                "price_range": "Moderate",
                "avg_cost_for_two_inr": 800,
                "specialty_dish": "Kadambuttu, Pandi Curry & Bamboo Shoot Curry",
                "rating": 4.6,
                "address": "Main Road, Madikeri",
                "latitude": 12.4235,
                "longitude": 75.7389
            },
            {
                "name": "Raintree Restaurant",
                "cuisine": "Kodava & South Indian",
                "price_range": "Moderate",
                "avg_cost_for_two_inr": 750,
                "specialty_dish": "Noolputtu & Pepper Chicken",
                "rating": 4.5,
                "address": "Near Raja's Seat Road, Madikeri",
                "latitude": 12.4180,
                "longitude": 75.7370
            }
        ]
    },
    {
        "slug": "hampi",
        "name": "Hampi",
        "state": "Karnataka",
        "country": "India",
        "region_scope": "karnataka",
        "location_label": "Vijayanagara District, Central Karnataka",
        "category": "Historical places",
        "tags": ["Historical places", "Religious tourism", "Adventure"],
        "short_description": "UNESCO World Heritage ruined capital of the Vijayanagara Empire amid surreal granite boulders.",
        "overview": (
            "Set along the Tungabhadra River, Hampi is an open-air archaeological marvel spanning over 4,100 hectares "
            "of monolithic temples, royal enclosures, stone chariots, and sunset boulder ridges."
        ),
        "history": (
            "Founded in 1336 CE by Harihara I and Bukka Raya I, Hampi served as the prosperous capital of the Vijayanagara Empire. "
            "At its 16th-century zenith under Krishnadevaraya, it was one of the world's largest trading cities before the 1565 Battle of Talikota."
        ),
        "best_time_to_visit": "October to February",
        "estimated_budget_inr": 6500,
        "ideal_days": 3,
        "latitude": 15.3350,
        "longitude": 76.4600,
        "image_url": "https://images.unsplash.com/photo-1600100397608-f010f423b971?auto=format&fit=crop&w=1200&q=80",
        "gallery_urls": [
            "https://images.unsplash.com/photo-1600100397608-f010f423b971?auto=format&fit=crop&w=1200&q=80",
            "https://images.unsplash.com/photo-1590050752117-238cb0fb12b1?auto=format&fit=crop&w=1200&q=80"
        ],
        "rating": 4.9,
        "attractions": [
            {
                "name": "Vijaya Vittala Temple & Stone Chariot",
                "category": "Historical places",
                "description": "15th-century architectural masterpiece famed for its carved stone chariot and musical granite pillars.",
                "visit_duration_hours": 2.5,
                "entry_fee_inr": 40,
                "best_time_of_day": "Morning",
                "latitude": 15.3422,
                "longitude": 76.4754,
                "timings": "08:30 AM - 05:30 PM",
                "tips": "Battery buggies run from the parking zone to the temple gate."
            },
            {
                "name": "Virupaksha Temple",
                "category": "Religious tourism",
                "description": "Continuously active 7th-century Shiva temple crowned by a 50-metre Raya Gopuram.",
                "visit_duration_hours": 1.5,
                "entry_fee_inr": 5,
                "best_time_of_day": "Morning",
                "latitude": 15.3350,
                "longitude": 76.4584,
                "timings": "06:00 AM - 08:30 PM",
                "tips": "Explore Hemakuta Hill right behind the temple at sunrise."
            },
            {
                "name": "Matanga Hill Sunrise Point",
                "category": "Adventure",
                "description": "Highest boulder vantage point in Hampi offering 360-degree views of the ruined city and river.",
                "visit_duration_hours": 2.0,
                "entry_fee_inr": 0,
                "best_time_of_day": "Sunrise",
                "latitude": 15.3315,
                "longitude": 76.4648,
                "timings": "Open 24 hours",
                "tips": "Carry a flashlight and sturdy shoes for the pre-dawn stone climb."
            },
            {
                "name": "Lotus Mahal & Elephant Stables",
                "category": "Historical places",
                "description": "Indo-Islamic royal pavilion inside the Zenana Enclosure alongside the domed elephant quarters.",
                "visit_duration_hours": 2.0,
                "entry_fee_inr": 40,
                "best_time_of_day": "Afternoon",
                "latitude": 15.3248,
                "longitude": 76.4706,
                "timings": "08:30 AM - 05:30 PM",
                "tips": "Same ASI ticket covers Vittala Temple and Lotus Mahal on the same day."
            }
        ],
        "hotels": [
            {
                "name": "Hampi Heritage Guesthouse Reference",
                "tier": "budget",
                "approx_price_per_night_inr": 1200,
                "rating": 4.3,
                "amenities": ["Bicycle Rental", "Wi-Fi", "Rooftop Cafe"],
                "address": "Hampi Bazaar / Sanapur Road",
                "latitude": 15.3368,
                "longitude": 76.4590,
                "note": "Reference guesthouse estimate; confirm live availability."
            },
            {
                "name": "Kamalapura Heritage Resort Reference",
                "tier": "mid",
                "approx_price_per_night_inr": 3600,
                "rating": 4.6,
                "amenities": ["Pool", "Guided Heritage Tours", "AC Rooms"],
                "address": "Kamalapura, Hampi",
                "latitude": 15.3080,
                "longitude": 76.4780,
                "note": "Reference mid-range resort estimate; confirm live rates."
            }
        ],
        "restaurants": [
            {
                "name": "Mango Tree Restaurant",
                "cuisine": "South Indian & Global",
                "price_range": "Budget",
                "avg_cost_for_two_inr": 550,
                "specialty_dish": "South Indian Thali & Banana Lassi",
                "rating": 4.5,
                "address": "Near Virupaksha Temple, Hampi",
                "latitude": 15.3342,
                "longitude": 76.4572
            }
        ]
    },
    {
        "slug": "gokarna",
        "name": "Gokarna",
        "state": "Karnataka",
        "country": "India",
        "region_scope": "karnataka",
        "location_label": "Uttara Kannada Coast",
        "category": "Beaches",
        "tags": ["Beaches", "Religious tourism", "Adventure"],
        "short_description": "Laid-back coastal temple town famed for Om Beach, scenic cliffside beach treks, and golden sunsets.",
        "overview": (
            "Gokarna blends ancient Shaivite pilgrimage heritage with unspoiled crescent beaches tucked between rocky headlands "
            "along the Arabian Sea. Famous for its iconic coastal trail linking Kudle, Om, Half Moon, and Paradise beaches."
        ),
        "history": (
            "Mentioned in Hindu Puranas as the site of the Atmalinga at the Mahabaleshwar Temple, Gokarna evolved from a quiet "
            "Vedic learning centre into Karnataka's favourite serene beach destination."
        ),
        "best_time_to_visit": "October to March",
        "estimated_budget_inr": 7000,
        "ideal_days": 3,
        "latitude": 14.5479,
        "longitude": 74.3188,
        "image_url": "https://images.unsplash.com/photo-1507525428034-b723cf961d3e?auto=format&fit=crop&w=1200&q=80",
        "gallery_urls": [
            "https://images.unsplash.com/photo-1507525428034-b723cf961d3e?auto=format&fit=crop&w=1200&q=80",
            "https://images.unsplash.com/photo-1519046904884-53103b34b206?auto=format&fit=crop&w=1200&q=80"
        ],
        "rating": 4.7,
        "attractions": [
            {
                "name": "Om Beach",
                "category": "Beaches",
                "description": "Iconic beach naturally curved like the sacred 'Om' symbol with gentle coves and cliff cafes.",
                "visit_duration_hours": 2.5,
                "entry_fee_inr": 0,
                "best_time_of_day": "Sunset",
                "latitude": 14.5193,
                "longitude": 74.3230,
                "timings": "Open 24 hours",
                "tips": "Ideal spot for kayaking or starting the Half Moon Beach trek."
            },
            {
                "name": "Kudle Beach",
                "category": "Beaches",
                "description": "Wide palm-fringed shoreline popular for yoga, sunset walks, and relaxed coastal cafes.",
                "visit_duration_hours": 2.0,
                "entry_fee_inr": 0,
                "best_time_of_day": "Evening",
                "latitude": 14.5284,
                "longitude": 74.3145,
                "timings": "Open 24 hours",
                "tips": "Short 15-minute hillside walk from the parking ridge."
            },
            {
                "name": "Mahabaleshwar Temple",
                "category": "Religious tourism",
                "description": "4th-century Dravidian granite temple housing the sacred Atmalinga.",
                "visit_duration_hours": 1.0,
                "entry_fee_inr": 0,
                "best_time_of_day": "Morning",
                "latitude": 14.5427,
                "longitude": 74.3168,
                "timings": "06:00 AM - 12:30 PM, 05:00 PM - 08:00 PM",
                "tips": "Follow traditional temple dress code inside the sanctum."
            },
            {
                "name": "Mirjan Fort",
                "category": "Historical places",
                "description": "16th-century laterite coastal fort covered in lush greenery, 22 km from Gokarna.",
                "visit_duration_hours": 1.5,
                "entry_fee_inr": 0,
                "best_time_of_day": "Morning",
                "latitude": 14.4876,
                "longitude": 74.4170,
                "timings": "08:00 AM - 06:00 PM",
                "tips": "Particularly dramatic right after monsoon."
            }
        ],
        "hotels": [
            {
                "name": "Kudle Cliff Beach Shack Reference",
                "tier": "budget",
                "approx_price_per_night_inr": 1300,
                "rating": 4.3,
                "amenities": ["Sea Breeze", "Cafe", "Wi-Fi"],
                "address": "Kudle Beach Road, Gokarna",
                "latitude": 14.5289,
                "longitude": 74.3160,
                "note": "Reference coastal stay estimate; confirm live availability."
            },
            {
                "name": "Om Beach Resort Reference",
                "tier": "mid",
                "approx_price_per_night_inr": 3500,
                "rating": 4.5,
                "amenities": ["AC Cottages", "Restaurant", "Beach Access"],
                "address": "Bungle Gudde, Gokarna",
                "latitude": 14.5220,
                "longitude": 74.3240,
                "note": "Reference mid-range property estimate; verify current rates."
            }
        ],
        "restaurants": [
            {
                "name": "Namaste Cafe",
                "cuisine": "Coastal Seafood & Continental",
                "price_range": "Moderate",
                "avg_cost_for_two_inr": 800,
                "specialty_dish": "Grilled Pomfret & Masala Chai",
                "rating": 4.4,
                "address": "Om Beach, Gokarna",
                "latitude": 14.5198,
                "longitude": 74.3228
            }
        ]
    },
    {
        "slug": "mysuru",
        "name": "Mysuru",
        "state": "Karnataka",
        "country": "India",
        "region_scope": "karnataka",
        "location_label": "Mysuru District, Southern Karnataka",
        "category": "Historical places",
        "tags": ["Historical places", "Religious tourism", "Wildlife"],
        "short_description": "Royal City of Palaces known for the illuminated Mysore Palace, Chamundi Hills, silk, and Dasara heritage.",
        "overview": (
            "Mysuru (Mysore) is Karnataka's cultural capital, blending Indo-Saracenic royal palaces, tree-lined boulevards, "
            "historic markets, nearby bird sanctuaries, and world-famous Mysore Pak and sandalwood craft."
        ),
        "history": (
            "Ruled for centuries by the Wadiyar dynasty, Mysuru became a progressive princely state celebrated for urban planning, "
            "classical music, and the 400-year-old Nadahabba Mysuru Dasara festival."
        ),
        "best_time_to_visit": "September to March",
        "estimated_budget_inr": 6500,
        "ideal_days": 2,
        "latitude": 12.2958,
        "longitude": 76.6394,
        "image_url": "https://images.unsplash.com/photo-1657856855186-7cf4909a4f78?auto=format&fit=crop&w=1200&q=80",
        "gallery_urls": [
            "https://images.unsplash.com/photo-1657856855186-7cf4909a4f78?auto=format&fit=crop&w=1200&q=80",
            "https://images.unsplash.com/photo-1587474260584-136574528ed5?auto=format&fit=crop&w=1200&q=80"
        ],
        "rating": 4.8,
        "attractions": [
            {
                "name": "Mysore Palace (Amba Vilas)",
                "category": "Historical places",
                "description": "Opulent royal palace of the Wadiyars featuring stained glass, durbar halls, and 97,000 evening lights.",
                "visit_duration_hours": 2.5,
                "entry_fee_inr": 100,
                "best_time_of_day": "Late Afternoon",
                "latitude": 12.3052,
                "longitude": 76.6552,
                "timings": "10:00 AM - 05:30 PM (Illumination 07:00 PM - 08:00 PM Sun/Holidays)",
                "tips": "Visit at 4 PM and stay in the courtyard for Sunday evening palace lighting."
            },
            {
                "name": "Chamundi Hills & Temple",
                "category": "Religious tourism",
                "description": "Sacred hilltop temple dedicated to Goddess Chamundeshwari with panoramic views of Mysuru city.",
                "visit_duration_hours": 2.0,
                "entry_fee_inr": 0,
                "best_time_of_day": "Morning",
                "latitude": 12.2724,
                "longitude": 76.6707,
                "timings": "07:30 AM - 02:00 PM, 03:30 PM - 06:00 PM",
                "tips": "Stop by the monolithic Nandi statue midway down the hill."
            },
            {
                "name": "Ranganathittu Bird Sanctuary",
                "category": "Wildlife",
                "description": "Lush Kaveri river islets hosting painted storks, pelicans, and mugger crocodiles on guided boat rides.",
                "visit_duration_hours": 2.0,
                "entry_fee_inr": 75,
                "best_time_of_day": "Morning",
                "latitude": 12.4244,
                "longitude": 76.6563,
                "timings": "09:00 AM - 06:00 PM",
                "tips": "Take the morning boat safari for active bird sightings."
            },
            {
                "name": "Brindavan Gardens (KRS)",
                "category": "Historical places",
                "description": "Symmetrical terrace gardens below Krishnarajasagara Dam known for illuminated musical fountains.",
                "visit_duration_hours": 2.0,
                "entry_fee_inr": 50,
                "best_time_of_day": "Evening",
                "latitude": 12.4217,
                "longitude": 76.5728,
                "timings": "06:30 AM - 08:30 PM",
                "tips": "Musical fountain show begins around 6:30 PM."
            }
        ],
        "hotels": [
            {
                "name": "Devaraja Heritage Inn Reference",
                "tier": "budget",
                "approx_price_per_night_inr": 1500,
                "rating": 4.3,
                "amenities": ["AC", "Wi-Fi", "Central Location"],
                "address": "Sayyaji Rao Road, Mysuru",
                "latitude": 12.3112,
                "longitude": 76.6512,
                "note": "Reference city stay estimate; check live rates before booking."
            },
            {
                "name": "Royal Orchid / Lalitha Boulevard Reference",
                "tier": "mid",
                "approx_price_per_night_inr": 3900,
                "rating": 4.6,
                "amenities": ["Pool", "Restaurant", "Breakfast", "Parking"],
                "address": "Nazarbad, Mysuru",
                "latitude": 12.3018,
                "longitude": 76.6645,
                "note": "Reference mid-range hotel estimate; confirm live availability."
            }
        ],
        "restaurants": [
            {
                "name": "Mylari (Original Vinayaka Mylari)",
                "cuisine": "South Indian",
                "price_range": "Budget",
                "avg_cost_for_two_inr": 300,
                "specialty_dish": "Mylari Masala Dosa with White Butter",
                "rating": 4.7,
                "address": "Nazarbad Main Road, Mysuru",
                "latitude": 12.3036,
                "longitude": 76.6634
            },
            {
                "name": "RRR Mysore",
                "cuisine": "Karnataka & Andhra",
                "price_range": "Moderate",
                "avg_cost_for_two_inr": 650,
                "specialty_dish": "Banana-Leaf Meals & Mutton Biryani",
                "rating": 4.5,
                "address": "Gandhi Square, Mysuru",
                "latitude": 12.3095,
                "longitude": 76.6558
            }
        ]
    },
    {
        "slug": "badami",
        "name": "Badami",
        "state": "Karnataka",
        "country": "India",
        "region_scope": "karnataka",
        "location_label": "Bagalkot District, North Karnataka",
        "category": "Historical places",
        "tags": ["Historical places", "Religious tourism", "Adventure"],
        "short_description": "Dramatic red sandstone cliffs housing 6th-century Chalukyan rock-cut cave temples above Agastya Lake.",
        "overview": (
            "Badami, together with nearby UNESCO-listed Pattadakal and Aihole, forms the cradle of Indian temple architecture. "
            "Its scarlet cliff faces, rock-cut caves, and tranquil Agastya Lake create an unforgettable heritage circuit."
        ),
        "history": (
            "Originally Vatapi, Badami was the royal capital of the Early Chalukyas (540–757 CE) under Pulakeshin I and II, "
            "who pioneered Nagara and Dravida temple architecture across the Deccan."
        ),
        "best_time_to_visit": "October to February",
        "estimated_budget_inr": 6000,
        "ideal_days": 2,
        "latitude": 15.9150,
        "longitude": 75.6768,
        "image_url": "https://images.unsplash.com/photo-1599661046289-e31897846e41?auto=format&fit=crop&w=1200&q=80",
        "gallery_urls": [
            "https://images.unsplash.com/photo-1599661046289-e31897846e41?auto=format&fit=crop&w=1200&q=80"
        ],
        "rating": 4.7,
        "attractions": [
            {
                "name": "Badami Cave Temples (Caves 1–4)",
                "category": "Historical places",
                "description": "Four intricate 6th-century rock-cut sandstone caves dedicated to Shiva, Vishnu, and Jain Tirthankaras.",
                "visit_duration_hours": 2.5,
                "entry_fee_inr": 25,
                "best_time_of_day": "Morning",
                "latitude": 15.9182,
                "longitude": 75.6852,
                "timings": "06:00 AM - 06:00 PM",
                "tips": "Late afternoon sunlight illuminates the red cliffs best for photography."
            },
            {
                "name": "Bhutanatha Temples & Agastya Lake",
                "category": "Religious tourism",
                "description": "Sandstone lakeside shrines reflecting in the calm waters of 5th-century Agastya Tirtha.",
                "visit_duration_hours": 1.5,
                "entry_fee_inr": 0,
                "best_time_of_day": "Evening",
                "latitude": 15.9201,
                "longitude": 75.6869,
                "timings": "06:00 AM - 06:30 PM",
                "tips": "Walk across the lower fort trail to reach the north bank."
            },
            {
                "name": "Pattadakal UNESCO Group of Monuments",
                "category": "Historical places",
                "description": "7th–8th century royal coronation complex showcasing both North and South Indian temple styles.",
                "visit_duration_hours": 2.0,
                "entry_fee_inr": 40,
                "best_time_of_day": "Afternoon",
                "latitude": 15.9488,
                "longitude": 75.8165,
                "timings": "06:00 AM - 06:00 PM",
                "tips": "Located 22 km east of Badami; combine with Aihole."
            }
        ],
        "hotels": [
            {
                "name": "KSTDC Mayura Chalukya Reference",
                "tier": "budget",
                "approx_price_per_night_inr": 1500,
                "rating": 4.2,
                "amenities": ["Parking", "Restaurant", "Garden"],
                "address": "Ramdurg Road, Badami",
                "latitude": 15.9212,
                "longitude": 75.6725,
                "note": "Reference state-tourism lodge estimate; check live availability."
            },
            {
                "name": "Badami Heritage Courtyard Reference",
                "tier": "mid",
                "approx_price_per_night_inr": 3400,
                "rating": 4.5,
                "amenities": ["Pool", "AC", "North Karnataka Meals"],
                "address": "Station Road, Badami",
                "latitude": 15.9175,
                "longitude": 75.6690,
                "note": "Reference mid-range hotel estimate; confirm live tariffs."
            }
        ],
        "restaurants": [
            {
                "name": "Santhosh Khanavali",
                "cuisine": "North Karnataka",
                "price_range": "Budget",
                "avg_cost_for_two_inr": 320,
                "specialty_dish": "Jolada Rotti Oota & Yennegai",
                "rating": 4.5,
                "address": "Main Bazaar Road, Badami",
                "latitude": 15.9165,
                "longitude": 75.6778
            }
        ]
    },
    {
        "slug": "jog-falls",
        "name": "Jog Falls",
        "state": "Karnataka",
        "country": "India",
        "region_scope": "karnataka",
        "location_label": "Shivamogga District, Malnad",
        "category": "Waterfalls",
        "tags": ["Waterfalls", "Mountains", "Wildlife"],
        "short_description": "India's iconic 253-metre plunge waterfall cascading in four thunderous streams—Raja, Rani, Roarer, and Rocket.",
        "overview": (
            "Created by the Sharavathi River plunging 253 metres into a misty forested gorge, Jog Falls is one of India's "
            "tallest untiered waterfalls, surrounded by the Sharavathi Valley Wildlife Sanctuary and Honnemaradu backwaters."
        ),
        "history": (
            "Historically known as Gerusoppa Falls, the cascade inspired centuries of Malnad poetry and now anchors "
            "Karnataka's hydroelectric and eco-tourism corridor near Sagara."
        ),
        "best_time_to_visit": "July to December",
        "estimated_budget_inr": 5500,
        "ideal_days": 2,
        "latitude": 14.2294,
        "longitude": 74.8124,
        "image_url": "https://images.unsplash.com/photo-1432405972618-c60b0225b8f9?auto=format&fit=crop&w=1200&q=80",
        "gallery_urls": [
            "https://images.unsplash.com/photo-1432405972618-c60b0225b8f9?auto=format&fit=crop&w=1200&q=80"
        ],
        "rating": 4.7,
        "attractions": [
            {
                "name": "Jog Falls Main Viewpoint & Steps",
                "category": "Waterfalls",
                "description": "Panoramic viewing decks and 1,400 steps descending to the misty base of the Sharavathi gorge.",
                "visit_duration_hours": 2.5,
                "entry_fee_inr": 20,
                "best_time_of_day": "Morning",
                "latitude": 14.2294,
                "longitude": 74.8124,
                "timings": "06:30 AM - 07:00 PM",
                "tips": "Post-monsoon (Aug–Oct) offers maximum water volume with clearer visibility than heavy July fog."
            },
            {
                "name": "Honnemaradu Backwaters",
                "category": "Mountains",
                "description": "Tranquil island reservoir on the Sharavathi backwaters ideal for birdwatching and sunset vistas.",
                "visit_duration_hours": 2.0,
                "entry_fee_inr": 0,
                "best_time_of_day": "Sunset",
                "latitude": 14.1753,
                "longitude": 74.8832,
                "timings": "07:00 AM - 06:00 PM",
                "tips": "Stay respectful of the eco-camp's quiet nature conservation rules."
            },
            {
                "name": "Sharavathi Valley Lion-Tailed Macaque Sanctuary",
                "category": "Wildlife",
                "description": "Evergreen Western Ghats forest home to endangered lion-tailed macaques and Malabar trogons.",
                "visit_duration_hours": 2.5,
                "entry_fee_inr": 50,
                "best_time_of_day": "Morning",
                "latitude": 14.1200,
                "longitude": 74.7600,
                "timings": "07:00 AM - 05:00 PM",
                "tips": "Hire an approved forest guide at the checkpost."
            }
        ],
        "hotels": [
            {
                "name": "KSTDC Mayura Gerusoppa Reference",
                "tier": "budget",
                "approx_price_per_night_inr": 1800,
                "rating": 4.2,
                "amenities": ["Falls View Deck", "Parking", "Restaurant"],
                "address": "Jog Falls Main Gate, Siddapur Road",
                "latitude": 14.2268,
                "longitude": 74.8140,
                "note": "Reference lodge estimate near viewpoint; verify live availability."
            }
        ],
        "restaurants": [
            {
                "name": "Malnad Spice Kitchen",
                "cuisine": "Malnad & South Indian",
                "price_range": "Budget",
                "avg_cost_for_two_inr": 450,
                "specialty_dish": "Neer Dosa & Malnad Chicken Curry",
                "rating": 4.3,
                "address": "Near Jog Bus Stand, Sagara Taluk",
                "latitude": 14.2250,
                "longitude": 74.8162
            }
        ]
    },
    {
        "slug": "dandeli",
        "name": "Dandeli",
        "state": "Karnataka",
        "country": "India",
        "region_scope": "karnataka",
        "location_label": "Uttara Kannada Forest Belt",
        "category": "Adventure",
        "tags": ["Wildlife", "Adventure", "Waterfalls"],
        "short_description": "Karnataka's premier adventure & wildlife hub with white-water rafting on the Kali River and hornbill forests.",
        "overview": (
            "Bordered by the Kali Tiger Reserve, Dandeli attracts thrill-seekers and wildlife enthusiasts for Grade II–III "
            "white-water rafting, kayaking, jungle safaris, limestone caves, and Sathodi Falls."
        ),
        "history": (
            "Named after the local deity Dandelappa and shaped by 20th-century forestry and paper-mill history, Dandeli "
            "transitioned into one of South India's top eco-adventure hubs."
        ),
        "best_time_to_visit": "October to May",
        "estimated_budget_inr": 7500,
        "ideal_days": 3,
        "latitude": 15.2667,
        "longitude": 74.6167,
        "image_url": "https://images.unsplash.com/photo-1504280390367-361c6d9f38f4?auto=format&fit=crop&w=1200&q=80",
        "gallery_urls": [
            "https://images.unsplash.com/photo-1504280390367-361c6d9f38f4?auto=format&fit=crop&w=1200&q=80"
        ],
        "rating": 4.7,
        "attractions": [
            {
                "name": "Kali River White-Water Rafting (Ganeshgudi)",
                "category": "Adventure",
                "description": "9 km stretch of exhilarating rapids surrounded by dense bamboo and teak forests.",
                "visit_duration_hours": 3.0,
                "entry_fee_inr": 1200,
                "best_time_of_day": "Morning",
                "latitude": 15.2804,
                "longitude": 74.5342,
                "timings": "09:00 AM - 04:00 PM (subject to Supa Dam water release)",
                "tips": "Confirm dam water release schedule before booking rafting."
            },
            {
                "name": "Kali Tiger Reserve Safari",
                "category": "Wildlife",
                "description": "Biodiverse sanctuary famous for black panthers, tigers, sloth bears, and Great Pied Hornbills.",
                "visit_duration_hours": 3.0,
                "entry_fee_inr": 600,
                "best_time_of_day": "Early Morning",
                "latitude": 15.1650,
                "longitude": 74.4550,
                "timings": "06:00 AM - 09:00 AM, 03:30 PM - 06:00 PM",
                "tips": "Bring binoculars for hornbill sightings along the Kulgi range."
            },
            {
                "name": "Syntheri Rocks",
                "category": "Waterfalls",
                "description": "300-foot monolithic granite gorge carved by the Kaneri river inside Dandeli forest.",
                "visit_duration_hours": 1.5,
                "entry_fee_inr": 50,
                "best_time_of_day": "Afternoon",
                "latitude": 15.1583,
                "longitude": 74.5944,
                "timings": "09:00 AM - 05:00 PM",
                "tips": "Watch your step on damp stone stairs."
            }
        ],
        "hotels": [
            {
                "name": "Kali River Jungle Camp Reference",
                "tier": "mid",
                "approx_price_per_night_inr": 3200,
                "rating": 4.6,
                "amenities": ["All-Meals Package Option", "Kayaking Access", "Campfire"],
                "address": "Ganeshgudi Road, Dandeli",
                "latitude": 15.2740,
                "longitude": 74.5650,
                "note": "Reference jungle camp estimate; verify live package rates."
            }
        ],
        "restaurants": [
            {
                "name": "Hornbill Forest Diner",
                "cuisine": "North & South Indian",
                "price_range": "Budget",
                "avg_cost_for_two_inr": 500,
                "specialty_dish": "Konkani Fish Thali & Veg Pulao",
                "rating": 4.3,
                "address": "JN Road, Dandeli",
                "latitude": 15.2580,
                "longitude": 74.6180
            }
        ]
    },
    {
        "slug": "udupi",
        "name": "Udupi",
        "state": "Karnataka",
        "country": "India",
        "region_scope": "karnataka",
        "location_label": "Udupi District, Coastal Karnataka",
        "category": "Religious tourism",
        "tags": ["Religious tourism", "Beaches", "Historical places"],
        "short_description": "Sacred temple town of Sri Krishna Matha, pristine Malpe & Kapu beaches, and the birthplace of Udupi cuisine.",
        "overview": (
            "Nestled between the Western Ghats and the Arabian Sea, Udupi pairs centuries-old Dvaita Vedanta temple traditions "
            "with unique hexagonal basalt columns at St. Mary's Island and world-renowned coastal vegetarian delicacies."
        ),
        "history": (
            "Established as a spiritual centre in the 13th century by philosopher-saint Sri Madhvacharya, who installed the "
            "idol of Lord Krishna at the Sri Krishna Matha and founded the Ashta Mathas."
        ),
        "best_time_to_visit": "October to March",
        "estimated_budget_inr": 6000,
        "ideal_days": 2,
        "latitude": 13.3409,
        "longitude": 74.7421,
        "image_url": "https://images.unsplash.com/photo-1589308078059-be1415eab4c3?auto=format&fit=crop&w=1200&q=80",
        "gallery_urls": [
            "https://images.unsplash.com/photo-1589308078059-be1415eab4c3?auto=format&fit=crop&w=1200&q=80"
        ],
        "rating": 4.7,
        "attractions": [
            {
                "name": "Udupi Sri Krishna Matha",
                "category": "Religious tourism",
                "description": "13th-century temple complex renowned for Kanakana Kindi darshan and traditional Anna Prasada.",
                "visit_duration_hours": 1.5,
                "entry_fee_inr": 0,
                "best_time_of_day": "Morning",
                "latitude": 13.3412,
                "longitude": 74.7524,
                "timings": "05:30 AM - 09:00 PM",
                "tips": "Try the traditional midday temple meal served on banana leaves."
            },
            {
                "name": "Malpe Beach & St. Mary's Island",
                "category": "Beaches",
                "description": "Bustling golden beach with ferry rides to columnar basalt rock formations on St. Mary's Island.",
                "visit_duration_hours": 3.5,
                "entry_fee_inr": 300,
                "best_time_of_day": "Afternoon",
                "latitude": 13.3792,
                "longitude": 74.6730,
                "timings": "Ferries 09:30 AM - 04:30 PM (closed mid-May to mid-Sep)",
                "tips": "Carry sun protection; no plastic bottles allowed on St. Mary's Island."
            },
            {
                "name": "Kapu (Kaup) Beach & Lighthouse",
                "category": "Beaches",
                "description": "Scenic rocky shoreline topped by a 1901 lighthouse offering sweeping Arabian Sea views.",
                "visit_duration_hours": 1.5,
                "entry_fee_inr": 20,
                "best_time_of_day": "Sunset",
                "latitude": 13.2233,
                "longitude": 74.7375,
                "timings": "Lighthouse 04:00 PM - 06:00 PM",
                "tips": "Climb the lighthouse by 5 PM before queues build up."
            }
        ],
        "hotels": [
            {
                "name": "Car Street Pilgrim & Family Inn Reference",
                "tier": "budget",
                "approx_price_per_night_inr": 1400,
                "rating": 4.4,
                "amenities": ["AC", "Walkable to Temple", "Wi-Fi"],
                "address": "Car Street, Udupi",
                "latitude": 13.3418,
                "longitude": 74.7505,
                "note": "Reference budget stay estimate; confirm live pricing."
            }
        ],
        "restaurants": [
            {
                "name": "Mitra Samaj",
                "cuisine": "Authentic Udupi Vegetarian",
                "price_range": "Budget",
                "avg_cost_for_two_inr": 300,
                "specialty_dish": "Goli Baje, Masala Dosa & Gadbad Ice Cream",
                "rating": 4.7,
                "address": "Car Street, Udupi",
                "latitude": 13.3408,
                "longitude": 74.7518
            },
            {
                "name": "Woodlands Restaurant",
                "cuisine": "South Indian & Udupi",
                "price_range": "Budget",
                "avg_cost_for_two_inr": 450,
                "specialty_dish": "Udupi Special Thali & Neer Dosa",
                "rating": 4.5,
                "address": "Thenkpete, Udupi",
                "latitude": 13.3402,
                "longitude": 74.7490
            }
        ]
    },
    {
        "slug": "murudeshwar",
        "name": "Murudeshwar",
        "state": "Karnataka",
        "country": "India",
        "region_scope": "karnataka",
        "location_label": "Uttara Kannada Coast",
        "category": "Religious tourism",
        "tags": ["Beaches", "Religious tourism", "Adventure"],
        "short_description": "Dramatic seaside temple peninsula famous for the 123-foot Shiva statue, towering Raja Gopura, and Netrani scuba diving.",
        "overview": (
            "Set on Kanduka Hill surrounded on three sides by the Arabian Sea, Murudeshwar combines spiritual grandeur with "
            "crystal-clear island coral reefs at nearby Netrani Island."
        ),
        "history": (
            "Linked in legend to the Ramayana episode of Ravana and the Atmalinga, Murudeshwar's modern 20-storey Raja Gopura "
            "and 123-foot seated Shiva statue were completed in the early 2000s."
        ),
        "best_time_to_visit": "October to May",
        "estimated_budget_inr": 6500,
        "ideal_days": 2,
        "latitude": 14.0940,
        "longitude": 74.4845,
        "image_url": "https://images.unsplash.com/photo-1544735716-392fe2489ffa?auto=format&fit=crop&w=1200&q=80",
        "gallery_urls": [
            "https://images.unsplash.com/photo-1544735716-392fe2489ffa?auto=format&fit=crop&w=1200&q=80"
        ],
        "rating": 4.8,
        "attractions": [
            {
                "name": "Murudeshwar Temple & 123-ft Shiva Statue",
                "category": "Religious tourism",
                "description": "Iconic seaside shrine with a 20-storey elevator tower giving panoramic coastal views.",
                "visit_duration_hours": 2.0,
                "entry_fee_inr": 20,
                "best_time_of_day": "Evening",
                "latitude": 14.0942,
                "longitude": 74.4844,
                "timings": "06:00 AM - 01:00 PM, 03:00 PM - 08:30 PM",
                "tips": "Take the Raja Gopura lift before 5:30 PM for golden hour photos."
            },
            {
                "name": "Netrani Island Scuba Diving",
                "category": "Adventure",
                "description": "Heart-shaped coral island 19 km offshore offering vibrant reef snorkelling and certified scuba dives.",
                "visit_duration_hours": 4.5,
                "entry_fee_inr": 3500,
                "best_time_of_day": "Morning",
                "latitude": 14.0167,
                "longitude": 74.3278,
                "timings": "08:00 AM - 02:00 PM (Oct–May)",
                "tips": "Book certified PADI operators at Murudeshwar beach jetty."
            },
            {
                "name": "Murudeshwar Beach",
                "category": "Beaches",
                "description": "Wide sandy shoreline right beside the temple headland with gentle waves and water sports.",
                "visit_duration_hours": 1.5,
                "entry_fee_inr": 0,
                "best_time_of_day": "Sunset",
                "latitude": 14.0928,
                "longitude": 74.4865,
                "timings": "Open 24 hours",
                "tips": "Great spot to watch the temple lights reflect over the tide."
            }
        ],
        "hotels": [
            {
                "name": "Seafront Peninsula Resort Reference",
                "tier": "mid",
                "approx_price_per_night_inr": 3200,
                "rating": 4.5,
                "amenities": ["Sea View", "Restaurant", "Parking"],
                "address": "Temple Road, Murudeshwar",
                "latitude": 14.0938,
                "longitude": 74.4858,
                "note": "Reference coastal hotel estimate; check live availability."
            }
        ],
        "restaurants": [
            {
                "name": "Naveen Beach Restaurant",
                "cuisine": "Coastal Seafood & South Indian",
                "price_range": "Moderate",
                "avg_cost_for_two_inr": 650,
                "specialty_dish": "Anjal Tawa Fry & Neer Dosa",
                "rating": 4.4,
                "address": "Murudeshwar Beach Front",
                "latitude": 14.0934,
                "longitude": 74.4860
            }
        ]
    },
    {
        "slug": "goa-expansion-preview",
        "name": "South Goa (Palolem & Cabo)",
        "state": "Goa",
        "country": "India",
        "region_scope": "india",
        "location_label": "South Goa, Western India (Expansion Preview)",
        "category": "Beaches",
        "tags": ["Beaches", "Adventure", "Historical places"],
        "short_description": "Pan-India expansion preview: tranquil palm-lined crescent beaches, Portuguese forts, and coastal kayaking.",
        "overview": (
            "Demonstrating TravelMate AI's pan-India expansion capability just across Karnataka's northern border, "
            "South Goa pairs serene Palolem coves with historic Cabo de Rama Fort."
        ),
        "history": (
            "Shaped by Kadamba, Adil Shahi, and 450 years of Indo-Portuguese maritime heritage."
        ),
        "best_time_to_visit": "November to March",
        "estimated_budget_inr": 11000,
        "ideal_days": 3,
        "latitude": 15.0100,
        "longitude": 74.0232,
        "image_url": "https://images.unsplash.com/photo-1512343879784-a960bf40e7f2?auto=format&fit=crop&w=1200&q=80",
        "gallery_urls": [
            "https://images.unsplash.com/photo-1512343879784-a960bf40e7f2?auto=format&fit=crop&w=1200&q=80"
        ],
        "rating": 4.8,
        "attractions": [
            {
                "name": "Palolem Beach",
                "category": "Beaches",
                "description": "Calm crescent bay ideal for morning kayaking and sunset walks.",
                "visit_duration_hours": 3.0,
                "entry_fee_inr": 0,
                "best_time_of_day": "Sunset",
                "latitude": 15.0100,
                "longitude": 74.0232,
                "timings": "Open 24 hours",
                "tips": "Walk to Butterfly Beach viewpoint at low tide."
            }
        ],
        "hotels": [
            {
                "name": "Palolem Palm Cottage Reference",
                "tier": "mid",
                "approx_price_per_night_inr": 3500,
                "rating": 4.5,
                "amenities": ["Beach Access", "Wi-Fi"],
                "address": "Palolem, Canacona, Goa",
                "latitude": 15.0110,
                "longitude": 74.0245,
                "note": "Reference estimate; verify live availability."
            }
        ],
        "restaurants": [
            {
                "name": "Dropadi Beach Kitchen",
                "cuisine": "Goan & Seafood",
                "price_range": "Moderate",
                "avg_cost_for_two_inr": 900,
                "specialty_dish": "Goan Fish Curry & Xacuti",
                "rating": 4.4,
                "address": "Palolem Beach, Goa",
                "latitude": 15.0095,
                "longitude": 74.0230
            }
        ]
    }
]


def seed_database(db: Session) -> None:
    """Idempotently populate Karnataka tourism destinations and demo user."""
    demo_user = db.query(User).filter(User.email == "demo@travelmate.ai").first()
    if not demo_user:
        demo_user = User(
            full_name="Aarav Rao (Demo Traveller)",
            email="demo@travelmate.ai",
            hashed_password=hash_password("TravelMate@2026"),
            preferred_language="en",
        )
        db.add(demo_user)
        db.flush()
        db.add(
            UserPreference(
                user_id=demo_user.id,
                home_city="Bengaluru",
                preferred_travel_type="Family",
                interests=["Nature", "History", "Food"],
                budget_tier="mid",
            )
        )

    for dest_data in DESTINATIONS_SEED:
        existing = db.query(Destination).filter(Destination.slug == dest_data["slug"]).first()
        if existing:
            continue

        attractions = dest_data.get("attractions", [])
        hotels = dest_data.get("hotels", [])
        restaurants = dest_data.get("restaurants", [])

        dest = Destination(
            slug=dest_data["slug"],
            name=dest_data["name"],
            state=dest_data["state"],
            country=dest_data["country"],
            region_scope=dest_data["region_scope"],
            location_label=dest_data["location_label"],
            category=dest_data["category"],
            tags=dest_data["tags"],
            short_description=dest_data["short_description"],
            overview=dest_data["overview"],
            history=dest_data["history"],
            best_time_to_visit=dest_data["best_time_to_visit"],
            estimated_budget_inr=dest_data["estimated_budget_inr"],
            ideal_days=dest_data["ideal_days"],
            latitude=dest_data["latitude"],
            longitude=dest_data["longitude"],
            image_url=dest_data["image_url"],
            gallery_urls=dest_data.get("gallery_urls", []),
            rating=dest_data.get("rating", 4.7),
        )
        db.add(dest)
        db.flush()

        for attr in attractions:
            db.add(Attraction(destination_id=dest.id, **attr))
        for hotel in hotels:
            db.add(Hotel(destination_id=dest.id, **hotel))
        for rest in restaurants:
            db.add(Restaurant(destination_id=dest.id, **rest))

    db.commit()
