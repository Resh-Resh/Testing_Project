async def handle_community(text, user):
    is_eng = user.language == "English"
    
    # 1. Main Community Menu
    if text == "":
        menu = (
            "CON COMMUNITY\n1. Join a Group\n2. Create a Group\n"
            "3. My Group\n4. Leave Group\n5. Group Loan\n0. Back"
        ) if is_eng else (
            "CON CHIKULUPIRIRO\n1. Lowani mu Gulu\n2. Pangani Gulu\n"
            "3. Gulu Langa\n4. Tulukani m'Gulu\n5. Ngongole ya Gulu\n0. Kubwerera"
        )
        return menu

    parts = text.split("*")
    choice = parts[0]

    # 2. Back Navigation
    if choice == "0":
        return "" # Handled by main.py navigation logic

    # 3. Choice 1: Join Group (Needs input for Group Name/ID)
    if choice == "1":
        if len(parts) > 1:
            group_id = parts[1]
            return (
                f"END Request sent to admin of Group {group_id}." 
                if is_eng else 
                f"END Pempho lanu latumizidwa kwa mtsogoleri wa Gulu {group_id}."
            )
        return (
            "CON Enter Group ID to join:" 
            if is_eng else 
            "CON Lembani nambala ya Gulu:"
        )

    # 4. Choice 5: Group Loan
    elif choice == "5":
        return (
            "END Your group eligibility for a loan is being reviewed. ACADES will SMS you."
            if is_eng else 
            "END Gulu lanu likuunikidwa ngati lingathe kutenga ngongole. ACADES ikutumizirani uthenga."
        )

    # Fallback for other choices
    return (
        "END Request sent to group admin." 
        if is_eng else 
        "END Pempho lanu latumizidwa kwa mtsogoleri."
    )