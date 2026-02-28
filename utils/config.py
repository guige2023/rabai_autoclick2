import json
import os
from typing import Dict, Any, Optional
from pathlib import Path


DEFAULT_CONFIG = {
    "window": {
        "width": 1200,
        "height": 800,
        "x": 100,
        "y": 100,
        "always_on_top": False
    },
    "hotkeys": {
        "run": "f6",
        "stop": "f9",
        "pause": "f7"
    },
    "browser": {
        "headless": False,
        "timeout": 30000,
        "wait_time": 3
    },
    "ocr": {
        "preprocess_mode": "auto",
        "retry_count": 3,
        "det_limit_side_len": 1280
    },
    "loop": {
        "count": 1,
        "interval": 1.0
    },
    "memory": {
        "auto_optimize": True,
        "cleanup_interval": 60,
        "max_cache_size": 30
    },
    "logging": {
        "level": "INFO",
        "file_enabled": True,
        "console_enabled": True
    }
}


class ConfigManager:
    _instance = None
    _config: Dict[str, Any] = {}
    _config_path: str = ""
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        self._initialized = True
        self._config_path = self._get_config_path()
        self._config = self._load_config()
    
    def _get_config_path(self) -> str:
        config_dir = Path.home() / ".rabai_autoclick"
        config_dir.mkdir(parents=True, exist_ok=True)
        return str(config_dir / "config.json")
    
    def _load_config(self) -> Dict[str, Any]:
        if os.path.exists(self._config_path):
            try:
                with open(self._config_path, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                return self._merge_config(DEFAULT_CONFIG, config)
            except Exception:
                return DEFAULT_CONFIG.copy()
        return DEFAULT_CONFIG.copy()
    
    def _merge_config(self, default: Dict, user: Dict) -> Dict:
        result = default.copy()
        for key, value in user.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = self._merge_config(result[key], value)
            else:
                result[key] = value
        return result
    
    def save(self) -> bool:
        try:
            with open(self._config_path, 'w', encoding='utf-8') as f:
                json.dump(self._config, f, indent=4, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"保存配置失败: {e}")
            return False
    
    def get(self, key: str, default: Any = None) -> Any:
        keys = key.split('.')
        value = self._config
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        return value
    
    def set(self, key: str, value: Any) -> None:
        keys = key.split('.')
        config = self._config
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        config[keys[-1]] = value
    
    def get_all(self) -> Dict[str, Any]:
        return self._config.copy()
    
    def reset(self) -> None:
        self._config = DEFAULT_CONFIG.copy()
        self.save()
    
    def get_window_geometry(self) -> Dict[str, int]:
        return self.get('window', DEFAULT_CONFIG['window'])
    
    def set_window_geometry(self, x: int, y: int, width: int, height: int) -> None:
        self.set('window.x', x)
        self.set('window.y', y)
        self.set('window.width', width)
        self.set('window.height', height)
        self.save()
    
    def get_hotkeys(self) -> Dict[str, str]:
        return self.get('hotkeys', DEFAULT_CONFIG['hotkeys'])
    
    def set_hotkey(self, action: str, key: str) -> None:
        self.set(f'hotkeys.{action}', key)
        self.save()


config_manager = ConfigManager()
