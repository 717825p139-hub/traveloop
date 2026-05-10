from flask import Blueprint, jsonify, request
from flask_login import login_required

cities_bp = Blueprint("cities", __name__, url_prefix="/api/cities")

CITIES = [
    # Asia
    {"name": "Bangkok", "country": "Thailand", "cost_index": "Low", "region": "Asia"},
    {"name": "Tokyo", "country": "Japan", "cost_index": "High", "region": "Asia"},
    {"name": "Osaka", "country": "Japan", "cost_index": "High", "region": "Asia"},
    {"name": "Kyoto", "country": "Japan", "cost_index": "Medium", "region": "Asia"},
    {"name": "Bali", "country": "Indonesia", "cost_index": "Low", "region": "Asia"},
    {"name": "Chiang Mai", "country": "Thailand", "cost_index": "Low", "region": "Asia"},
    {"name": "Hanoi", "country": "Vietnam", "cost_index": "Low", "region": "Asia"},
    {"name": "Ho Chi Minh City", "country": "Vietnam", "cost_index": "Low", "region": "Asia"},
    {"name": "Hoi An", "country": "Vietnam", "cost_index": "Low", "region": "Asia"},
    {"name": "Singapore", "country": "Singapore", "cost_index": "High", "region": "Asia"},
    {"name": "Seoul", "country": "South Korea", "cost_index": "Medium", "region": "Asia"},
    {"name": "Busan", "country": "South Korea", "cost_index": "Medium", "region": "Asia"},
    {"name": "Taipei", "country": "Taiwan", "cost_index": "Medium", "region": "Asia"},
    {"name": "Hong Kong", "country": "China", "cost_index": "High", "region": "Asia"},
    {"name": "Shanghai", "country": "China", "cost_index": "Medium", "region": "Asia"},
    {"name": "Beijing", "country": "China", "cost_index": "Medium", "region": "Asia"},
    {"name": "Kuala Lumpur", "country": "Malaysia", "cost_index": "Low", "region": "Asia"},
    {"name": "Penang", "country": "Malaysia", "cost_index": "Low", "region": "Asia"},
    {"name": "Colombo", "country": "Sri Lanka", "cost_index": "Low", "region": "Asia"},
    {"name": "Kathmandu", "country": "Nepal", "cost_index": "Low", "region": "Asia"},
    {"name": "Delhi", "country": "India", "cost_index": "Low", "region": "Asia"},
    {"name": "Mumbai", "country": "India", "cost_index": "Low", "region": "Asia"},
    {"name": "Jaipur", "country": "India", "cost_index": "Low", "region": "Asia"},
    {"name": "Goa", "country": "India", "cost_index": "Low", "region": "Asia"},
    # Europe
    {"name": "Paris", "country": "France", "cost_index": "High", "region": "Europe"},
    {"name": "Nice", "country": "France", "cost_index": "High", "region": "Europe"},
    {"name": "Lisbon", "country": "Portugal", "cost_index": "Medium", "region": "Europe"},
    {"name": "Porto", "country": "Portugal", "cost_index": "Medium", "region": "Europe"},
    {"name": "Rome", "country": "Italy", "cost_index": "Medium", "region": "Europe"},
    {"name": "Florence", "country": "Italy", "cost_index": "Medium", "region": "Europe"},
    {"name": "Venice", "country": "Italy", "cost_index": "High", "region": "Europe"},
    {"name": "Milan", "country": "Italy", "cost_index": "High", "region": "Europe"},
    {"name": "Barcelona", "country": "Spain", "cost_index": "Medium", "region": "Europe"},
    {"name": "Madrid", "country": "Spain", "cost_index": "Medium", "region": "Europe"},
    {"name": "Seville", "country": "Spain", "cost_index": "Medium", "region": "Europe"},
    {"name": "Amsterdam", "country": "Netherlands", "cost_index": "High", "region": "Europe"},
    {"name": "Berlin", "country": "Germany", "cost_index": "Medium", "region": "Europe"},
    {"name": "Munich", "country": "Germany", "cost_index": "High", "region": "Europe"},
    {"name": "Vienna", "country": "Austria", "cost_index": "High", "region": "Europe"},
    {"name": "Prague", "country": "Czech Republic", "cost_index": "Medium", "region": "Europe"},
    {"name": "Budapest", "country": "Hungary", "cost_index": "Low", "region": "Europe"},
    {"name": "Krakow", "country": "Poland", "cost_index": "Low", "region": "Europe"},
    {"name": "Athens", "country": "Greece", "cost_index": "Medium", "region": "Europe"},
    {"name": "Santorini", "country": "Greece", "cost_index": "High", "region": "Europe"},
    {"name": "Stockholm", "country": "Sweden", "cost_index": "High", "region": "Europe"},
    {"name": "Copenhagen", "country": "Denmark", "cost_index": "High", "region": "Europe"},
    {"name": "Reykjavik", "country": "Iceland", "cost_index": "High", "region": "Europe"},
    {"name": "Edinburgh", "country": "UK", "cost_index": "High", "region": "Europe"},
    {"name": "London", "country": "UK", "cost_index": "High", "region": "Europe"},
    {"name": "Dublin", "country": "Ireland", "cost_index": "High", "region": "Europe"},
    {"name": "Dubrovnik", "country": "Croatia", "cost_index": "Medium", "region": "Europe"},
    {"name": "Split", "country": "Croatia", "cost_index": "Medium", "region": "Europe"},
    {"name": "Tallinn", "country": "Estonia", "cost_index": "Low", "region": "Europe"},
    {"name": "Riga", "country": "Latvia", "cost_index": "Low", "region": "Europe"},
    # Americas
    {"name": "New York", "country": "USA", "cost_index": "High", "region": "Americas"},
    {"name": "Los Angeles", "country": "USA", "cost_index": "High", "region": "Americas"},
    {"name": "San Francisco", "country": "USA", "cost_index": "High", "region": "Americas"},
    {"name": "Chicago", "country": "USA", "cost_index": "High", "region": "Americas"},
    {"name": "New Orleans", "country": "USA", "cost_index": "Medium", "region": "Americas"},
    {"name": "Miami", "country": "USA", "cost_index": "High", "region": "Americas"},
    {"name": "Mexico City", "country": "Mexico", "cost_index": "Low", "region": "Americas"},
    {"name": "Oaxaca", "country": "Mexico", "cost_index": "Low", "region": "Americas"},
    {"name": "Cancun", "country": "Mexico", "cost_index": "Medium", "region": "Americas"},
    {"name": "Buenos Aires", "country": "Argentina", "cost_index": "Low", "region": "Americas"},
    {"name": "Rio de Janeiro", "country": "Brazil", "cost_index": "Medium", "region": "Americas"},
    {"name": "São Paulo", "country": "Brazil", "cost_index": "Medium", "region": "Americas"},
    {"name": "Cartagena", "country": "Colombia", "cost_index": "Low", "region": "Americas"},
    {"name": "Medellín", "country": "Colombia", "cost_index": "Low", "region": "Americas"},
    {"name": "Havana", "country": "Cuba", "cost_index": "Low", "region": "Americas"},
    {"name": "Lima", "country": "Peru", "cost_index": "Low", "region": "Americas"},
    {"name": "Cusco", "country": "Peru", "cost_index": "Low", "region": "Americas"},
    {"name": "Bogotá", "country": "Colombia", "cost_index": "Low", "region": "Americas"},
    {"name": "Toronto", "country": "Canada", "cost_index": "High", "region": "Americas"},
    {"name": "Vancouver", "country": "Canada", "cost_index": "High", "region": "Americas"},
    # Africa & Middle East
    {"name": "Cape Town", "country": "South Africa", "cost_index": "Medium", "region": "Africa"},
    {"name": "Johannesburg", "country": "South Africa", "cost_index": "Medium", "region": "Africa"},
    {"name": "Marrakech", "country": "Morocco", "cost_index": "Low", "region": "Africa"},
    {"name": "Cairo", "country": "Egypt", "cost_index": "Low", "region": "Africa"},
    {"name": "Nairobi", "country": "Kenya", "cost_index": "Medium", "region": "Africa"},
    {"name": "Zanzibar", "country": "Tanzania", "cost_index": "Medium", "region": "Africa"},
    {"name": "Dubai", "country": "UAE", "cost_index": "High", "region": "Middle East"},
    {"name": "Abu Dhabi", "country": "UAE", "cost_index": "High", "region": "Middle East"},
    {"name": "Istanbul", "country": "Turkey", "cost_index": "Medium", "region": "Middle East"},
    {"name": "Tel Aviv", "country": "Israel", "cost_index": "High", "region": "Middle East"},
    {"name": "Amman", "country": "Jordan", "cost_index": "Medium", "region": "Middle East"},
    # Oceania
    {"name": "Sydney", "country": "Australia", "cost_index": "High", "region": "Oceania"},
    {"name": "Melbourne", "country": "Australia", "cost_index": "High", "region": "Oceania"},
    {"name": "Brisbane", "country": "Australia", "cost_index": "High", "region": "Oceania"},
    {"name": "Auckland", "country": "New Zealand", "cost_index": "High", "region": "Oceania"},
    {"name": "Queenstown", "country": "New Zealand", "cost_index": "High", "region": "Oceania"},
    {"name": "Fiji", "country": "Fiji", "cost_index": "Medium", "region": "Oceania"},
]


@cities_bp.route("/search")
@login_required
def search():
    q = request.args.get("q", "").lower()
    region = request.args.get("region", "")
    if not q:
        return jsonify([])
    results = [
        c for c in CITIES
        if q in c["name"].lower() or q in c["country"].lower()
    ]
    if region:
        results = [c for c in results if c["region"] == region]
    return jsonify(results[:10])
