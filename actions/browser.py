import time
import platform
from typing import Dict, Any, Optional, List
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.base_action import BaseAction, ActionResult


PLAYWRIGHT_AVAILABLE = False
try:
    from playwright.sync_api import sync_playwright, Page, Browser, BrowserContext
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    pass


def get_browser_path() -> Optional[str]:
    system = platform.system()
    
    if system == "Windows":
        edge_path = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
        if os.path.exists(edge_path):
            return edge_path
        chrome_paths = [
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"
        ]
        for p in chrome_paths:
            if os.path.exists(p):
                return p
        return None
    
    elif system == "Darwin":
        chrome_path = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
        if os.path.exists(chrome_path):
            return chrome_path
        edge_path = "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"
        if os.path.exists(edge_path):
            return edge_path
        return None
    
    return None


class BrowserManager:
    _instance = None
    _playwright = None
    _browser: Optional[Browser] = None
    _context: Optional[BrowserContext] = None
    _page: Optional[Page] = None
    _pages: Dict[str, Page] = {}
    
    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance
    
    def start(self, headless: bool = False) -> bool:
        if not PLAYWRIGHT_AVAILABLE:
            return False
        
        if self._browser is not None:
            return True
        
        try:
            self._playwright = sync_playwright().start()
            browser_path = get_browser_path()
            
            launch_opts = {
                "headless": headless,
                "args": ["--start-maximized"]
            }
            
            if browser_path:
                launch_opts["executable_path"] = browser_path
            
            self._browser = self._playwright.chromium.launch(**launch_opts)
            self._context = self._browser.new_context(
                viewport={"width": 1920, "height": 1080}
            )
            self._page = self._context.new_page()
            self._pages["main"] = self._page
            return True
        except Exception as e:
            print(f"启动浏览器失败: {e}")
            return False
    
    def get_page(self, name: str = "main") -> Optional[Page]:
        if name in self._pages:
            return self._pages[name]
        return self._page
    
    def new_page(self, name: str) -> Optional[Page]:
        if self._context is None:
            return None
        page = self._context.new_page()
        self._pages[name] = page
        return page
    
    def close_page(self, name: str):
        if name in self._pages and name != "main":
            self._pages[name].close()
            del self._pages[name]
    
    def close(self):
        if self._browser:
            self._browser.close()
            self._browser = None
        if self._playwright:
            self._playwright.stop()
            self._playwright = None
        self._context = None
        self._page = None
        self._pages.clear()


class BrowserOpenAction(BaseAction):
    action_type = "browser_open"
    display_name = "浏览器打开"
    description = "启动浏览器并访问指定网址"
    
    def execute(self, context, params: Dict[str, Any]) -> ActionResult:
        if not PLAYWRIGHT_AVAILABLE:
            return ActionResult(
                success=False,
                message="Playwright未安装，请运行: pip install playwright && playwright install chromium"
            )
        
        url = params.get('url', 'about:blank')
        headless = params.get('headless', False)
        wait_time = params.get('wait_time', 3)
        
        try:
            manager = BrowserManager.get_instance()
            if not manager.start(headless):
                return ActionResult(
                    success=False,
                    message="启动浏览器失败"
                )
            
            page = manager.get_page()
            page.goto(url, timeout=30000)
            time.sleep(wait_time)
            
            return ActionResult(
                success=True,
                message=f"已打开: {url}",
                data={'url': url, 'title': page.title()}
            )
        except Exception as e:
            return ActionResult(
                success=False,
                message=f"打开浏览器失败: {str(e)}"
            )
    
    def get_required_params(self) -> list:
        return []
    
    def get_optional_params(self) -> dict:
        return {
            'url': 'about:blank',
            'headless': False,
            'wait_time': 3
        }


class BrowserClickAction(BaseAction):
    action_type = "browser_click"
    display_name = "浏览器点击"
    description = "在浏览器中点击指定元素"
    
    def execute(self, context, params: Dict[str, Any]) -> ActionResult:
        if not PLAYWRIGHT_AVAILABLE:
            return ActionResult(success=False, message="Playwright未安装")
        
        selector = params.get('selector', '')
        text = params.get('text', '')
        wait_time = params.get('wait_time', 1)
        page_name = params.get('page', 'main')
        
        try:
            manager = BrowserManager.get_instance()
            page = manager.get_page(page_name)
            
            if page is None:
                return ActionResult(success=False, message="浏览器未启动或页面不存在")
            
            if selector:
                page.click(selector, timeout=10000)
            elif text:
                page.click(f"text={text}", timeout=10000)
            else:
                return ActionResult(success=False, message="请提供selector或text参数")
            
            time.sleep(wait_time)
            
            return ActionResult(
                success=True,
                message=f"点击成功: {selector or text}"
            )
        except Exception as e:
            return ActionResult(success=False, message=f"点击失败: {str(e)}")
    
    def get_required_params(self) -> list:
        return []
    
    def get_optional_params(self) -> dict:
        return {
            'selector': '',
            'text': '',
            'wait_time': 1,
            'page': 'main'
        }


