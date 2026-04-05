import random
import json
from datetime import datetime

# ------------------------------------------------------
# Task 1: Import Libraries
# ------------------------------------------------------

# ------------------------------------------------------
# Task 2: Create Your First Agent
# ------------------------------------------------------
class BaseAgent:
    def __init__(self, name, role):
        self.name = name
        self.role = role

    def info(self):
        return f"Agent Name: {self.name}, Role: {self.role}"


# ------------------------------------------------------
# Task 3: Integrate the Flight Agent
# ------------------------------------------------------
class FlightAgent(BaseAgent):
    def __init__(self):
        super().__init__("FlightAgent", "Provides flight suggestions")

    def search_flights(self, source, destination, date, budget, trip_type):
        sample_flights = [
            {"airline": "SkyJet", "price": 250, "duration": "2h 30m", "type": "Economy"},
            {"airline": "AirSwift", "price": 400, "duration": "2h 10m", "type": "Business"},
            {"airline": "BudgetFly", "price": 180, "duration": "3h 15m", "type": "Economy"},
            {"airline": "LuxuryWings", "price": 700, "duration": "2h 00m", "type": "Premium"},
        ]

        filtered = []

        for flight in sample_flights:
            if flight["price"] <= budget:
                if trip_type.lower() == "luxury" and flight["price"] >= 350:
                    filtered.append(flight)
                elif trip_type.lower() in ["budget", "solo", "family", "business"]:
                    filtered.append(flight)

        if not filtered:
            filtered = [{"airline": "No ideal flight found", "price": budget, "duration": "N/A", "type": "Basic"}]

        return {
            "source": source,
            "destination": destination,
            "date": date,
            "options": filtered
        }


