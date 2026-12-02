"""Собственные проверки для КТ № 3. Каждый тест — отдельная цель."""

import unittest

from mediapolka import issue, new_state, return_loan


class StudentTests(unittest.TestCase):
    # --- Обнаруживающие причины (падают до исправления) ---

    def test_b1_r2_upper_boundary_quantity_three(self):
        # R2: 3 — допустимая верхняя граница; mic=3, выдаём ровно 3.
        state = new_state()
        result = issue(state, "mic", "3")
        self.assertTrue(result["ok"], "3 шт. при остатке 3 должны выдаваться")
        self.assertEqual(result["message"], "Выдано")
        self.assertEqual(state["stock"]["mic"], 0)
        self.assertEqual(len(state["loans"]), 1)
        self.assertEqual(state["loans"][0]["quantity"], 3)
        self.assertEqual(state["next_id"], 2)

    def test_b2_r3_insufficient_stock_rejected(self):
        # R3: 2 шт. tripod при остатке 1 — отказ, состояние без изменений.
        state = new_state()
        result = issue(state, "tripod", "2")
        self.assertFalse(result["ok"])
        self.assertEqual(result["message"], "Недостаточно оборудования")
        self.assertEqual(state["stock"]["tripod"], 1)
        self.assertEqual(state["loans"], [])
        self.assertEqual(state["next_id"], 1)

    def test_b3_r6_repeat_return_rejected(self):
        # R6: повторный возврат — ok=False, «Уже возвращено», состояние не меняется.
        state = new_state()
        issue(state, "mic", "1")                 # mic: 3 -> 2, id 1
        self.assertTrue(return_loan(state, 1)["ok"])
        self.assertEqual(state["stock"]["mic"], 3)
        second = return_loan(state, 1)
        self.assertFalse(second["ok"], "повторный возврат должен быть отклонён")
        self.assertEqual(second["message"], "Уже возвращено")
        self.assertEqual(state["stock"]["mic"], 3)
        self.assertEqual(len(state["loans"]), 1)
        self.assertEqual(state["loans"][0]["status"], "returned")

    # --- Соседние / регрессионные проверки (зелёные до и после) ---

    def test_r1_independent_states_and_positions(self):
        # R1: два new_state() независимы; выдача mic не трогает tripod/light.
        s1 = new_state()
        s2 = new_state()
        before_tripod, before_light = s1["stock"]["tripod"], s1["stock"]["light"]
        issue(s1, "mic", "1")
        self.assertEqual(s1["stock"]["mic"], 2)
        self.assertEqual(s1["stock"]["tripod"], before_tripod)
        self.assertEqual(s1["stock"]["light"], before_light)
        self.assertEqual(s2["stock"]["mic"], 3)     # s2 не затронут
        self.assertEqual(s2["loans"], [])

    def test_r2_invalid_quantities_state_unchanged(self):
        # R2: невалидные значения отклоняются, состояние и next_id не меняются;
        # R2 проверяется раньше R3 (при light=0 всё равно сообщение R2).
        state = new_state()
        for bad in ("", "abc", "1.5", "-1", "0", "4", "5"):
            r = issue(state, "light", bad)   # light=0: если бы R3 шёл раньше, было бы «Недостаточно»
            self.assertFalse(r["ok"], f"должно отклоняться: {bad!r}")
            self.assertEqual(r["message"], "Введите целое количество от 1 до 3",
                             f"сообщение R2 для {bad!r}")
        self.assertEqual(state["stock"], {"mic": 3, "tripod": 1, "light": 0})
        self.assertEqual(state["loans"], [])
        self.assertEqual(state["next_id"], 1)

    def test_r4_successful_issue_record_and_id(self):
        # R4: запись issued, ID с 1, next_id +1, отказ ID не расходует.
        state = new_state()
        r0 = issue(state, "mic", "0")             # отказ
        self.assertFalse(r0["ok"])
        self.assertEqual(state["next_id"], 1)     # ID не потрачен
        r1 = issue(state, "mic", "1")
        self.assertTrue(r1["ok"])
        self.assertEqual(r1["loan_id"], 1)
        self.assertEqual(state["loans"][0],
                         {"id": 1, "item": "mic", "quantity": 1, "status": "issued"})
        r2 = issue(state, "mic", "1")
        self.assertEqual(r2["loan_id"], 2)
        self.assertEqual(state["next_id"], 3)

    def test_r5_return_restores_stock_and_status(self):
        # R5: возврат issued увеличивает остаток, статус returned, новых записей нет.
        state = new_state()
        issue(state, "mic", "2")                  # mic: 3 -> 1
        self.assertEqual(state["stock"]["mic"], 1)
        r = return_loan(state, 1)
        self.assertTrue(r["ok"])
        self.assertEqual(r["message"], "Возвращено")
        self.assertEqual(state["stock"]["mic"], 3)
        self.assertEqual(state["loans"][0]["status"], "returned")
        self.assertEqual(len(state["loans"]), 1)

    def test_r6_unknown_id_rejected_state_unchanged(self):
        # R6: неизвестный ID — отказ, состояние без изменений.
        state = new_state()
        r = return_loan(state, 999)
        self.assertFalse(r["ok"])
        self.assertEqual(r["message"], "Выдача не найдена")
        self.assertEqual(state["stock"], {"mic": 3, "tripod": 1, "light": 0})
        self.assertEqual(state["loans"], [])
        self.assertEqual(state["next_id"], 1)


if __name__ == "__main__":
    unittest.main()
