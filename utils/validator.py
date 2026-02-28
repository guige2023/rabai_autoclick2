import pyautogui
from typing import Any, Tuple, Optional, List


class ValidationError(Exception):
    def __init__(self, message: str, field: str = ""):
        self.message = message
        self.field = field
        super().__init__(self.message)


class Validator:
    
    @staticmethod
    def validate_coordinates(x: Any, y: Any, allow_negative: bool = False) -> Tuple[int, int]:
        try:
            x = int(x)
            y = int(y)
        except (TypeError, ValueError):
            raise ValidationError(f"坐标必须是整数: x={x}, y={y}", "coordinates")
        
        screen_width, screen_height = pyautogui.size()
        
        if not allow_negative:
            if x < 0 or y < 0:
                raise ValidationError(f"坐标不能为负数: x={x}, y={y}", "coordinates")
        
        if x > screen_width or y > screen_height:
            raise ValidationError(
                f"坐标超出屏幕范围: ({x}, {y}), 屏幕大小: ({screen_width}, {screen_height})",
                "coordinates"
            )
        
        return (x, y)
    
    @staticmethod
    def validate_region(region: Any) -> Tuple[int, int, int, int]:
        if not isinstance(region, (tuple, list)) or len(region) != 4:
            raise ValidationError(f"区域必须是4个元素的元组或列表: {region}", "region")
        
        x, y, w, h = region
        
        try:
            x = int(x)
            y = int(y)
            w = int(w)
            h = int(h)
        except (TypeError, ValueError):
            raise ValidationError(f"区域参数必须是整数: {region}", "region")
        
        if w <= 0 or h <= 0:
            raise ValidationError(f"区域宽高必须大于0: width={w}, height={h}", "region")
        
        screen_width, screen_height = pyautogui.size()
        
        if x < 0 or y < 0:
            raise ValidationError(f"区域起点不能为负数: x={x}, y={y}", "region")
        
        if x + w > screen_width or y + h > screen_height:
            raise ValidationError(
                f"区域超出屏幕范围: ({x}, {y}, {w}x{h}), 屏幕大小: ({screen_width}, {screen_height})",
                "region"
            )
        
        return (x, y, w, h)
    
    @staticmethod
    def validate_interval(seconds: Any, min_val: float = 0, max_val: float = 3600) -> float:
        try:
            seconds = float(seconds)
        except (TypeError, ValueError):
            raise ValidationError(f"间隔时间必须是数字: {seconds}", "interval")
        
        if seconds < min_val or seconds > max_val:
            raise ValidationError(
                f"间隔时间必须在 {min_val} 到 {max_val} 秒之间: {seconds}",
                "interval"
            )
        
        return seconds
    
    @staticmethod
    def validate_confidence(confidence: Any) -> float:
        try:
            confidence = float(confidence)
        except (TypeError, ValueError):
            raise ValidationError(f"置信度必须是数字: {confidence}", "confidence")
        
        if not 0 <= confidence <= 1:
            raise ValidationError(f"置信度必须在0到1之间: {confidence}", "confidence")
        
        return confidence
    
    @staticmethod
    def validate_click_count(count: Any, max_count: int = 100) -> int:
        try:
            count = int(count)
        except (TypeError, ValueError):
            raise ValidationError(f"点击次数必须是整数: {count}", "clicks")
        
        if count < 1 or count > max_count:
            raise ValidationError(f"点击次数必须在1到{max_count}之间: {count}", "clicks")
        
        return count
    
    @staticmethod
    def validate_mouse_button(button: str) -> str:
        valid_buttons = ['left', 'right', 'middle']
        
        if button.lower() not in valid_buttons:
            raise ValidationError(
                f"鼠标按钮必须是 {valid_buttons} 之一: {button}",
                "button"
            )
        
        return button.lower()
    
    @staticmethod
    def validate_scroll_direction(direction: str) -> str:
        valid_directions = ['up', 'down']
        
        if direction.lower() not in valid_directions:
            raise ValidationError(
                f"滚动方向必须是 {valid_directions} 之一: {direction}",
                "direction"
            )
        
        return direction.lower()
    
    @staticmethod
    def validate_file_path(path: str, must_exist: bool = True) -> str:
        import os
        
        if not path:
            raise ValidationError("文件路径不能为空", "file_path")
        
        if must_exist and not os.path.exists(path):
            raise ValidationError(f"文件不存在: {path}", "file_path")
        
        return path
    
    @staticmethod
    def validate_url(url: str) -> str:
        if not url:
            raise ValidationError("URL不能为空", "url")
        
        if not url.startswith(('http://', 'https://', 'about:')):
            raise ValidationError(f"URL格式无效: {url}", "url")
        
        return url
    
    @staticmethod
    def validate_selector(selector: str) -> str:
        if not selector:
            raise ValidationError("选择器不能为空", "selector")
        
        return selector.strip()
    
    @staticmethod
    def validate_text(text: str, max_length: int = 10000) -> str:
        if text is None:
            return ""
        
        if len(text) > max_length:
            raise ValidationError(f"文本长度超过限制 ({max_length}): {len(text)}", "text")
        
        return text
    
    @staticmethod
    def validate_index(index: Any, max_val: int) -> int:
        try:
            index = int(index)
        except (TypeError, ValueError):
            raise ValidationError(f"索引必须是整数: {index}", "index")
        
        if index < 0 or index >= max_val:
            raise ValidationError(f"索引超出范围: {index} (0-{max_val-1})", "index")
        
        return index
    
    @staticmethod
    def validate_loop_count(count: Any, max_count: int = 10000) -> int:
        try:
            count = int(count)
        except (TypeError, ValueError):
            raise ValidationError(f"循环次数必须是整数: {count}", "loop_count")
        
        if count < 1 or count > max_count:
            raise ValidationError(f"循环次数必须在1到{max_count}之间: {count}", "loop_count")
        
        return count


def safe_validate(validator_func, *args, default=None, **kwargs):
    try:
        return validator_func(*args, **kwargs)
    except ValidationError:
        return default
