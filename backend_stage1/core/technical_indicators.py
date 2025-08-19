from typing import List, Dict, Any
import numpy as np

class TechnicalIndicatorCalculator:
    """技术指标计算器"""
    
    @staticmethod
    def calculate_indicators(price_history: List[Dict[str, Any]]) -> Dict[str, Any]:
        """计算技术指标"""
        labels = [item['date'] for item in price_history]
        prices = [float(item['close']) for item in price_history]
        highs = [float(item['high']) for item in price_history]
        lows = [float(item['low']) for item in price_history]
        
        # 计算各种技术指标
        macd_data = TechnicalIndicatorCalculator.calculate_macd(prices)
        kdj_data = TechnicalIndicatorCalculator.calculate_kdj(highs, lows, prices)
        boll_data = TechnicalIndicatorCalculator.calculate_boll(prices)
        ma7_data = TechnicalIndicatorCalculator.calculate_ma(prices, 7)
        rsi_data = TechnicalIndicatorCalculator.calculate_rsi(prices)
        
        technical_indicators = {
            "labels": labels,
            "macd_line": macd_data["macd_line"],
            "macd_signal": macd_data["signal_line"],
            "macd_hist": macd_data["histogram"],
            "kdj_k": kdj_data["k_values"],
            "kdj_d": kdj_data["d_values"],
            "kdj_j": kdj_data["j_values"],
            "boll_upper": boll_data["upper_band"],
            "boll_middle": boll_data["middle_band"],
            "boll_lower": boll_data["lower_band"],
            "ma7": ma7_data,
            "rsi_values": rsi_data
        }
        
        return technical_indicators
    
    @staticmethod
    def calculate_rsi(prices: List[float], period: int = 14) -> List[float]:
        """计算RSI指标"""
        if len(prices) < period + 1:
            return [50] * len(prices)
        
        deltas = np.diff(prices)
        gains = np.where(deltas > 0, deltas, 0)
        losses = np.where(deltas < 0, -deltas, 0)
        
        avg_gains = np.convolve(gains, np.ones(period)/period, mode='valid')
        avg_losses = np.convolve(losses, np.ones(period)/period, mode='valid')
        
        rs = avg_gains / (avg_losses + 1e-10)
        rsi = 100 - (100 / (1 + rs))
        
        # 填充前面的值
        result = [50] * period + rsi.tolist()
        return result[:len(prices)]
    
    @staticmethod
    def calculate_macd(prices: List[float], fast_period: int = 12, slow_period: int = 26, signal_period: int = 9) -> Dict[str, List[float]]:
        """计算MACD指标"""
        if len(prices) < slow_period:
            return {
                "macd_line": [0] * len(prices),
                "signal_line": [0] * len(prices),
                "histogram": [0] * len(prices)
            }
        
        prices_array = np.array(prices)
        
        # 计算EMA
        def ema(data, period):
            alpha = 2 / (period + 1)
            ema_values = [data[0]]
            for i in range(1, len(data)):
                ema_values.append(alpha * data[i] + (1 - alpha) * ema_values[-1])
            return np.array(ema_values)
        
        ema12 = ema(prices, fast_period)
        ema26 = ema(prices, slow_period)
        macd_line = ema12 - ema26
        signal_line = ema(macd_line, signal_period)
        histogram = macd_line - signal_line
        
        return {
            "macd_line": macd_line.tolist(),
            "signal_line": signal_line.tolist(),
            "histogram": histogram.tolist()
        }
    
    @staticmethod
    def calculate_kdj(highs: List[float], lows: List[float], closes: List[float], period: int = 9) -> Dict[str, List[float]]:
        """计算KDJ指标"""
        if len(closes) < period:
            return {
                "k_values": [50] * len(closes),
                "d_values": [50] * len(closes),
                "j_values": [50] * len(closes)
            }
        
        k_values = []
        d_values = []
        j_values = []
        
        prev_k = 50
        prev_d = 50
        
        for i in range(len(closes)):
            if i < period - 1:
                k_values.append(prev_k)
                d_values.append(prev_d)
                j_values.append(3 * prev_k - 2 * prev_d)
                continue
            
            # 计算RSV
            period_highs = highs[i-period+1:i+1]
            period_lows = lows[i-period+1:i+1]
            highest = max(period_highs)
            lowest = min(period_lows)
            
            if highest == lowest:
                rsv = 50
            else:
                rsv = (closes[i] - lowest) / (highest - lowest) * 100
            
            # 计算K值
            k = (2/3) * prev_k + (1/3) * rsv
            # 计算D值
            d = (2/3) * prev_d + (1/3) * k
            # 计算J值
            j = 3 * k - 2 * d
            
            k_values.append(k)
            d_values.append(d)
            j_values.append(j)
            
            prev_k = k
            prev_d = d
        
        return {
            "k_values": k_values,
            "d_values": d_values,
            "j_values": j_values
        }
    
    @staticmethod
    def calculate_boll(prices: List[float], period: int = 20, std_dev: float = 2) -> Dict[str, List[float]]:
        """计算布林带指标"""
        if len(prices) < period:
            avg_price = sum(prices) / len(prices)
            return {
                "upper_band": [avg_price * 1.02] * len(prices),
                "middle_band": [avg_price] * len(prices),
                "lower_band": [avg_price * 0.98] * len(prices)
            }
        
        prices_array = np.array(prices)
        
        # 计算移动平均线（中轨）
        middle_band = np.convolve(prices_array, np.ones(period)/period, mode='valid')
        
        # 计算标准差
        rolling_std = []
        for i in range(period-1, len(prices)):
            window = prices_array[i-period+1:i+1]
            rolling_std.append(np.std(window))
        
        rolling_std = np.array(rolling_std)
        
        # 计算上轨和下轨
        upper_band = middle_band + std_dev * rolling_std
        lower_band = middle_band - std_dev * rolling_std
        
        # 填充前面的值
        avg_price = np.mean(prices_array[:period])
        middle_result = [avg_price] * (period-1) + middle_band.tolist()
        upper_result = [avg_price * 1.02] * (period-1) + upper_band.tolist()
        lower_result = [avg_price * 0.98] * (period-1) + lower_band.tolist()
        
        return {
            "upper_band": upper_result,
            "middle_band": middle_result,
            "lower_band": lower_result
        }
    
    @staticmethod
    def calculate_ma(prices: List[float], period: int) -> List[float]:
        """计算移动平均线"""
        if len(prices) < period:
            avg_price = sum(prices) / len(prices)
            return [avg_price] * len(prices)
        
        prices_array = np.array(prices)
        ma_values = np.convolve(prices_array, np.ones(period)/period, mode='valid')
        
        # 填充前面的值
        avg_price = np.mean(prices_array[:period])
        result = [avg_price] * (period-1) + ma_values.tolist()
        
        return result