# ------------------------------------------------------
# Task 4: Integrate the Hotel Agent
# ------------------------------------------------------
class HotelAgent(BaseAgent):
    def __init__(self):
        super().__init__("HotelAgent", "Provides hotel suggestions")

    def search_hotels(self, destination, budget, trip_type):
        sample_hotels = [
            {"name": "Comfort Stay", "price_per_night": 120, "rating": 4.1, "type": "Standard"},
            {"name": "Royal Palace", "price_per_night": 300, "rating": 4.8, "type": "Luxury"},
            {"name": "Budget Inn", "price_per_night": 70, "rating": 3.8, "type": "Budget"},
            {"name": "Business Suites", "price_per_night": 180, "rating": 4.5, "type": "Business"},
        ]

        hotel_budget_limit = max(50, budget // 3)
        filtered = []

        for hotel in sample_hotels:
            if hotel["price_per_night"] <= hotel_budget_limit:
                filtered.append(hotel)

        if trip_type.lower() == "luxury":
            filtered = [h for h in sample_hotels if h["type"] == "Luxury"] or filtered

        if trip_type.lower() == "business":
            business_hotels = [h for h in sample_hotels if h["type"] == "Business"]
            if business_hotels:
                filtered = business_hotels

        if not filtered:
            filtered = [{"name": "Basic Lodge", "price_per_night": hotel_budget_limit, "rating": 3.0, "type": "Basic"}]

        return {
            "destination": destination,
            "options": filtered
        }


# ------------------------------------------------------
# Task 5: Build the Weather Agent
# ------------------------------------------------------
class WeatherAgent(BaseAgent):
    def __init__(self):
        super().__init__("WeatherAgent", "Provides weather forecast")

    def get_weather(self, destination, date):
        weather_options = [
            {"condition": "Sunny", "temperature": "28°C", "travel_score": 9},
            {"condition": "Cloudy", "temperature": "24°C", "travel_score": 8},
            {"condition": "Rainy", "temperature": "19°C", "travel_score": 5},
            {"condition": "Stormy", "temperature": "17°C", "travel_score": 3},
            {"condition": "Cool", "temperature": "21°C", "travel_score": 7},
        ]

        selected_weather = random.choice(weather_options)

        return {
            "destination": destination,
            "date": date,
            "forecast": selected_weather
        }


# ------------------------------------------------------
# Task 6: Define the Weather Agent Card for A2A
# ------------------------------------------------------
def get_weather_agent_card():
    card = {
        "agent_name": "WeatherAgent",
        "protocol": "A2A",
        "endpoint": "a2a://weather-agent/get_weather",
        "description": "Remote weather service agent that provides destination weather forecasts.",
        "skills": ["weather_forecast", "travel_weather_score"],
        "input_schema": {
            "destination": "string",
            "date": "string"
        },
        "output_schema": {
            "destination": "string",
            "date": "string",
            "forecast": {
                "condition": "string",
                "temperature": "string",
                "travel_score": "integer"
            }
        }
    }
    return card


# ------------------------------------------------------
# Task 8: Add an Example Tool for Demonstrations
# ------------------------------------------------------
def estimate_trip_priority(weather_score, budget, trip_type):
    if weather_score >= 8 and budget >= 300:
        return "Highly Recommended"
    elif weather_score >= 6:
        return "Recommended"
    elif trip_type.lower() == "business":
        return "Necessary Business Trip"
    else:
        return "Travel With Caution"


# ------------------------------------------------------
# Task 7: Create the Root Agent
# ------------------------------------------------------
class RootAgent(BaseAgent):
    def __init__(self, flight_agent, hotel_agent, weather_agent):
        super().__init__("RootAgent", "Coordinates all travel planning agents")
        self.flight_agent = flight_agent
        self.hotel_agent = hotel_agent
        self.weather_agent = weather_agent

    def plan_trip(self, source, destination, date, budget, trip_type):
        flight_data = self.flight_agent.search_flights(source, destination, date, budget, trip_type)
        hotel_data = self.hotel_agent.search_hotels(destination, budget, trip_type)
        weather_data = self.weather_agent.get_weather(destination, date)

        best_flight = min(flight_data["options"], key=lambda x: x["price"])
        best_hotel = min(hotel_data["options"], key=lambda x: x["price_per_night"])
        weather_score = weather_data["forecast"]["travel_score"]

        recommendation = estimate_trip_priority(weather_score, budget, trip_type)

        explanation = self.generate_explanation(best_flight, best_hotel, weather_data, budget, trip_type)

        return {
            "trip_request": {
                "source": source,
                "destination": destination,
                "date": date,
                "budget": budget,
                "trip_type": trip_type
            },
            "recommended_flight": best_flight,
            "recommended_hotel": best_hotel,
            "weather_summary": weather_data["forecast"],
            "overall_recommendation": recommendation,
            "explanation": explanation
        }

    def generate_explanation(self, flight, hotel, weather_data, budget, trip_type):
        condition = weather_data["forecast"]["condition"]
        temp = weather_data["forecast"]["temperature"]

        explanation = (
            f"The travel plan was created based on your {trip_type} trip preference and budget of {budget}. "
            f"The selected flight '{flight['airline']}' is among the most affordable suitable options. "
            f"The hotel '{hotel['name']}' matches your travel style and budget range. "
            f"The expected weather is {condition} with temperature around {temp}, "
            f"which influenced the travel recommendation."
        )
        return explanation


# ------------------------------------------------------
# Task 9: Connect CLI with Root Agent
# ------------------------------------------------------
def cli():
    print("\n========== AI TRAVEL PLANNER ==========")
    source = input("Enter source city: ").strip()
    destination = input("Enter destination city: ").strip()
    date = input("Enter travel date (YYYY-MM-DD): ").strip()

    try:
        datetime.strptime(date, "%Y-%m-%d")
    except ValueError:
        print("Invalid date format. Please use YYYY-MM-DD.")
        return

    try:
        budget = int(input("Enter total budget: ").strip())
    except ValueError:
        print("Invalid budget.")
        return

    trip_type = input("Enter trip type (budget/family/business/luxury/solo): ").strip().lower()

    if trip_type not in ["budget", "family", "business", "luxury", "solo"]:
        print("Invalid trip type.")
        return

    flight_agent = FlightAgent()
    hotel_agent = HotelAgent()
    weather_agent = WeatherAgent()
    root_agent = RootAgent(flight_agent, hotel_agent, weather_agent)

    result = root_agent.plan_trip(source, destination, date, budget, trip_type)

    print("\n========== TRAVEL PLAN ==========")
    print("Trip Request:")
    print(json.dumps(result["trip_request"], indent=4))

    print("\nRecommended Flight:")
    print(json.dumps(result["recommended_flight"], indent=4))

    print("\nRecommended Hotel:")
    print(json.dumps(result["recommended_hotel"], indent=4))

    print("\nWeather Summary:")
    print(json.dumps(result["weather_summary"], indent=4))

    print("\nOverall Recommendation:")
    print(result["overall_recommendation"])

    print("\nExplanation:")
    print(result["explanation"])

    print("\nWeather Agent A2A Card:")
    print(json.dumps(get_weather_agent_card(), indent=4))


# ------------------------------------------------------
# Task 10: Simulate Full Travel Planning
# ------------------------------------------------------
if __name__ == "__main__":
    cli()