# Weather App

Weather App is a weather application built in Python using Kivy. It is designed to be easy to use, without requiring API keys, and clearly displays current weather conditions.

## What it does

- Allows searching weather for one or more cities
- Converts city names into coordinates with Open-Meteo Geocoding
- Retrieves current weather, temperature, humidity, wind, and precipitation
- Displays a concise weather summary in a modern layout
- Caches results for 1 hour to reduce network requests

## Key features

- Multiple city search: enter multiple cities separated by commas
- No API key required
- Geocoding and weather data provided by Open-Meteo
- GUI built with Kivy
- Local cache for faster results

## Requirements

- Python 3.12 or higher
- `requests`
- `kivy`

## Installation

1. Open a terminal in the project folder `weather-app`
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Run the application

Run the command:

```bash
python src/main.py
```

## How to use

1. Start the application using the command above
2. Enter a city name in the search bar
3. To search multiple cities, separate them with commas: `Milan, Rome, Paris`
4. Press the search button
5. View the weather results on the next screen

## Project structure

```
weather-app
├── src
│   ├── main.py          # Application GUI and logic
│   └── weather_api.py   # Geocoding, Open-Meteo calls, and cache
├── requirements.txt     # Python dependencies
└── README.md            # Project documentation
```

## Technical details

- `src/weather_api.py` uses Open-Meteo for:
  - city geocoding
  - current weather
  - humidity, wind, and precipitation
  - daily forecasts
- Results are saved in `~/.weather_cache.json`
- If a city is invalid or network issues occur, the app shows a clear error message

## Notes

- No API key is needed to use the app
- The project is designed to be intuitive and easy to run
- You can extend the app by adding new features such as charts, maps, or multilingual support
