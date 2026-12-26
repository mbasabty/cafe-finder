import httpx
from fastapi import FastAPI, HTTPException, Query
from fastapi.staticfiles import StaticFiles

app = FastAPI(title="Cafe Finder")

OVERPASS_URL = "https://overpass-api.de/api/interpreter"
HEADERS = {"User-Agent": "cafe-finder (github.com/mbasabty/cafe-finder)"}


@app.get("/cafes")
def get_cafes(
    lat: float = -33.9249,  # central Cape Town
    lon: float = 18.4241,
    radius: int = Query(1000, ge=100, le=5000),  # metres
):
    # Overpass query: every cafe within `radius` metres of the point
    query = f"""
    [out:json][timeout:25];
    nwr["amenity"="cafe"](around:{radius},{lat},{lon});
    out center;
    """

    try:
        response = httpx.post(
            OVERPASS_URL, data={"data": query}, headers=HEADERS, timeout=30
        )
        response.raise_for_status()
    except httpx.HTTPError:
        raise HTTPException(502, "Could not reach the map data service")

    cafes = []
    for element in response.json()["elements"]:
        tags = element.get("tags", {})
        # Points have lat/lon directly; building outlines have a "center"
        position = element.get("center", element)
        cafes.append(
            {
                "name": tags.get("name", "Unnamed cafe"),
                "lat": position["lat"],
                "lon": position["lon"],
                "opening_hours": tags.get("opening_hours"),
            }
        )
    return cafes
app.mount("/", StaticFiles(directory="static", html=True))