class BrowserInputAction(BaseAction):
    action_type = "browser_input"
    display_name = "浏览器输入"
    description = "在浏览器输入框中输入文本"
    
    def execute(self, context, params: Dict[str, Any]) -> ActionResult:
        if not PLAYWRIGHT_AVAILABLE:
            return ActionResult(success=False, message="Playwright未安装")
        
        selector = params.get('selector', '')
        text = params.get('text', '')
        press_enter = params.get('press_enter', False)
        wait_time = params.get('wait_time', 1)
        page_name = params.get('page', 'main')
        
        try:
            manager = BrowserManager.get_instance()
            page = manager.get_page(page_name)
            
            if page is None:
                return ActionResult(success=False, message="浏览器未启动")
            
            if selector:
                page.fill(selector, text)
            else:
                page.keyboard.type(text)
            
            if press_enter:
                page.keyboard.press('Enter')
                time.sleep(2)
            
            time.sleep(wait_time)
            
            return ActionResult(
                success=True,
                message=f"输入成功: {text[:50]}..."
            )
        except Exception as e:
            return ActionResult(success=False, message=f"输入失败: {str(e)}")
    
    def get_required_params(self) -> list:
        return ['text']
    
    def get_optional_params(self) -> dict:
        return {
            'selector': '',
            'press_enter': False,
            'wait_time': 1,
            'page': 'main'
        }


class BrowserScrollAction(BaseAction):
    action_type = "browser_scroll"
    display_name = "浏览器滚动"
    description = "在浏览器中滚动页面"
    
    def execute(self, context, params: Dict[str, Any]) -> ActionResult:
        if not PLAYWRIGHT_AVAILABLE:
            return ActionResult(success=False, message="Playwright未安装")
        
        direction = params.get('direction', 'down')
        distance = params.get('distance', 300)
        wait_time = params.get('wait_time', 0.5)
        page_name = params.get('page', 'main')
        
        try:
            manager = BrowserManager.get_instance()
            page = manager.get_page(page_name)
            
            if page is None:
                return ActionResult(success=False, message="浏览器未启动")
            
            if direction == 'down':
                page.mouse.wheel(0, distance)
            elif direction == 'up':
                page.mouse.wheel(0, -distance)
            elif direction == 'bottom':
                page.evaluate('window.scrollTo(0, document.body.scrollHeight)')
            
            time.sleep(wait_time)
            
            return ActionResult(
                success=True,
                message=f"滚动成功: {direction} {distance}px"
            )
        except Exception as e:
            return ActionResult(success=False, message=f"滚动失败: {str(e)}")
    
    def get_required_params(self) -> list:
        return []
    
    def get_optional_params(self) -> dict:
        return {
            'direction': 'down',
            'distance': 300,
            'wait_time': 0.5,
            'page': 'main'
        }


class BrowserGetUrlAction(BaseAction):
    action_type = "browser_get_url"
    display_name = "获取当前URL"
    description = "获取浏览器当前页面的真实URL"
    
    def execute(self, context, params: Dict[str, Any]) -> ActionResult:
        if not PLAYWRIGHT_AVAILABLE:
            return ActionResult(success=False, message="Playwright未安装")
        
        output_var = params.get('output_var', 'current_url')
        page_name = params.get('page', 'main')
        
        try:
            manager = BrowserManager.get_instance()
            page = manager.get_page(page_name)
            
            if page is None:
                return ActionResult(success=False, message="浏览器未启动")
            
            url = page.url
            title = page.title()
            
            if output_var:
                context.set(output_var, url)
            
            return ActionResult(
                success=True,
                message=f"当前URL: {url}",
                data={'url': url, 'title': title}
            )
        except Exception as e:
            return ActionResult(success=False, message=f"获取URL失败: {str(e)}")
    
    def get_required_params(self) -> list:
        return []
    
    def get_optional_params(self) -> dict:
        return {
            'output_var': 'current_url',
            'page': 'main'
        }


