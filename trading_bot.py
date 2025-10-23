import logging
from binance.client import Client
from binance.exceptions import BinanceAPIException
from datetime import datetime
import time

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('trading_bot.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class BasicBot:
    def __init__(self, api_key, api_secret, testnet=True):
        """Initialize the trading bot with API credentials"""
        try:
            self.client = Client(api_key, api_secret, testnet=testnet)
            if testnet:
                self.client.API_URL = 'https://testnet.binancefuture.com'
            logger.info("Trading bot initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize bot: {str(e)}")
            raise

    def get_account_balance(self):
        """Get account balance"""
        try:
            balance = self.client.futures_account_balance()
            logger.info(f"Retrieved account balance: {balance}")
            return balance
        except BinanceAPIException as e:
            logger.error(f"Binance API error getting balance: {e}")
            return None
        except Exception as e:
            logger.error(f"Error getting balance: {str(e)}")
            return None

    def place_market_order(self, symbol, side, quantity):
        """Place a market order"""
        try:
            logger.info(f"Placing market order: {side} {quantity} {symbol}")
            order = self.client.futures_create_order(
                symbol=symbol,
                side=side,
                type='MARKET',
                quantity=quantity
            )
            logger.info(f"Market order placed successfully: {order}")
            return {
                'success': True,
                'order': order,
                'message': f"Market {side} order placed successfully"
            }
        except BinanceAPIException as e:
            error_msg = f"Binance API error: {e}"
            logger.error(error_msg)
            return {'success': False, 'error': str(e)}
        except Exception as e:
            error_msg = f"Error placing market order: {str(e)}"
            logger.error(error_msg)
            return {'success': False, 'error': str(e)}

    def place_limit_order(self, symbol, side, quantity, price):
        """Place a limit order"""
        try:
            logger.info(f"Placing limit order: {side} {quantity} {symbol} at {price}")
            order = self.client.futures_create_order(
                symbol=symbol,
                side=side,
                type='LIMIT',
                timeInForce='GTC',
                quantity=quantity,
                price=price
            )
            logger.info(f"Limit order placed successfully: {order}")
            return {
                'success': True,
                'order': order,
                'message': f"Limit {side} order placed successfully"
            }
        except BinanceAPIException as e:
            error_msg = f"Binance API error: {e}"
            logger.error(error_msg)
            return {'success': False, 'error': str(e)}
        except Exception as e:
            error_msg = f"Error placing limit order: {str(e)}"
            logger.error(error_msg)
            return {'success': False, 'error': str(e)}

    def place_stop_limit_order(self, symbol, side, quantity, price, stop_price):
        """Place a stop-limit order"""
        try:
            logger.info(f"Placing stop-limit order: {side} {quantity} {symbol} at {price}, stop at {stop_price}")
            order = self.client.futures_create_order(
                symbol=symbol,
                side=side,
                type='STOP',
                timeInForce='GTC',
                quantity=quantity,
                price=price,
                stopPrice=stop_price
            )
            logger.info(f"Stop-limit order placed successfully: {order}")
            return {
                'success': True,
                'order': order,
                'message': f"Stop-limit {side} order placed successfully"
            }
        except BinanceAPIException as e:
            error_msg = f"Binance API error: {e}"
            logger.error(error_msg)
            return {'success': False, 'error': str(e)}
        except Exception as e:
            error_msg = f"Error placing stop-limit order: {str(e)}"
            logger.error(error_msg)
            return {'success': False, 'error': str(e)}

    def place_twap_order(self, symbol, side, total_quantity, intervals, duration_seconds):
        """Place TWAP (Time-Weighted Average Price) orders"""
        try:
            quantity_per_order = total_quantity / intervals
            sleep_time = duration_seconds / intervals
            results = []
            
            logger.info(f"Starting TWAP order: {side} {total_quantity} {symbol} over {intervals} intervals")
            
            for i in range(intervals):
                result = self.place_market_order(symbol, side, quantity_per_order)
                results.append(result)
                if i < intervals - 1:
                    time.sleep(sleep_time)
            
            logger.info(f"TWAP order completed: {len([r for r in results if r.get('success')])} successful orders")
            return {
                'success': True,
                'results': results,
                'message': f"TWAP order completed with {len([r for r in results if r.get('success')])}/{intervals} successful orders"
            }
        except Exception as e:
            error_msg = f"Error placing TWAP order: {str(e)}"
            logger.error(error_msg)
            return {'success': False, 'error': str(e)}

    def get_open_orders(self, symbol=None):
        """Get all open orders"""
        try:
            if symbol:
                orders = self.client.futures_get_open_orders(symbol=symbol)
            else:
                orders = self.client.futures_get_open_orders()
            logger.info(f"Retrieved {len(orders)} open orders")
            return orders
        except BinanceAPIException as e:
            logger.error(f"Binance API error getting open orders: {e}")
            return []
        except Exception as e:
            logger.error(f"Error getting open orders: {str(e)}")
            return []

    def cancel_order(self, symbol, order_id):
        """Cancel an order"""
        try:
            logger.info(f"Canceling order {order_id} for {symbol}")
            result = self.client.futures_cancel_order(symbol=symbol, orderId=order_id)
            logger.info(f"Order canceled successfully: {result}")
            return {'success': True, 'result': result}
        except BinanceAPIException as e:
            logger.error(f"Binance API error canceling order: {e}")
            return {'success': False, 'error': str(e)}
        except Exception as e:
            logger.error(f"Error canceling order: {str(e)}")
            return {'success': False, 'error': str(e)}

    def get_current_price(self, symbol):
        """Get current price for a symbol"""
        try:
            ticker = self.client.futures_symbol_ticker(symbol=symbol)
            return float(ticker['price'])
        except Exception as e:
            logger.error(f"Error getting current price: {str(e)}")
            return None

    def get_order_history(self, symbol, limit=10):
        """Get order history"""
        try:
            orders = self.client.futures_get_all_orders(symbol=symbol, limit=limit)
            logger.info(f"Retrieved {len(orders)} historical orders")
            return orders
        except Exception as e:
            logger.error(f"Error getting order history: {str(e)}")
            return []