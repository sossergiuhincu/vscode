import MetaTrader5 as mt5
from telethon import TelegramClient, events
import asyncio

# --- КОНФИГУРАЦИЯ ---
API_ID = 20139196
API_HASH = 'ac97b1bee34930723aecb8a441c4d2bf'
SYMBOL = "XAUUSD"   
RETEST_PIPS = 6     
LOT = 0.01          
STOP_POINTS = 410   
TAKE_POINTS = 100   

active_entry_price = None

if not mt5.initialize():
    print("Ошибка: MT5 не запущен")
    quit()

# Инфо о счете при старте
acc = mt5.account_info()
if acc:
    print(f"РАБОТАЕМ НА СЧЕТЕ: {acc.login} ({'DEMO' if acc.trade_mode == mt5.ACCOUNT_TRADE_MODE_DEMO else 'REAL'})")
    print(f"БАЛАНС: {acc.balance} {acc.currency}")
else:
    quit()

client = TelegramClient('gold_boss', API_ID, API_HASH)

@client.on(events.NewMessage)
async def handler(event):
    global active_entry_price
    text = (event.message.message or "").strip().upper()
    
    if text == "GOLD (МОМЕНТ ЗАРОЖДЕНИЯ ИМПУЛЬСА)" or \
       text == "GOLD (МОМЕНТ ЗАРОЖДЕНИЯ АГРЕССИВНЫЙ ИМПУЛЬСА)":
        
        tick = mt5.symbol_info_tick(SYMBOL)
        if tick and tick.ask > 0:
            active_entry_price = tick.ask
            print(f"🎯 Цель зафиксирована: {active_entry_price}. Жду откат {RETEST_PIPS} пт.")

async def trade_monitor():
    global active_entry_price
    while True:
        if active_entry_price:
            tick = mt5.symbol_info_tick(SYMBOL)
            if tick and tick.ask > 0:
                current_price = tick.ask
                diff_pips = abs(current_price - active_entry_price) * 100
                
                if diff_pips <= RETEST_PIPS:
                    request = {
                        "action": mt5.TRADE_ACTION_DEAL,
                        "symbol": SYMBOL,
                        "volume": LOT,
                        "type": mt5.ORDER_TYPE_BUY,
                        "price": current_price,
                        "sl": current_price - (STOP_POINTS / 100),
                        "tp": current_price + (TAKE_POINTS / 100),
                        "magic": 123456,
                        "comment": "Retest Sniper",
                        "type_time": mt5.ORDER_TIME_GTC,
                        "type_filling": mt5.ORDER_FILLING_IOC,
                    }
                    res = mt5.order_send(request)
                    if res.retcode == mt5.TRADE_RETCODE_DONE:
                        print(f"💰 Сделка открыта по {current_price}")
                    active_entry_price = None
        await asyncio.sleep(0.1)

print("--- СНАЙПЕР ЗАПУЩЕН (ОЖИДАНИЕ СИГНАЛА) ---")

with client:
    client.loop.create_task(trade_monitor())
    client.run_until_disconnected()
