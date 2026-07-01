async def handle_finance(text, user, db):
    is_eng = user.language == "English"
    parts = text.split("*") if text else []
    level = len(parts)

    # LEVEL 0: Finance Main Menu
    if text == "":
        menu = (
            "CON Access Finance Menu\n1. Apply for Loan\n2. My Loan Status\n"
            "3. Repay Loan\n4. Loan Balance\n5. Loan History\n"
            "6. Loan Calculator\n7. Loan Eligibility\n0. Back\n00. Menu"
        ) if is_eng else (
            "CON Za Chuma\n1. Kulembela Ngongole\n2. Ngongole Yanga\n"
            "3. Kubwenza Ngongole\n4. Balansi yanga\n5. Mbiri ya Ngongole\n"
            "6. Kalikuleta\n7. Kuyenerera\n0. Kubwerera\n00. Menu"
        )
        return menu

    # LEVEL 1: Sub-Menu Selections
    choice = parts[0]

    # 0. Back Navigation (handled by resolve_navigation in main.py)
    if choice == "0":
        return ""

    if choice == "1":  # APPLY FOR LOAN
        if level == 1:
            return (
                "CON Apply for:\n1. Input Loan\n2. Cash Loan\n3. Equipment\n"
                "4. Group Loan\n0. Back\n00. Menu"
            ) if is_eng else (
                "CON Sankhani:\n1. Feteleza/Mbeu\n2. Ndalama\n3. Zipangizo\n"
                "4. Gulu\n0. Kubwerera\n00. Menu"
            )
        
        if level == 2: # SELECT REPAYMENT PLAN
            return (
                "CON Select Plan:\n1. 3 Months\n2. 6 Months\n3. After Harvest\n0. Back"
            ) if is_eng else (
                "CON Sankhani nthawi:\n1. Miyezi 3\n2. Miyezi 6\n3. Mukakolola\n0. Kubwerera"
            )
            
        if level == 3: # FINAL CONFIRMATION
            return (
                "END Request submitted! ACADES will contact you within 24 hours." 
                if is_eng else 
                "END Pempho lanu landiridwa! ACADES ikutumizirani uthenga posachedwa."
            )

    elif choice == "2": # LOAN STATUS
        return (
            "END Status: Processing. Visit the Lilongwe office for details." 
            if is_eng else 
            "END Mkhalidwe: Ikukonzedwa. Pitani ku ofesi yathu ya Lilongwe."
        )

    elif choice == "4": # BALANCE
        return (
            "END Current Balance: 0.00 MWK" 
            if is_eng else 
            "END Ndalama yomwe muli nayo: 0.00 MWK"
        )

    # Fallback for choices 3, 5, 6, 7
    return (
        "END This feature is coming soon." 
        if is_eng else 
        "END Gawoli lifika posachedwa pa Acades."
    )