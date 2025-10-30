"""
Google Maps City Finder
Finds cities within a specified radius of a given city using Google Maps APIs.
"""

import googlemaps
import os
from typing import List, Dict, Optional, Tuple
import math
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class CityFinder:
    """
    A class to find cities within a specified radius of a given city using Google Maps APIs.
    """
    
    def __init__(self, api_key: str):
        """
        Initialize the CityFinder with Google Maps API key.
        
        Args:
            api_key (str): Google Maps API key
        """
        self.gmaps = googlemaps.Client(key=api_key)
        
    def get_city_coordinates(self, city_name: str) -> Optional[Tuple[float, float]]:
        """
        Get latitude and longitude coordinates for a city using Geocoding API.
        
        Args:
            city_name (str): Name of the city
            
        Returns:
            Tuple[float, float]: (latitude, longitude) or None if not found
        """
        try:
            # Use Geocoding API to get coordinates
            geocode_result = self.gmaps.geocode(city_name)
            
            if geocode_result:
                location = geocode_result[0]['geometry']['location']
                return (location['lat'], location['lng'])
            else:
                print(f"City '{city_name}' not found.")
                return None
                
        except Exception as e:
            print(f"Error geocoding city '{city_name}': {e}")
            return None
    
    def calculate_distance(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """
        Calculate the great circle distance between two points on Earth using Haversine formula.
        
        Args:
            lat1, lon1: Latitude and longitude of first point
            lat2, lon2: Latitude and longitude of second point
            
        Returns:
            float: Distance in kilometers
        """
        # Convert latitude and longitude from degrees to radians
        lat1_rad = math.radians(lat1)
        lon1_rad = math.radians(lon1)
        lat2_rad = math.radians(lat2)
        lon2_rad = math.radians(lon2)
        
        # Haversine formula
        dlat = lat2_rad - lat1_rad
        dlon = lon2_rad - lon1_rad
        
        a = (math.sin(dlat / 2) ** 2 + 
             math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon / 2) ** 2)
        c = 2 * math.asin(math.sqrt(a))
        
        # Radius of Earth in kilometers
        earth_radius_km = 6371.0
        
        return earth_radius_km * c
    
    def convert_radius_to_km(self, radius: str) -> float:
        """
        Convert radius string with unit to kilometers.
        
        Args:
            radius (str): Radius with unit (e.g., "50 km", "30 miles")
            
        Returns:
            float: Radius in kilometers
        """
        radius = radius.lower().strip()
        
        if 'km' in radius:
            return float(radius.replace('km', '').strip())
        elif 'mile' in radius or 'mi' in radius:
            # Convert miles to kilometers (1 mile = 1.60934 km)
            miles = float(radius.replace('miles', '').replace('mile', '').replace('mi', '').strip())
            return miles * 1.60934
        else:
            # Assume kilometers if no unit specified
            try:
                return float(radius)
            except ValueError:
                raise ValueError(f"Invalid radius format: {radius}")
    
    def find_cities_in_radius(self, center_city: str, radius: str, max_results: int = 20) -> List[Dict]:
        """
        Find cities within a specified radius of a center city.
        
        Args:
            center_city (str): Name of the center city
            radius (str): Radius with unit (e.g., "50 km", "30 miles")
            max_results (int): Maximum number of results to return
            
        Returns:
            List[Dict]: List of cities with their information
        """
        # Get coordinates of the center city
        center_coords = self.get_city_coordinates(center_city)
        if not center_coords:
            return []
        
        center_lat, center_lng = center_coords
        radius_km = self.convert_radius_to_km(radius)
        
        # Convert km to meters for Google Maps API
        radius_meters = radius_km * 1000
        
        cities = []
        
        try:
            # Use multiple searches with different place types to get cities
            place_types = ['locality', 'administrative_area_level_3', 'sublocality']
            
            for place_type in place_types:
                # Search for places of this type within the radius
                places_result = self.gmaps.places_nearby( # type: ignore
                    location=(center_lat, center_lng),
                    radius=min(radius_meters, 50000),  # Google Maps API has max radius of 50km
                    type=place_type,
                )
                
                # Process the results
                for place in places_result.get('results', []):
                    place_lat = place['geometry']['location']['lat']
                    place_lng = place['geometry']['location']['lng']
                    
                    # Calculate actual distance
                    distance = self.calculate_distance(center_lat, center_lng, place_lat, place_lng)
                    
                    # Only include if within our specified radius
                    if distance <= radius_km:
                        city_info = {
                            'name': place['name'],
                            'distance_km': round(distance, 2),
                            'coordinates': {
                                'lat': place_lat,
                                'lng': place_lng
                            },
                            'place_id': place['place_id'],
                            'type': place_type,
                            'rating': place.get('rating', 'N/A'),
                            'vicinity': place.get('vicinity', 'N/A'),
                        }
                        

                        is_duplicate = any(
                            existing['name'] == city_info['name'] and 
                            abs(existing['coordinates']['lat'] - city_info['coordinates']['lat']) < 0.01 and
                            abs(existing['coordinates']['lng'] - city_info['coordinates']['lng']) < 0.01
                            for existing in cities
                        )
                        
                        if not is_duplicate:
                            cities.append(city_info)
                        else:
                            print(f"Skipping duplicate city: {city_info['name']}")
                    else :
                        print(f"Skipping city outside radius: {place['name']}")
            
            # Sort by distance and limit results
            cities.sort(key=lambda x: x['distance_km'])
            return cities[:max_results]
            
        except Exception as e:
            print(f"Error searching for cities: {e}")
            return []
    
    
    def get_state_abbr(self, city_name: str) -> Optional[str]:
        """
        Get the state abbreviation for a given city using Geocoding API.
        
        Args:
            city_name (str): Name of the city
            
        Returns:
            Optional[str]: State abbreviation (e.g., 'NY') or None if not found
        """
        try:
            geocode_result = self.gmaps.geocode(city_name) # type: ignore
            if geocode_result:
                for component in geocode_result[0]['address_components']:
                    if 'administrative_area_level_1' in component['types']:
                        return component['short_name']
            return None
        except Exception as e:
            print(f"Error getting state abbreviation for '{city_name}': {e}")
            return None

        

def main():
    """
    Main function to demonstrate the CityFinder functionality.
    """
    # Get API key from environment variable
    api_key = os.getenv('GOOGLE_MAPS_API_KEY')
    
    if not api_key:
        print("Error: Please set GOOGLE_MAPS_API_KEY environment variable")
        print("You can get an API key from: https://developers.google.com/maps/documentation/places/web-service/get-api-key")
        return
    
    # Create CityFinder instance
    finder = CityFinder(api_key)
    center_city = input("Enter the center city (e.g., 'New York, NY'): ")
    radius = input("Enter radius (e.g., '100 km', '50 miles'): ")
    # Example usage
    if not center_city:
        center_city = "New York, NY"
    if not radius:
        radius = "100 km"
    
    print(f"Finding cities within {radius} of {center_city}...")
    print("=" * 50)
    
    # Method 1: Using nearby search
    print("\nMethod 1: Nearby Search Results:")
    cities_nearby = finder.find_cities_in_radius(center_city, radius, max_results=10)
    
    if cities_nearby:
        for i, city in enumerate(cities_nearby, 1):
            print(f"{i}. {city['name']}")
            print(f"   Distance: {city['distance_km']} km")
            print(f"   Coordinates: {city['coordinates']['lat']:.4f}, {city['coordinates']['lng']:.4f}")
            print(f"   Type: {city['type']}")
            print("=" * 50)
    else:
        print("No cities found using nearby search.")


if __name__ == "__main__":
    main()