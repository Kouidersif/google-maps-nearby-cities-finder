# Google Maps City Finder

A Python application that finds cities within a specified radius of a given city using Google Maps APIs.

## Features

- **City Geocoding**: Convert city names to coordinates using Google Maps Geocoding API
- **Radius Search**: Find cities within a specified radius (supports km and miles)
- **Distance Calculation**: Accurate distance calculations using the Haversine formula
- **Duplicate Filtering**: Automatically removes duplicate results
- **Flexible Units**: Support for both kilometers and miles

## Requirements

- Python 3.7+
- Google Maps API key with the following APIs enabled:
  - Geocoding API
  - Places API

## Setup

1. **Clone or download the project files**

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Get a Google Maps API Key**:
   - Go to [Google Cloud Console](https://console.cloud.google.com/)
   - Create a new project or select an existing one
   - Enable the following APIs:
     - Geocoding API
     - Places API
   - Create credentials (API Key)
   - Optionally restrict the API key to specific APIs and IP addresses

4. **Configure Environment**:
   ```bash
   cp .env.template .env
   ```
   Edit the `.env` file and add your Google Maps API key:
   ```
   GOOGLE_MAPS_API_KEY=your_actual_api_key_here
   ```

## Usage

### Basic Usage

Run the main script:
```bash
python index.py
```


