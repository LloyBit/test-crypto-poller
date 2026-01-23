"""Async HTTP клиент для Deribit JSON-RPC (index price)."""
import aiohttp


class DeribitClient:
    """Клиент Deribit: public/get_index_price."""

    def __init__(self, base_url: str):
        self.base_url = base_url.rstrip("/")

    async def get_index_price(self, index_name: str) -> float:
        """Запрашивает index_price для index_name (например btc_usd, eth_usd)."""
        payload = {
            "jsonrpc": "2.0",
            "method": "public/get_index_price",
            "id": 1,
            "params": {"index_name": index_name},
        }
        timeout = aiohttp.ClientTimeout(total=10.0)
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.post(self.base_url, json=payload) as resp:
                resp.raise_for_status()
                data = await resp.json()
        if "error" in data:
            raise RuntimeError(f"Deribit API error: {data['error']}")
        return float(data["result"]["index_price"])
