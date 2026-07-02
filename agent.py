import os
import asyncio
from datetime import datetime
from anthropic import AsyncAnthropic
from tavily import TavilyClient
from dotenv import load_dotenv

load_dotenv()

async_claude = AsyncAnthropic()
tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))
CURRENT_DATE = datetime.now().strftime("%B %d, %Y")


# ============================================================
# SUBAGENT 1: Flight Research
# ============================================================
async def flight_agent(destination, origin, dates):
    query = f"flights from {origin} to {destination} {dates} best deals"
    results = tavily.search(query=query, max_results=4)
    content = "\n".join([r["content"][:300] for r in results["results"]])

    response = await async_claude.messages.create(
        model="claude-opus-4-7",
        max_tokens=600,
        system=f"""You are a flight research specialist. Today is {CURRENT_DATE}.
Provide specific flight recommendations including airlines, typical price ranges,
best booking timing, and tips for finding deals. Be concrete and actionable.
Format with clear sections.""",
        messages=[{
            "role": "user",
            "content": f"Origin: {origin}\nDestination: {destination}\nDates: {dates}\n\nResearch:\n{content}\n\nProvide flight recommendations."
        }]
    )
    return {"category": "Flights", "icon": "✈️", "content": response.content[0].text}


# ============================================================
# SUBAGENT 2: Hotel Research
# ============================================================
async def hotel_agent(destination, dates, travelers):
    query = f"best hotels {destination} {dates} for {travelers}"
    results = tavily.search(query=query, max_results=4)
    content = "\n".join([r["content"][:300] for r in results["results"]])

    response = await async_claude.messages.create(
        model="claude-opus-4-7",
        max_tokens=600,
        system=f"""You are a hotel research specialist. Today is {CURRENT_DATE}.
Recommend 3-4 specific hotels with names, neighborhoods, price ranges,
and what makes each one a good fit. Mix budget and mid-range options.
Format with clear sections.""",
        messages=[{
            "role": "user",
            "content": f"Destination: {destination}\nDates: {dates}\nTravelers: {travelers}\n\nResearch:\n{content}\n\nProvide hotel recommendations."
        }]
    )
    return {"category": "Hotels", "icon": "🏨", "content": response.content[0].text}


# ============================================================
# SUBAGENT 3: Food & Restaurants
# ============================================================
async def food_agent(destination):
    query = f"best restaurants local food {destination} must try"
    results = tavily.search(query=query, max_results=4)
    content = "\n".join([r["content"][:300] for r in results["results"]])

    response = await async_claude.messages.create(
        model="claude-opus-4-7",
        max_tokens=600,
        system=f"""You are a food and dining specialist. Today is {CURRENT_DATE}.
Recommend specific restaurants and local dishes to try. Include a mix of
must-try iconic spots, hidden gems, and casual options. Mention price ranges
and what makes each special. Format with clear sections.""",
        messages=[{
            "role": "user",
            "content": f"Destination: {destination}\n\nResearch:\n{content}\n\nProvide food and dining recommendations."
        }]
    )
    return {"category": "Food & Dining", "icon": "🍽️", "content": response.content[0].text}


# ============================================================
# SUBAGENT 4: Activities & Attractions
# ============================================================
async def activities_agent(destination, trip_length):
    query = f"top things to do attractions {destination} must see"
    results = tavily.search(query=query, max_results=4)
    content = "\n".join([r["content"][:300] for r in results["results"]])

    response = await async_claude.messages.create(
        model="claude-opus-4-7",
        max_tokens=600,
        system=f"""You are an activities and attractions specialist. Today is {CURRENT_DATE}.
Recommend specific activities, attractions, and experiences. Mix iconic must-sees
with off-the-beaten-path gems. Include practical info like cost and time needed.
Format with clear sections.""",
        messages=[{
            "role": "user",
            "content": f"Destination: {destination}\nTrip length: {trip_length}\n\nResearch:\n{content}\n\nProvide activity recommendations."
        }]
    )
    return {"category": "Activities", "icon": "🗺️", "content": response.content[0].text}


# ============================================================
# ORCHESTRATOR
# ============================================================
async def run_orchestrator(origin, destination, dates, travelers, trip_length):
    print(f"\n🤖 Travel Itinerary Orchestrator")
    print(f"📍 {origin} → {destination}")
    print(f"📅 {dates}")
    print("=" * 60)
    print("🚀 Dispatching 4 subagents in parallel...")

    # Run all four subagents simultaneously
    flights, hotels, food, activities = await asyncio.gather(
        flight_agent(destination, origin, dates),
        hotel_agent(destination, dates, travelers),
        food_agent(destination),
        activities_agent(destination, trip_length)
    )

    print("✅ All subagents complete")
    return [flights, hotels, food, activities]


# ============================================================
# SYNTHESIS — Create unified itinerary
# ============================================================
async def synthesize_itinerary(destination, dates, trip_length, subagent_results):
    findings = "\n\n".join([
        f"### {r['icon']} {r['category']}\n{r['content']}"
        for r in subagent_results
    ])

    response = await async_claude.messages.create(
        model="claude-opus-4-7",
        max_tokens=1500,
        system=f"""You are a master travel planner. Today is {CURRENT_DATE}.
Synthesize research from your specialist subagents into a clear,
day-by-day itinerary. Be concrete and actionable.

Format:
## ✨ Your {trip_length} in {destination}

### 🎯 Trip Highlights
[3-4 bullet points of what makes this trip special]

### 📅 Day-by-Day Plan
[Specific itinerary with times, locations, and reasoning]

### 💰 Estimated Budget
[Per-person breakdown by category]

### 💡 Pro Tips
[3-4 specific practical tips for this trip]""",
        messages=[{
            "role": "user",
            "content": f"Destination: {destination}\nDates: {dates}\nLength: {trip_length}\n\nSpecialist findings:\n{findings}\n\nCreate the itinerary."
        }]
    )
    return response.content[0].text


# ============================================================
# MAIN ENTRY POINT
# ============================================================
def plan_trip(origin, destination, dates, travelers, trip_length):
    return asyncio.run(_plan_trip(origin, destination, dates, travelers, trip_length))


async def _plan_trip(origin, destination, dates, travelers, trip_length):
    subagent_results = await run_orchestrator(origin, destination, dates, travelers, trip_length)
    itinerary = await synthesize_itinerary(destination, dates, trip_length, subagent_results)
    return subagent_results, itinerary