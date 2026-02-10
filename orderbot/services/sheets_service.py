import gspread
import logging
import asyncio
from datetime import datetime
from config import config

logger = logging.getLogger(__name__)

class GoogleSheetsService:
    def __init__(self):
        self.gc = None
        self.sh = None
        self.connect()

    def connect(self):
        """Подключение к Google Sheets API"""
        try:
            self.gc = gspread.service_account(filename='google_creds.json')
            self.sh = self.gc.open_by_key(config.SPREADSHEET_ID)
            logger.info("✅ Google Sheets Connected Successfully")
        except Exception as e:
            logger.error(f"❌ Google Sheets Connection Failed: {e}")
            self.sh = None

    def _append_to_sheet(self, worksheet_name: str, row_data: list):
        """Внутренний метод для безопасной записи строки с переподключением"""
        try:
            if not self.sh:
                self.connect()
            
            try:
                worksheet = self.sh.worksheet(worksheet_name)
            except gspread.WorksheetNotFound:
                logger.warning(f"Лист {worksheet_name} не найден. Использую первый лист.")
                worksheet = self.sh.get_worksheet(0)
            except Exception:
                # Если ошибка связи при выборе листа, пробуем переподключиться
                self.connect()
                worksheet = self.sh.worksheet(worksheet_name)

            worksheet.append_row(row_data)
            
        except Exception as e:
            logger.error(f"Error appending to {worksheet_name}: {e}")
            # Последняя попытка реанимации соединения
            try:
                self.connect()
                if self.sh:
                    self.sh.worksheet(worksheet_name).append_row(row_data)
            except Exception as critical_e: 
                logger.critical(f"Critical Google Sheets Error: {critical_e}")

    # ==========================================
    # 1. МОДУЛЬ ЗАКУПОК (ERP A-O)
    # ==========================================
    async def add_internal_order(self, oid, uid, uname, cat, sup, item, qty, price, currency, delivery, link):
        """Запись заявки в таблицу (15 столбцов)"""
        
        # --- ЛОГИКА РАСЧЕТА СУММЫ (Исправление .0) ---
        try:
            qty_float = float(qty)
            price_float = float(price)
            total_val = qty_float * price_float

            # Если число целое (например 13442.0), делаем его int (13442)
            if total_val.is_integer():
                total = str(int(total_val))
            else:
                # Если есть копейки, оставляем как есть
                total = str(total_val)
        except Exception:
            total = "0"
        # ---------------------------------------------

        row = [
            str(oid),                                       # A: ID Заявки
            datetime.now().strftime("%d.%m.%Y %H:%M"),      # B: Дата и время
            f"{uid} | @{uname}",                            # C: Инициатор
            str(cat),                                       # D: Категория
            str(item),                                      # E: Описание
            str(qty),                                       # F: Количество
            str(price),                                     # G: Цена за ед.
            str(currency),                                  # H: Валюта
            str(total),                                     # I: Итого (ЧИСТОЕ ЧИСЛО)
            str(sup),                                       # J: Поставщик
            "ДА" if delivery else "НЕТ",                    # K: Доставка
            str(link) if link else "-",                     # L: Ссылка/Фото
            "pending",                                      # M: Статус
            "-",                                            # N: Утвердил
            "-"                                             # O: Комментарий
        ]
        # Отправляем в отдельном потоке, чтобы не блокировать бота
        await asyncio.to_thread(self._append_to_sheet, "Purchases", row)

    # ==========================================
    # ОБНОВЛЕНИЕ СТАТУСА
    # ==========================================
    async def update_order_status(self, order_id: str, new_status: str, admin_name: str = "-", comment: str = "-"):
        """
        Обновляет статус (M), Имя админа (N) и Комментарий (O)
        """
        def _sync_update():
            try:
                if not self.sh: self.connect()
                ws = self.sh.worksheet("Purchases")
                
                # Ищем ID в колонке A (1)
                cell = ws.find(str(order_id), in_column=1)
                if cell:
                    # M=13 (Статус), N=14 (Админ), O=15 (Комментарий)
                    # Обновляем ячейки
                    ws.update_cell(cell.row, 13, new_status)
                    ws.update_cell(cell.row, 14, admin_name)
                    ws.update_cell(cell.row, 15, comment)
                    logger.info(f"✅ Order {order_id} updated in Sheets")
                    return True
                return False
            except Exception as e:
                logger.error(f"❌ Update Sheets Status Error: {e}")
                # Попытка реконнекта
                try:
                    self.connect()
                    ws = self.sh.worksheet("Purchases")
                    cell = ws.find(str(order_id), in_column=1)
                    if cell:
                        ws.update_cell(cell.row, 13, new_status)
                        ws.update_cell(cell.row, 14, admin_name)
                        ws.update_cell(cell.row, 15, comment)
                        return True
                except:
                    pass
                return False

        await asyncio.to_thread(_sync_update)

    # ==========================================
    # ОСТАЛЬНЫЕ МОДУЛИ
    # ==========================================
    async def add_shop_order(self, order_id, user_id, items_summary, total_price, payment_method, location, source):
        row = [str(order_id), datetime.now().strftime("%d.%m.%Y %H:%M"), str(user_id), str(items_summary), str(total_price), str(payment_method), str(location), str(source), "new"]
        await asyncio.to_thread(self._append_to_sheet, "Orders", row)

    async def add_lead(self, user_id, username, phone, request_text, source="bot"):
        row = [datetime.now().strftime("%d.%m.%Y %H:%M"), str(user_id), f"@{username}" if username else "-", str(phone), str(request_text), str(source), "new"]
        await asyncio.to_thread(self._append_to_sheet, "Leads", row)

sheets_service = GoogleSheetsService()