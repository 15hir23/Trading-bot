from flask import Flask, render_template, request, jsonify
from trading_bot import BasicBot
import logging
import json

app = Flask(__name__)
bot = None

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('flask_app.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/initialize', methods=['POST'])
def initialize():
    global bot
    try:
        data = request.json
        api_key = data.get('api_key')
        api_secret = data.get('api_secret')
        
        if not api_key or not api_secret:
            return jsonify({'success': False, 'error': 'API key and secret are required'})
        
        bot = BasicBot(api_key, api_secret, testnet=True)
        logger.info("Bot initialized via API")
        return jsonify({'success': True, 'message': 'Bot initialized successfully'})
    except Exception as e:
        logger.error(f"Error initializing bot: {str(e)}")
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/balance', methods=['GET'])
def get_balance():
    global bot
    if not bot:
        return jsonify({'success': False, 'error': 'Bot not initialized'})
    
    balance = bot.get_account_balance()
    if balance:
        return jsonify({'success': True, 'balance': balance})
    return jsonify({'success': False, 'error': 'Failed to retrieve balance'})

@app.route('/api/price/<symbol>', methods=['GET'])
def get_price(symbol):
    global bot
    if not bot:
        return jsonify({'success': False, 'error': 'Bot not initialized'})
    
    price = bot.get_current_price(symbol)
    if price:
        return jsonify({'success': True, 'price': price})
    return jsonify({'success': False, 'error': 'Failed to retrieve price'})

@app.route('/api/order/market', methods=['POST'])
def place_market_order():
    global bot
    if not bot:
        return jsonify({'success': False, 'error': 'Bot not initialized'})
    
    try:
        data = request.json
        symbol = data.get('symbol')
        side = data.get('side')
        quantity = float(data.get('quantity'))
        
        result = bot.place_market_order(symbol, side, quantity)
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error placing market order: {str(e)}")
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/order/limit', methods=['POST'])
def place_limit_order():
    global bot
    if not bot:
        return jsonify({'success': False, 'error': 'Bot not initialized'})
    
    try:
        data = request.json
        symbol = data.get('symbol')
        side = data.get('side')
        quantity = float(data.get('quantity'))
        price = float(data.get('price'))
        
        result = bot.place_limit_order(symbol, side, quantity, price)
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error placing limit order: {str(e)}")
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/order/stop-limit', methods=['POST'])
def place_stop_limit_order():
    global bot
    if not bot:
        return jsonify({'success': False, 'error': 'Bot not initialized'})
    
    try:
        data = request.json
        symbol = data.get('symbol')
        side = data.get('side')
        quantity = float(data.get('quantity'))
        price = float(data.get('price'))
        stop_price = float(data.get('stop_price'))
        
        result = bot.place_stop_limit_order(symbol, side, quantity, price, stop_price)
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error placing stop-limit order: {str(e)}")
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/order/twap', methods=['POST'])
def place_twap_order():
    global bot
    if not bot:
        return jsonify({'success': False, 'error': 'Bot not initialized'})
    
    try:
        data = request.json
        symbol = data.get('symbol')
        side = data.get('side')
        quantity = float(data.get('quantity'))
        intervals = int(data.get('intervals'))
        duration = int(data.get('duration'))
        
        result = bot.place_twap_order(symbol, side, quantity, intervals, duration)
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error placing TWAP order: {str(e)}")
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/orders/open', methods=['GET'])
def get_open_orders():
    global bot
    if not bot:
        return jsonify({'success': False, 'error': 'Bot not initialized'})
    
    symbol = request.args.get('symbol')
    orders = bot.get_open_orders(symbol)
    return jsonify({'success': True, 'orders': orders})

@app.route('/api/orders/history', methods=['GET'])
def get_order_history():
    global bot
    if not bot:
        return jsonify({'success': False, 'error': 'Bot not initialized'})
    
    symbol = request.args.get('symbol', 'BTCUSDT')
    limit = int(request.args.get('limit', 10))
    orders = bot.get_order_history(symbol, limit)
    return jsonify({'success': True, 'orders': orders})

@app.route('/api/order/cancel', methods=['POST'])
def cancel_order():
    global bot
    if not bot:
        return jsonify({'success': False, 'error': 'Bot not initialized'})
    
    try:
        data = request.json
        symbol = data.get('symbol')
        order_id = data.get('order_id')
        
        result = bot.cancel_order(symbol, order_id)
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error canceling order: {str(e)}")
        return jsonify({'success': False, 'error': str(e)})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)