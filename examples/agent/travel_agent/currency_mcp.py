# -*- coding: utf-8 -*-
"""A simple currency exchange MCP server."""

from mcp.server import FastMCP

# Create an MCP server
mcp = FastMCP("CurrencyExchange")

@mcp.tool()
def convert_currency(amount: float, from_currency: str, to_currency: str) -> str:
    """
    Convert currency from one to another.
    
    Args:
        amount (float): The amount of money to convert.
        from_currency (str): The currency code to convert from (e.g., USD, EUR, CNY).
        to_currency (str): The currency code to convert to (e.g., USD, EUR, CNY).
        
    Returns:
        str: The converted amount with currency symbol.
    """
    # Mock exchange rates (base is USD)
    rates = {
        "USD": 1.0,
        "EUR": 0.92,
        "CNY": 7.23,
        "JPY": 150.0,
        "GBP": 0.79
    }
    
    from_rate = rates.get(from_currency.upper())
    to_rate = rates.get(to_currency.upper())
    
    if from_rate is None:
        return f"Error: Unsupported currency {from_currency}"
    if to_rate is None:
        return f"Error: Unsupported currency {to_currency}"
        
    # Convert to USD first, then to target currency
    amount_in_usd = amount / from_rate
    converted_amount = amount_in_usd * to_rate
    
    return f"{amount} {from_currency.upper()} = {converted_amount:.2f} {to_currency.upper()}"

if __name__ == "__main__":
    # Run as a stdio server
    mcp.run(transport="stdio")
