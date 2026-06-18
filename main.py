import random
import time
import pandas as pd
import requests


class ProtectedWBParser:

    def __init__(self):
        # Список разных User-Agent для имитации разных пользователей (Safari, Chrome, Firefox, Edge)
        self.user_agents = [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:123.0) Gecko/20100101 Firefox/123.0",
            "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36 Edg/122.0.0.0",
        ]

        # Список твоих прокси-серверов для смены IP.
        # Формат: 'протокол': 'логин:пароль@ip:порт' (или просто 'ip:порт' если без пароля)
        # ВАЖНО: Сюда нужно вставить свои рабочие прокси.
        self.proxies_pool = [
            # {"http": "http://user:password@proxy1:port", "https": "http://user:password@proxy1:port"},
            # {"http": "http://user:password@proxy2:port", "https": "http://user:password@proxy2:port"},
            # {"http": "http://user:password@proxy3:port", "https": "http://user:password@proxy3:port"},
        ]

    def _get_random_headers(self):
        """Генерирует уникальные заголовки для каждого запроса"""
        return {
            "User-Agent": random.choice(self.user_agents),
            "Accept": "*/*",
            "Accept-Language": "ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7",
            "Connection": "keep-alive",
            "Origin": "https://www.wildberries.ru",
            "Referer": "https://www.wildberries.ru/",
        }

    def _get_random_proxy(self):
        """Возвращает случайный прокси из пула, если они есть"""
        if self.proxies_pool:
            proxy = random.choice(self.proxies_pool)
            print(f"[*] Используется прокси-сервер: {proxy.get('http')}")
            return proxy
        return None

    def search_products(self, query: str, max_pages: int = 3):
        all_products = []
        print(f"[+] Старт защищенного парсинга по запросу: '{query}'")

        for page in range(1, max_pages + 1):
            print(f"[-] Сканирование страницы {page}...")

            url = f"https://search.wb.ru/exactmatch/ru/common/v7/search?ab_testing=false&appType=1&curr=rub&dest=-1257786&page={page}&query={query}&resultset=catalog&sort=popular&spp=30"

            # Каждый цикл генерируем новый User-Agent и берем новый IP (прокси)
            current_headers = self._get_random_headers()
            current_proxy = self._get_random_proxy()

            try:
                response = requests.get(
                    url,
                    headers=current_headers,
                    proxies=current_proxy,
                    timeout=12,
                )

                if response.status_code == 403:
                    print(
                        f"[!] Ошибка 403 (Бан по IP) на странице {page}. Требуется смена прокси!"
                    )
                    # В реальном софте тут можно сделать ретрай (повтор) страницы с другим прокси
                    continue

                if response.status_code != 200:
                    print(
                        f"[!] Ошибка сервера WB ({response.status_code}) на странице {page}"
                    )
                    continue

                data = response.json()
                products = data.get("data", {}).get("products", [])

                if not products:
                    print(f"[!] На странице {page} нет товаров.")
                    break

                for prod in products:
                    all_products.append({
                        "ID товара (Артикул)": prod.get("id"),
                        "Бренд": prod.get("brand"),
                        "Название": prod.get("name"),
                        "Цена (руб)": prod.get("salePriceU", 0) / 100,
                        "Рейтинг": prod.get("reviewRating"),
                        "Количество отзывов": prod.get("feedbacks"),
                        "Ссылка": f"https://www.wildberries.ru/catalog/{prod.get('id')}/detail.aspx",
                    })

                # Случайная пауза между страницами от 2 до 5 секунд (имитация чтения сайта человеком)
                delay = random.uniform(2, 5)
                print(f"[-] Пауза {delay:.2f} сек. для защиты от триггеров WB...")
                time.sleep(delay)

            except Exception as e:
                print(f"[!] Ошибка подключения на странице {page}: {e}")
                continue

        self._save_to_excel(all_products, query)

    def _save_to_excel(self, data: list, query: str):
        if not data:
            print("[!] Сбор завершен, но массив данных пуст.")
            return

        df = pd.DataFrame(data)
        filename = f"wb_protected_report_{query.replace(' ', '_')}_{int(time.time())}.xlsx"

        with pd.ExcelWriter(filename, engine="openpyxl") as writer:
            df.to_excel(writer, index=False, sheet_name="Результаты")

        print(
            f"[+] Готово! Всего спарсено карточек: {len(data)}. Данные в файле: {filename}"
        )


if __name__ == "__main__":
    parser = ProtectedWBParser()
    # Тестовый запуск
    parser.search_products(query="игровой руль", max_pages=2)
