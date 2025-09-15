import requests
from PyQt6.QtWidgets import QLabel, QHBoxLayout, QVBoxLayout, QWidget
from PyQt6.QtGui import QFont
from PyQt6.QtCore import Qt, QTimer

from .base_card import DraggableResizableCard

API_KEY = "b84d756d29d9574607e0571bb6f38ab6"
CITY = "London"
UNITS = "metric"


class WeatherCard(DraggableResizableCard):
    """Advanced weather display with forecast via OpenWeatherMap API - Qt Compatible."""
    
    def __init__(self, parent=None):
        super().__init__("Weather", "🌤️", parent)
        self.setup_content()
        self.update_weather()
        
        # Auto-refresh every 10 minutes
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_weather)
        self.timer.start(10 * 60 * 1000)
    
    def setup_content(self):
        self.temp_label = QLabel("--°")
        self.temp_label.setFont(QFont("Segoe UI", 48, QFont.Weight.Bold))
        self.temp_label.setStyleSheet("color: white;")
        self.temp_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        self.condition_label = QLabel("Loading...")
        self.condition_label.setFont(QFont("Segoe UI", 16))
        self.condition_label.setStyleSheet("color: rgba(255, 255, 255, 0.8);")
        self.condition_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        self.content_layout.addWidget(self.temp_label)
        self.content_layout.addWidget(self.condition_label)
        
        self.forecast_layout = QHBoxLayout()
        self.content_layout.addLayout(self.forecast_layout)
    
    def _create_forecast_day(self, day, temp, icon):
        day_widget = QWidget()
        day_layout = QVBoxLayout(day_widget)
        day_layout.setSpacing(4)
        
        day_label = QLabel(day)
        day_label.setFont(QFont("Segoe UI", 12))
        day_label.setStyleSheet("color: rgba(255, 255, 255, 0.7);")
        day_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        icon_label = QLabel(icon)
        icon_label.setFont(QFont("Segoe UI Emoji", 20))
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        temp_label = QLabel(temp)
        temp_label.setFont(QFont("Segoe UI", 11))
        temp_label.setStyleSheet("color: white;")
        temp_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        day_layout.addWidget(day_label)
        day_layout.addWidget(icon_label)
        day_layout.addWidget(temp_label)
        
        return day_widget
    
    def update_weather(self):
        try:
            # Current weather
            url_current = f"http://api.openweathermap.org/data/2.5/weather?q={CITY}&appid={API_KEY}&units={UNITS}"
            response = requests.get(url_current)
            data = response.json()
            
            current_temp = int(data["main"]["temp"])
            condition = data["weather"][0]["description"].capitalize()
            self.set_weather_data(current_temp, condition)
            
            # 3-day forecast
            url_forecast = f"http://api.openweathermap.org/data/2.5/forecast?q={CITY}&appid={API_KEY}&units={UNITS}"
            response = requests.get(url_forecast)
            forecast_json = response.json()
            
            # Clear old forecast widgets
            while self.forecast_layout.count():
                item = self.forecast_layout.takeAt(0)
                widget = item.widget()
                if widget:
                    widget.deleteLater()
            
            # Get daily forecast (simplified: take one forecast per day at 12:00)
            daily_forecast = {}
            for entry in forecast_json["list"]:
                if "12:00:00" in entry["dt_txt"]:
                    date = entry["dt_txt"].split(" ")[0]
                    temp_min = int(entry["main"]["temp_min"])
                    temp_max = int(entry["main"]["temp_max"])
                    icon = self._map_icon(entry["weather"][0]["main"])
                    daily_forecast[date] = (f"{temp_max}°/{temp_min}°", icon)
                    if len(daily_forecast) >= 3:
                        break
            
            for i, (date, (temp, icon)) in enumerate(daily_forecast.items()):
                day_widget = self._create_forecast_day(date, temp, icon)
                self.forecast_layout.addWidget(day_widget)
        
        except Exception:
            self.condition_label.setText("Weather unavailable")
    
    def set_weather_data(self, current_temp, condition):
        self.temp_label.setText(f"{current_temp}°")
        self.condition_label.setText(condition)
    
    def _map_icon(self, weather_main):
        mapping = {
            "Clear": "☀️",
            "Clouds": "☁️",
            "Rain": "🌧️",
            "Drizzle": "🌦️",
            "Thunderstorm": "⛈️",
            "Snow": "❄️",
            "Mist": "🌫️",
        }
        return mapping.get(weather_main, "🌤️")