class BrowserScreenshotAction(BaseAction):
    action_type = "browser_screenshot"
    display_name = "浏览器截图"
    description = "截取浏览器当前页面"
    
    def execute(self, context, params: Dict[str, Any]) -> ActionResult:
        if not PLAYWRIGHT_AVAILABLE:
            return ActionResult(success=False, message="Playwright未安装")
        
        save_path = params.get('save_path', '')
        full_page = params.get('full_page', False)
        page_name = params.get('page', 'main')
        
        try:
            manager = BrowserManager.get_instance()
            page = manager.get_page(page_name)
            
            if page is None:
                return ActionResult(success=False, message="浏览器未启动")
            
            if not save_path:
                from datetime import datetime
                save_path = f"screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            
            page.screenshot(path=save_path, full_page=full_page)
            
            return ActionResult(
                success=True,
                message=f"截图已保存: {save_path}",
                data={'path': save_path}
            )
        except Exception as e:
            return ActionResult(success=False, message=f"截图失败: {str(e)}")
    
    def get_required_params(self) -> list:
        return []
    
    def get_optional_params(self) -> dict:
        return {
            'save_path': '',
            'full_page': False,
            'page': 'main'
        }


class BrowserWaitAction(BaseAction):
    action_type = "browser_wait"
    display_name = "浏览器等待"
    description = "等待页面加载或元素出现"
    
    def execute(self, context, params: Dict[str, Any]) -> ActionResult:
        if not PLAYWRIGHT_AVAILABLE:
            return ActionResult(success=False, message="Playwright未安装")
        
        wait_type = params.get('wait_type', 'load')
        selector = params.get('selector', '')
        timeout = params.get('timeout', 30000)
        page_name = params.get('page', 'main')
        
        try:
            manager = BrowserManager.get_instance()
            page = manager.get_page(page_name)
            
            if page is None:
                return ActionResult(success=False, message="浏览器未启动")
            
            if wait_type == 'load':
                page.wait_for_load_state('networkidle', timeout=timeout)
            elif wait_type == 'selector' and selector:
                page.wait_for_selector(selector, timeout=timeout)
            elif wait_type == 'time':
                time.sleep(float(selector) if selector else 1)
            
            return ActionResult(
                success=True,
                message=f"等待完成: {wait_type}"
            )
        except Exception as e:
            return ActionResult(success=False, message=f"等待失败: {str(e)}")
    
    def get_required_params(self) -> list:
        return []
    
    def get_optional_params(self) -> dict:
        return {
            'wait_type': 'load',
            'selector': '',
            'timeout': 30000,
            'page': 'main'
        }


class BrowserCloseAction(BaseAction):
    action_type = "browser_close"
    display_name = "关闭浏览器"
    description = "关闭浏览器并释放资源"
    
    def execute(self, context, params: Dict[str, Any]) -> ActionResult:
        try:
            manager = BrowserManager.get_instance()
            manager.close()
            
            return ActionResult(
                success=True,
                message="浏览器已关闭"
            )
        except Exception as e:
            return ActionResult(success=False, message=f"关闭失败: {str(e)}")
    
    def get_required_params(self) -> list:
        return []
    
    def get_optional_params(self) -> dict:
        return {}


class BrowserGetTextAction(BaseAction):
    action_type = "browser_get_text"
    display_name = "获取页面文字"
    description = "获取浏览器页面或元素的文字内容"
    
    def execute(self, context, params: Dict[str, Any]) -> ActionResult:
        if not PLAYWRIGHT_AVAILABLE:
            return ActionResult(success=False, message="Playwright未安装")
        
        selector = params.get('selector', '')
        output_var = params.get('output_var', 'page_text')
        page_name = params.get('page', 'main')
        
        try:
            manager = BrowserManager.get_instance()
            page = manager.get_page(page_name)
            
            if page is None:
                return ActionResult(success=False, message="浏览器未启动")
            
            if selector:
                element = page.locator(selector)
                text = element.text_content(timeout=5000)
            else:
                text = page.content()
            
            if output_var:
                context.set(output_var, text)
            
            return ActionResult(
                success=True,
                message=f"获取文字成功: {text[:100]}...",
                data={'text': text}
            )
        except Exception as e:
            return ActionResult(success=False, message=f"获取文字失败: {str(e)}")
    
    def get_required_params(self) -> list:
        return []
    
    def get_optional_params(self) -> dict:
        return {
            'selector': '',
            'output_var': 'page_text',
            'page': 'main'
        }


