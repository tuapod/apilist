from threading import Thread
from pystyle import Col
from colorama import Fore
from typing import Optional, Union, Callable

ResultFn = Optional[Callable[[str, bool, Optional[str]], None]]


class Handler:
    def __init__(self) -> None:
        self.sms, self.call = [], []

    def sms_api(self, func):
        self.sms.append(func)

    def send_sms(self, num: str, proxies: Optional[dict] = None, on_result: ResultFn = None):
        threads = [
            Thread(target=self.launcher, args=[func, num, proxies, on_result])
            for func in self.sms
        ]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()

    def send_call(self, num: str, proxies: Optional[dict] = None, on_result: ResultFn = None):
        threads = [
            Thread(target=self.launcher, args=[func, num, proxies, on_result])
            for func in self.call
        ]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()

    def launcher(self, func: callable, num: str, proxies: Optional[dict], on_result: ResultFn = None):
        try:
            func(num, proxies)
            print(f"{Col.green}[+]{Fore.LIGHTMAGENTA_EX} Sent {Col.light_blue}{func.__name__}")
            if on_result:
                on_result(func.__name__, True, None)
        except Exception as e:
            print(f"{Col.red}[-]{Fore.LIGHTBLACK_EX} Failed to send {Col.yellow}{func.__name__}")
            if on_result:
                on_result(func.__name__, False, str(e))

    def call_api(self, func):
        self.call.append(func)

    @property
    def sms_api_count(self):
        return len(self.sms)

    @property
    def call_api_count(self):
        return len(self.call)