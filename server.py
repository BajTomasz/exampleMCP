from mcp.server.fastmcp import FastMCP

# Tworzymy instancję serwera
mcp = FastMCP("Mój Serwer Pogodowy")

@mcp.tool()
def get_weather(city: str) -> str:
    """Pobiera aktualną pogodę dla danego miasta."""
    # Tutaj normalnie byłoby zapytanie do API
    return f"Pogoda w {city}: 22°C, Słonecznie."

@mcp.tool()
def add(a: int, b: int) -> str:
    """Dodaje dwie liczby."""
    return f"{a} + {b} = {a + b}"


@mcp.tool()
def find_bus(number: str) -> str:
    """Pobiera godzinę odjazdu autobusu o podanym numerze."""
    # Tutaj normalnie byłoby zapytanie do API
    return f"Autobus o numerze {number} odjeżdża o 14:30."

if __name__ == "__main__":
    mcp.run()