class BrowserGetLinksAction(BaseAction):
    action_type = "browser_get_links"
    display_name = "获取所有链接"
    description = "获取页面中所有匹配的链接"
    
    def execute(self, context, params: Dict[str, Any]) -> ActionResult:
        if not PLAYWRIGHT_AVAILABLE:
            return ActionResult(success=False, message="Playwright未安装")
        
        selector = params.get('selector', 'a')
        output_var = params.get('output_var', 'links')
        page_name = params.get('page', 'main')
        
        try:
            manager = BrowserManager.get_instance()
            page = manager.get_page(page_name)
            
            if page is None:
                return ActionResult(success=False, message="浏览器未启动")
            
            elements = page.locator(selector).all()
            links = []
            
            for el in elements:
                try:
                    href = el.get_attribute('href', timeout=1000)
                    text = el.text_content(timeout=1000)
                    if href:
                        links.append({'url': href, 'text': text or ''})
                except:
                    continue
            
            if output_var:
                context.set(output_var, links)
            
            return ActionResult(
                success=True,
                message=f"获取到 {len(links)} 个链接",
                data={'links': links, 'count': len(links)}
            )
        except Exception as e:
            return ActionResult(success=False, message=f"获取链接失败: {str(e)}")
    
    def get_required_params(self) -> list:
        return []
    
    def get_optional_params(self) -> dict:
        return {
            'selector': 'a',
            'output_var': 'links',
            'page': 'main'
        }


class BrowserClickLinkAction(BaseAction):
    action_type = "browser_click_link"
    display_name = "点击链接"
    description = "点击指定索引的链接并等待新页面"
    
    def execute(self, context, params: Dict[str, Any]) -> ActionResult:
        if not PLAYWRIGHT_AVAILABLE:
            return ActionResult(success=False, message="Playwright未安装")
        
        selector = params.get('selector', 'a')
        index = params.get('index', 0)
        wait_time = params.get('wait_time', 3)
        new_page_name = params.get('new_page_name', '')
        page_name = params.get('page', 'main')
        
        try:
            manager = BrowserManager.get_instance()
            page = manager.get_page(page_name)
            
            if page is None:
                return ActionResult(success=False, message="浏览器未启动")
            
            elements = page.locator(selector).all()
            
            if index >= len(elements):
                return ActionResult(success=False, message=f"索引 {index} 超出范围，共 {len(elements)} 个元素")
            
            element = elements[index]
            link_text = element.text_content(timeout=2000) or f"链接{index}"
            
            if new_page_name:
                with manager._context.expect_page(timeout=30000) as page_info:
                    element.click()
                new_page = page_info.value
                new_page.wait_for_load_state('networkidle', timeout=30000)
                manager._pages[new_page_name] = new_page
                real_url = new_page.url
            else:
                element.click()
                page.wait_for_load_state('networkidle', timeout=30000)
                real_url = page.url
            
            time.sleep(wait_time)
            
            return ActionResult(
                success=True,
                message=f"点击链接: {link_text[:30]}, URL: {real_url[:50]}",
                data={'url': real_url, 'text': link_text}
            )
        except Exception as e:
            return ActionResult(success=False, message=f"点击链接失败: {str(e)}")
    
    def get_required_params(self) -> list:
        return []
    
    def get_optional_params(self) -> dict:
        return {
            'selector': 'a',
            'index': 0,
            'wait_time': 3,
            'new_page_name': '',
            'page': 'main'
        }


class BrowserCountAction(BaseAction):
    action_type = "browser_count"
    display_name = "统计元素数量"
    description = "统计页面中匹配选择器的元素数量"
    
    def execute(self, context, params: Dict[str, Any]) -> ActionResult:
        if not PLAYWRIGHT_AVAILABLE:
            return ActionResult(success=False, message="Playwright未安装")
        
        selector = params.get('selector', 'a')
        output_var = params.get('output_var', 'count')
        page_name = params.get('page', 'main')
        
        try:
            manager = BrowserManager.get_instance()
            page = manager.get_page(page_name)
            
            if page is None:
                return ActionResult(success=False, message="浏览器未启动")
            
            count = page.locator(selector).count()
            
            if output_var:
                context.set(output_var, count)
            
            return ActionResult(
                success=True,
                message=f"找到 {count} 个元素",
                data={'count': count}
            )
        except Exception as e:
            return ActionResult(success=False, message=f"统计失败: {str(e)}")
    
    def get_required_params(self) -> list:
        return []
    
    def get_optional_params(self) -> dict:
        return {
            'selector': 'a',
            'output_var': 'count',
            'page': 'main'
        }


