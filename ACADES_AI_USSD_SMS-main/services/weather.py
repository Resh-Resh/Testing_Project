def handle_weather(text, user):
    is_eng = user.language == "English"
    location = user.location if user.location else "Malawi"
    
    # Localized data for April 2026
    # We check if the user's saved location contains these key cities
    if "Lilongwe" in location:
        status = "25°C, light thunderstorm rain" if is_eng else "25°C, mvula ya mabingu"
    elif "Mzuzu" in location:
        status = "24°C, cloudy" if is_eng else "24°C, kuli mitambo"
    elif "Blantyre" in location:
        status = "27°C, sunny intervals" if is_eng else "27°C, dzuwa ndi mitambo"
    else:
        status = "25°C, scattered clouds" if is_eng else "25°C, mitambo kanyaminyama"
        
    msg = f"Weather in {location}: {status}" if is_eng else f"Nyengo ku {location}: {status}"
    
    # Using END because the user gets the info and the task is complete
    return f"END {msg}"