from typing import Dict, Any

def format_signal(token_data: Dict[str, Any]) -> str:
    """
    Strictly formats the output notification for the filtering bot.
    """
    socials = token_data.get("socials", {})
    
    msg = (
        "⚡ NEW TOKEN MATCHED FILTERS\n"
        f"Token: {token_data.get('symbol', 'UNKNOWN')} / {token_data.get('name', 'UNKNOWN')}\n"
        f"Chain: {token_data.get('chain', 'unknown').upper()}\n"
        f"Contract: {token_data.get('contract', 'Unknown')}\n"
        f"Liquidity: ${token_data.get('liquidity', 0):,.2f}\n"
        f"X Followers: {socials.get('x', {}).get('followers', 'Unknown')}\n"
        f"Telegram Members: {socials.get('tg', {}).get('members', 'Unknown')}\n"
        f"Discord Members: {socials.get('discord', {}).get('members', 'Unknown')}\n"
        f"Verified: {'Yes' if token_data.get('verified') else 'No'}\n"
    )
    return msg
