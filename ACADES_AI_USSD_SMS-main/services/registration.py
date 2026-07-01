import models

async def handle_registration(text, phone, db):
    # Initial Language Selection
    if text == "":
        return "CON Takulandirani ku Acades / Welcome to Acades\n1. English\n2. Chichewa"
    
    inputs = text.split("*")
    step = len(inputs)
    is_eng = inputs[0] == "1"

    # Step 1: Language selected, ask for Full Name
    if step == 1:
        return "CON Enter Your Full Name:" if is_eng else "CON Lembani Dzina lanu lonse:"
    
    # Step 2: Name received, ask for Location
    elif step == 2:
        return "CON Enter Your Location (District/Village):" if is_eng else "CON Lembani Kumene mumakhala (Boma/Mudzi):"
    
    # Step 3: Location received, ask for Age
    elif step == 3:
        return "CON Enter Your Age:" if is_eng else "CON Lembani zaka zanu:"
    
    # Step 4: Age received, Save User and End Session
    elif step == 4:
        try:
            lang = "English" if is_eng else "Chichewa"
            # Ensure age is a valid integer to prevent crashes
            user_age = int(inputs[3]) if inputs[3].isdigit() else 0
            
            new_user = models.User(
                phone_number=phone, 
                name=inputs[1], 
                location=inputs[2], 
                age=user_age, 
                language=lang
            )
            db.add(new_user)
            await db.commit()
            
            return (
                "END Success! Registration complete. Please dial *384*43333# again to start." 
                if lang == "English" else 
                "END Zikomo! Mwambiridwa bwino. Chonde imbani *384*43333# kuti muyambe."
            )
        except Exception as e:
            await db.rollback()
            return "END Error saving your profile. Please try again later." if is_eng else "END Cholakwika chachitika. Chonde yesaniso pambuyo pake."

async def change_language(user, db):
    new_lang = "Chichewa" if user.language == "English" else "English"
    user.language = new_lang
    await db.commit()
    
    if new_lang == "Chichewa":
        return "END Chilankhulo chasinthidwa kukhala Chichewa."
    return f"END Language changed to {new_lang}."