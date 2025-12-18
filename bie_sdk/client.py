import os
import json
import time
from typing import Callable, Optional

try:
    import requests
except Exception:
    requests = None

try:
    import websocket  # websocket-client
except Exception:
    websocket = None


class BieClient:
    def __init__(self, base_url: Optional[str] = None):
        self.base_url = base_url or os.environ.get('BIE_API_URL', 'http://https://api.bie.ai/api/api')
        if requests is None:
            raise RuntimeError('requests library is required')

    # ===== Accounts =====
    def create_account(self, address: str, initial_balance: str = '0'):
        return self._post('/account/create', {
            'address': address,
            'initial_balance': initial_balance,
        })

    def get_balance(self, address: str):
        return self._get(f'/account/balance/{address}')

    def get_account(self, address: str):
        return self._get(f'/account/{address}')

    def transfer(self, from_addr: str, to_addr: str, amount: str, signature: str, public_key: str):
        return self._post('/account/transfer', {
            'from': from_addr,
            'to': to_addr,
            'amount': amount,
            'signature': signature,
            'public_key': public_key,
        })

    # ===== Orderbook =====
    def create_order(self, payload: dict):
        return self._post('/orderbook/create', payload)

    def cancel_order(self, order_id: int, trader: str):
        return self._post('/orderbook/cancel', {'order_id': order_id, 'trader': trader})

    def get_orderbook(self, base: str, quote: str, depth: int = 20):
        return self._get(f'/orderbook/depth?base={base}&quote={quote}&depth={depth}')

    def get_trades(self, base: str, quote: str, limit: int = 50):
        return self._get(f'/orderbook/trades?base={base}&quote={quote}&limit={limit}')

    # ===== Derivatives =====
    def update_margin(self, trader: str, amount: str):
        return self._post('/derivatives/margin', {'trader': trader, 'amount': amount})

    def open_position(self, payload: dict):
        return self._post('/derivatives/position/open', payload)

    def close_position(self, trader: str, position_id: int, price: str, timestamp: Optional[int] = None):
        return self._post('/derivatives/position/close', {
            'trader': trader,
            'position_id': position_id,
            'price': price,
            'timestamp': timestamp or int(time.time() * 1000),
        })

    def get_position(self, position_id: int):
        return self._get(f'/derivatives/position/{position_id}')

    def get_margin_account(self, trader: str):
        return self._get(f'/derivatives/margin/{trader}')

    def get_positions(self, trader: str):
        return self._get(f'/derivatives/positions/{trader}')

    # ===== Oracle =====
    def submit_price(self, symbol: str, price: str, oracle: str, signature: str, timestamp: Optional[int] = None):
        return self._post('/oracle/price', {
            'symbol': symbol,
            'price': price,
            'timestamp': timestamp or int(time.time() * 1000),
            'oracle': oracle,
            'signature': signature,
        })

    def get_price(self, symbol: str):
        return self._get(f'/oracle/price/{symbol}')

    # ===== Blocks & Tx =====
    def get_block(self, height: int):
        return self._get(f'/block/{height}')

    def get_latest_block(self):
        return self._get('/block/latest')

    # ===== WS Subscriptions =====
    def subscribe_prices(self, on_message: Callable[[dict], None]):
        if websocket is None:
            raise RuntimeError('websocket-client library is required for subscriptions')
        url = self.base_url.replace('http://', 'ws://').replace('https://', 'wss://') + '/ws/prices'
        ws = websocket.WebSocketApp(url,
            on_message=lambda _ws, msg: self._safe_json(msg, on_message))
        ws.run_forever()

    # ===== Internal =====
    def _get(self, path: str):
        resp = requests.get(self.base_url + path)
        resp.raise_for_status()
        return resp.json()

    def _post(self, path: str, body: dict):
        resp = requests.post(self.base_url + path, json=body)
        resp.raise_for_status()
        return resp.json()

    @staticmethod
    def _safe_json(msg: str, cb: Callable[[dict], None]):
        try:
            data = json.loads(msg)
            cb(data)
        except Exception:
            pass


if __name__ == '__main__':
    client = BieClient()
    latest = client.get_latest_block()
    print('Latest block:', latest)