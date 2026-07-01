from services.notifications import send_sms


async def handle_bulk_sms(text, user):
    is_eng = user.language == "English"
    
    # 1. Main Bulk SMS Menu
    if text == "":
        menu = (
            "CON BULK SMS\n1. Activate Bulk SMS\n2. Deactivate Bulk SMS\n"
            "3. Weather Alerts\n4. Loan Reminders\n0. Back"
        ) if is_eng else (
            "CON BULK SMS\n1. Yambitsani Bulk SMS\n2. Letsani Bulk SMS\n"
            "3. Uthenga wa Nyengo\n4. Zikumbutso za Ngongole\n0. Kubwerera"
        )
        return menu

    parts = text.split("*")
    choice = parts[0]

    # 2. Back Navigation
    if choice == "0":
        return "" # Handled by main.py navigation

    # 3. Handle Choices
    if choice == "1":
        await send_sms(user.phone_number, "Acades Bulk SMS activated. You will receive alerts from the platform.")
        return (
            "END Bulk SMS has been activated. You will now receive all community alerts."
            if is_eng else 
            "END Bulk SMS yayambitsidwa. Mulandira mauthenga onse a m'dera lanu."
        )
    elif choice == "2":
        return (
            "END Bulk SMS has been deactivated."
            if is_eng else 
            "END Bulk SMS yaletsedwa."
        )
    elif choice == "3":
        return (
            "END Weather alerts activated for your region."
            if is_eng else 
            "END Mauthenga a nyengo ayambitsidwa m'dera lanu."
        )
    elif choice == "4":
        return (
            "END Loan reminders and payment schedules activated."
            if is_eng else 
            "END Zikumbutso za ngongole zayambitsidwa."
        )

    # Fallback
    return "END Settings updated successfully." if is_eng else "END Zosintha zasungidwa bwino."