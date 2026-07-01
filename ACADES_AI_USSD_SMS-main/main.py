import os
from sqlalchemy import select
from fastapi import FastAPI, Form, Depends, Response
from sqlalchemy.ext.asyncio import AsyncSession
from contextlib import asynccontextmanager
import models, database
from services import registration, weather, finance, ai_engine, bulk_sms, account, community
from task import process_sms_ai

# DATABASE STARTUP AUTOMATION 
@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Checking and initializing database tables...")
    try:
        from sqlalchemy.ext.asyncio import create_async_engine
        
        # Get the database URL injected by Docker Compose
        db_url = os.getenv("DATABASE_URL")
        
        if db_url:
            # Create a clean, direct async engine instance for migration
            direct_engine = create_async_engine(db_url)
            async with direct_engine.begin() as conn:
                await conn.run_sync(models.Base.metadata.create_all)
            # Clean up the engine connection pool
            await direct_engine.dispose()
            print("Database tables validated/created successfully on startup!")
        else:
            print("!!! DATABASE INITIALIZATION FAILED: DATABASE_URL environment variable not found.")
            
    except Exception as e:
        print(f"!!! DATABASE INITIALIZATION FAILED: {e}")
        
    yield
    print("Shutting down application...")


app = FastAPI(lifespan=lifespan)

@app.get("/health")
async def health_check():
    return {"status": "ok", "service": "acades-ussd"}

@app.post("/sms/incoming")
async def sms_incoming(
    id: str = Form(default=""),
    from_: str = Form(default="", alias="from"),
    to: str = Form(default=""),
    text: str = Form(default=""),
):
    if not from_ or not text:
        return Response(content="Missing required SMS fields", status_code=400, media_type="text/plain")

    payload = {"id": id, "from": from_, "to": to, "text": text}
    process_sms_ai.delay(payload)
    return Response(content="accepted", status_code=202, media_type="text/plain")

def resolve_navigation(text: str) -> str:
    if not text: return ""
    parts = text.split("*")
    stack = []
    for part in parts:
        if part == "00":
            stack = []
        elif part == "0":
            if stack: stack.pop()
        else:
            stack.append(part)
    return "*".join(stack)

@app.post("/ussd")
async def ussd_handler(
    sessionId: str = Form(None),
    phoneNumber: str = Form(None),
    networkCode: str = Form(None),
    serviceCode: str = Form(None),
    text: str = Form(default=""),
    db: AsyncSession = Depends(database.get_db)
):
    print(f"Incoming USSD Request: {phoneNumber}, text: {text}")

    try:
        # All code below MUST be indented inside the 'try' block
        clean_text = resolve_navigation(text)
        stmt = select(models.User).where(models.User.phone_number == phoneNumber)
        result = await db.execute(stmt)
        user = result.scalars().first()

        if user:
            await db.refresh(user)

        # Registration Flow
        if not user:
            res = await registration.handle_registration(clean_text, phoneNumber, db)
            return Response(content=res, media_type="text/plain")

        # Exit Logic
        if clean_text == "0":
            return Response(content="END Thank you for using Acades. Zikomo!", media_type="text/plain")

        # Main Menu
        if clean_text == "":
            is_eng = user.language == "English"
            menu = (
                "CON Welcome to Acades Menu\n1. Access Finance\n2. Weather Forecast\n3. AI Assistant\n"
                "4. Bulk SMS\n5. Change Language\n6. My Account\n0. Exit"
            ) if is_eng else (
                "CON Takulandirani ku Acades\n1. Za Chuma\n2. Za Nyengo\n3. AI Assistant\n"
                "4. Bulk SMS\n5. Sinthani Chilankhulo\n6. Akaunti Yanga\n0. Exit"
            )
            return Response(content=menu, media_type="text/plain")

        # Route to Services
        parts = clean_text.split("*")
        choice = parts[0]
        service_text = "*".join(parts[1:])
        res = "END Invalid option selected."

        if choice == "1":
            res = await finance.handle_finance(service_text, user, db)
        elif choice == "2":
            res = await weather.handle_weather(service_text, user)
        elif choice == "3":
            res = await ai_engine.handle_ai(service_text, user)
        elif choice == "4":
            res = await bulk_sms.handle_bulk_sms(service_text, user)
        elif choice == "6":
            res = await account.handle_account(service_text, user, db)
        elif choice == "7":
            res = await community.handle_community(service_text, user)

        if not (res.startswith("CON ") or res.startswith("END ")):
            res = f"CON {res}"

        return Response(content=res, media_type="text/plain")

    except Exception as e:
        # If there is a bug in the code, this will print it in your terminal
        print(f"!!! CRITICAL ERROR: {e}")
        return Response(content="END An internal error occurred. Please try again.", media_type="text/plain")