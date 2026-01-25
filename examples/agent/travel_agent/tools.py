'''
Author: tangwb liaoningtwb@163.com
Date: 2026-01-24 17:18:36
LastEditors: tangwb liaoningtwb@163.com
LastEditTime: 2026-01-24 17:18:37
FilePath: /agentscope/examples/agent/travel_agent/tools.py
Description: 这是默认设置,请设置`customMade`, 打开koroFileHeader查看配置 进行设置: https://github.com/OBKoro1/koro1FileHeader/wiki/%E9%85%8D%E7%BD%AE
'''
# -*- coding: utf-8 -*-
"""Tools for the travel agent example."""
from typing import Literal


def search_weather(city: str, date: str) -> str:
    """
    Get weather information for a specific city and date.
    
    Args:
        city (str): The name of the city.
        date (str): The date to check weather for (YYYY-MM-DD).
        
    Returns:
        str: Weather information.
    """
    # Mock data
    if "Paris" in city:
        return f"Weather in {city} on {date}: Sunny, 25°C"
    elif "London" in city:
        return f"Weather in {city} on {date}: Rainy, 15°C"
    elif "Tokyo" in city:
        return f"Weather in {city} on {date}: Cloudy, 20°C"
    else:
        return f"Weather in {city} on {date}: Sunny, 22°C"


def search_flights(origin: str, destination: str, date: str) -> str:
    """
    Search for flights between two cities.
    
    Args:
        origin (str): The departure city.
        destination (str): The destination city.
        date (str): The date of the flight (YYYY-MM-DD).
        
    Returns:
        str: Flight options.
    """
    return (
        f"Found flights from {origin} to {destination} on {date}:\n"
        f"1. Flight A123: 08:00 - 10:00, $200\n"
        f"2. Flight B456: 14:00 - 16:00, $220\n"
        f"3. Flight C789: 20:00 - 22:00, $180"
    )


def search_hotels(city: str, check_in_date: str) -> str:
    """
    Search for hotels in a city.
    
    Args:
        city (str): The city to search for hotels.
        check_in_date (str): The check-in date (YYYY-MM-DD).
        
    Returns:
        str: Hotel options.
    """
    return (
        f"Found hotels in {city} for {check_in_date}:\n"
        f"1. Grand Hotel: 5 stars, $300/night\n"
        f"2. City Inn: 3 stars, $100/night\n"
        f"3. Cozy Hostel: 2 stars, $50/night"
    )


def create_itinerary(
    destination: str,
    start_date: str,
    end_date: str,
    interests: str = "general",
) -> str:
    """
    Create a travel itinerary based on destination and dates.
    
    Args:
        destination (str): The travel destination.
        start_date (str): Start date of the trip.
        end_date (str): End date of the trip.
        interests (str): User's interests (e.g., history, food, shopping).
        
    Returns:
        str: A generated itinerary.
    """
    return (
        f"Itinerary for {destination} ({start_date} to {end_date}) based on interest '{interests}':\n"
        f"- Day 1: Visit main landmarks and city center.\n"
        f"- Day 2: Explore local museums and historical sites.\n"
        f"- Day 3: Enjoy local cuisine and shopping districts."
    )
