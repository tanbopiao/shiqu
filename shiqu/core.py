"""石渠 —— 藏书阁算子 v1

道统出处：石渠阁，西汉未央宫藏书之阁，萧何所造，藏秦之图籍。
《三辅黄图》：「石渠阁，所以藏秘书之属。」

工程映射：体系藏书阁层。图籍上架（题名、类目）、编目索引、
借阅状态（在阁/借出/逾期）、按题按类检索。借出有期，逾期可稽。

铭文：石渠秘阁，图籍攸归。
"""

from __future__ import annotations

import copy
from typing import Any, Dict, List, Optional


class ShiquError(Exception):
    """石渠算子业务异常。"""


class ShiquLibrary:
    """藏书阁：上架、编目、借阅。

    - shelve：上架图籍（同题同类视为复本，允许多册）。
    - checkout / return：借出与归还；借出有期，逾期状态可稽。
    - search：按题名或类目检索，含借阅状态。
    """

    def __init__(self, clock: Optional[Any] = None) -> None:
        self._clock = clock or (lambda: 0.0)
        self.books: List[Dict[str, Any]] = []
        self._seq = 0
        self.events: List[Dict[str, Any]] = []

    def _log(self, kind: str, detail: Dict[str, Any]) -> None:
        self.events.append({"kind": kind, "detail": detail})

    def shelve(self, title: str, category: str, copies: int = 1) -> int:
        """上架图籍，返回本次上架册数。"""
        if not title.strip() or not category.strip():
            raise ShiquError("题名与类目不可为空")
        if copies <= 0:
            raise ShiquError("上架册数须为正")
        self._seq += copies
        for _ in range(copies):
            self.books.append({"seq": self._seq, "title": title.strip(),
                               "category": category.strip(),
                               "status": "在阁", "borrower": None,
                               "due_at": None})
        self._log("shelved", {"title": title, "copies": copies})
        return copies

    def _available(self, title: str) -> Optional[Dict[str, Any]]:
        for book in self.books:
            if book["title"] == title and book["status"] == "在阁":
                return book
        return None

    def checkout(self, title: str, borrower: str, days: float = 14.0) -> float:
        """借出在阁一册，返回应还时刻。"""
        book = self._available(title)
        if book is None:
            raise ShiquError(f"《{title}》无在阁之册")
        if not borrower.strip():
            raise ShiquError("借阅人不可为空")
        book["status"] = "借出"
        book["borrower"] = borrower.strip()
        book["due_at"] = self._clock() + days
        self._log("checked_out", {"title": title, "borrower": borrower})
        return book["due_at"]

    def return_book(self, title: str) -> bool:
        """归还一册；归还逾期册返回 True 以示逾期已发生。"""
        for book in self.books:
            if book["title"] == title and book["status"] == "借出":
                overdue = self._clock() > (book["due_at"] or 0)
                book.update({"status": "在阁", "borrower": None, "due_at": None})
                self._log("returned", {"title": title, "overdue": overdue})
                return overdue
        raise ShiquError(f"《{title}》无借出之册")

    def overdue(self) -> List[Dict[str, Any]]:
        """稽查逾期未还之册。"""
        return [copy.deepcopy(b) for b in self.books
                if b["status"] == "借出" and self._clock() > (b["due_at"] or 0)]

    def search(self, title: Optional[str] = None,
               category: Optional[str] = None) -> List[Dict[str, Any]]:
        """按题名/类目检索全阁。"""
        result = []
        for book in self.books:
            if title and book["title"] != title:
                continue
            if category and book["category"] != category:
                continue
            result.append(copy.deepcopy(book))
        return result

    def ledger(self) -> List[Dict[str, Any]]:
        """导出事件留痕（只读深拷贝）。"""
        return copy.deepcopy(self.events)