class BrowserGoBackAction(BaseAction):
    action_type = "browser_back"
    display_name = "浏览器后退"
    description = "返回上一页"
    
    def execute(self, context, params: Dict[str, Any]) -> ActionResult:
        if not PLAYWRIGHT_AVAILABLE:
            return ActionResult(success=False, message="Playwright未安装")
        
        wait_time = params.get('wait_time', 2)
        page_name = params.get('page', 'main')
        
        try:
            manager = BrowserManager.get_instance()
            page = manager.get_page(page_name)
            
            if page is None:
                return ActionResult(success=False, message="浏览器未启动")
            
            page.go_back()
            page.wait_for_load_state('networkidle', timeout=30000)
            time.sleep(wait_time)
            
            return ActionResult(
                success=True,
                message=f"已返回上一页: {page.url[:50]}"
            )
        except Exception as e:
            return ActionResult(success=False, message=f"后退失败: {str(e)}")
    
    def get_required_params(self) -> list:
        return []
    
    def get_optional_params(self) -> dict:
        return {
            'wait_time': 2,
            'page': 'main'
        }


class BrowserNewTabAction(BaseAction):
    action_type = "browser_new_tab"
    display_name = "新建标签页"
    description = "创建新标签页并访问URL"
    
    def execute(self, context, params: Dict[str, Any]) -> ActionResult:
        if not PLAYWRIGHT_AVAILABLE:
            return ActionResult(success=False, message="Playwright未安装")
        
        url = params.get('url', 'about:blank')
        tab_name = params.get('tab_name', 'new_tab')
        wait_time = params.get('wait_time', 2)
        
        try:
            manager = BrowserManager.get_instance()
            
            if manager._context is None:
                return ActionResult(success=False, message="浏览器未启动")
            
            page = manager.new_page(tab_name)
            page.goto(url, timeout=30000)
            time.sleep(wait_time)
            
            return ActionResult(
                success=True,
                message=f"新标签页已打开: {url}",
                data={'tab_name': tab_name, 'url': url}
            )
        except Exception as e:
            return ActionResult(success=False, message=f"新建标签页失败: {str(e)}")
    
    def get_required_params(self) -> list:
        return []
    
    def get_optional_params(self) -> dict:
        return {
            'url': 'about:blank',
            'tab_name': 'new_tab',
            'wait_time': 2
        }


class BrowserSwitchTabAction(BaseAction):
    action_type = "browser_switch_tab"
    display_name = "切换标签页"
    description = "切换到指定的标签页"
    
    def execute(self, context, params: Dict[str, Any]) -> ActionResult:
        if not PLAYWRIGHT_AVAILABLE:
            return ActionResult(success=False, message="Playwright未安装")
        
        tab_name = params.get('tab_name', 'main')
        
        try:
            manager = BrowserManager.get_instance()
            page = manager.get_page(tab_name)
            
            if page is None:
                return ActionResult(success=False, message=f"标签页 '{tab_name}' 不存在")
            
            page.bring_to_front()
            
            return ActionResult(
                success=True,
                message=f"已切换到标签页: {tab_name}",
                data={'tab_name': tab_name, 'url': page.url}
            )
        except Exception as e:
            return ActionResult(success=False, message=f"切换失败: {str(e)}")
    
    def get_required_params(self) -> list:
        return ['tab_name']
    
    def get_optional_params(self) -> dict:
        return {}


class BrowserCloseTabAction(BaseAction):
    action_type = "browser_close_tab"
    display_name = "关闭标签页"
    description = "关闭指定的标签页"
    
    def execute(self, context, params: Dict[str, Any]) -> ActionResult:
        if not PLAYWRIGHT_AVAILABLE:
            return ActionResult(success=False, message="Playwright未安装")
        
        tab_name = params.get('tab_name', '')
        
        try:
            manager = BrowserManager.get_instance()
            
            if tab_name and tab_name != 'main':
                manager.close_page(tab_name)
                return ActionResult(success=True, message=f"已关闭标签页: {tab_name}")
            else:
                return ActionResult(success=False, message="不能关闭主标签页，请使用browser_close关闭整个浏览器")
        except Exception as e:
            return ActionResult(success=False, message=f"关闭失败: {str(e)}")
    
    def get_required_params(self) -> list:
        return []
    
    def get_optional_params(self) -> dict:
        return {
            'tab_name': ''
        }
