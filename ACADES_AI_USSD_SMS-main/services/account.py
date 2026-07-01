async def handle_account(text, user, db):
    is_eng = user.language == "English"
    
    # Account Menu
    if text == "":
        if is_eng:
            return (
                "CON MY ACCOUNT\n1. My Profile\n2. Update Farm Size\n"
                "3. Change Main Crop\n4. District\n5. Deactivate Account\n0. Back"
            )
        else:
            return (
                "CON AKAUNTI YANGA\n1. Mbiri Yanga\n2. Sinthani Kukula kwa Munda\n"
                "3. Sinthani Mbewu Yayikulu\n4. Boma\n5. Chotsani Akaunti\n0. Kubwerera"
            )

    parts = text.split("*") # Changed to "*" to match USSD standard
    choice = parts[0]

    # 1. My Profile
    if choice == "1":
        if is_eng:
            return f"END Name: {user.name}\nLocation: {user.location}\nCrop: Maize"
        else:
            return f"END Dzina: {user.name}\nKumene muli: {user.location}\nMbewu: Chimanga"

    # 0. Back (This triggers the resolve_navigation logic in main.py)
    if choice == "0":
        return "" # main.py will handle returning to the main menu

    # Placeholder for other choices
    if choice in ["2", "3", "4", "5"]:
        return "CON This feature is coming soon to the Acades platform." if is_eng else "CON Gawoli lifika posachedwa pa Acades."

    return "END Profile updated." if is_eng else "END Mbiri yasinthidwa."