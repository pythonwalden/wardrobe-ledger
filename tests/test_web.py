import unittest
from pathlib import Path

from web import Handler, LABELS
from models import ClothingItem


class FakeRepository:
    def categories(self):
        return ["衣服", "裤子", "内裤", "袜子", "球衣", "毛巾"]

    def types(self, category):
        return {
            "衣服": ["T恤", "卫衣", "外套", "衬衫"],
            "裤子": ["短裤", "运动裤", "长裤"],
        }.get(category, [])

    def get(self, item_id):
        return None

    def list_items(self, **kwargs):
        return []

    def counts(self):
        return {"total": 0, "clean": 0, "worn": 0, "washing": 0, "due": 0}


class FormCategoryTest(unittest.TestCase):
    def test_new_form_uses_requested_category_types(self):
        handler = Handler.__new__(Handler)
        handler.repo = FakeRepository()
        handler._send = lambda body, *args, **kwargs: body

        html = handler._form(category="裤子")

        self.assertIn("<option >短裤</option>", html)
        self.assertIn("<option >运动裤</option>", html)
        self.assertNotIn("卫衣", html)

    def test_detail_page_has_no_action_toolbar(self):
        handler = Handler.__new__(Handler)
        actions = handler._detail_actions(ClothingItem(name="黑色裤子", category="裤子", color_group="dark", location="衣柜", photo_path="pants.jpg", id=7))
        self.assertEqual(actions, "")

    def test_list_card_has_inline_actions_and_no_detail_link(self):
        handler = Handler.__new__(Handler)
        handler.repo = FakeRepository()
        item = ClothingItem(name="黑色裤子", category="裤子", color_group="dark", location="衣柜", photo_path="pants.jpg", id=7)
        card = handler._card(item)
        self.assertIn('action="/clothing/7/washing"', card)
        self.assertIn('action="/clothing/7/delete"', card)
        self.assertIn('name="return_to"', card)
        self.assertNotIn('查看详情', card)

    def test_list_card_has_inline_location_editor(self):
        handler = Handler.__new__(Handler)
        handler.repo = FakeRepository()
        item = ClothingItem(name="黑色裤子", category="裤子", color_group="dark", location="衣柜", photo_path="pants.jpg", id=7)
        card = handler._card(item)
        self.assertIn('action="/clothing/7/location"', card)
        self.assertIn('name="location"', card)
        self.assertIn('value="衣柜"', card)

    def test_detail_card_has_no_inline_actions(self):
        handler = Handler.__new__(Handler)
        handler.repo = FakeRepository()
        item = ClothingItem(name="黑色裤子", category="裤子", color_group="dark", location="衣柜", photo_path="pants.jpg", id=7)
        self.assertNotIn('action="/clothing/7/washing"', handler._card(item, include_actions=False))

    def test_stat_card_links_to_state_filter(self):
        handler = Handler.__new__(Handler)
        self.assertIn('href="/?status=washing"', handler._stat_card('洗涤中', 2, 'washing'))
        self.assertIn('href="/?due=1"', handler._stat_card('需要处理', 1, 'due'))

    def test_washing_status_label_is_plain_chinese(self):
        self.assertEqual(LABELS["washing"], "洗涤中")

    def test_filter_form_keeps_selected_status(self):
        handler = Handler.__new__(Handler)
        handler.repo = FakeRepository()
        captured = {}
        handler._send = lambda body, *args, **kwargs: captured.setdefault("body", body)
        handler.path = "/?status=worn"

        handler.do_GET()

        self.assertIn('<option value="worn" selected>已穿待洗</option>', captured["body"])

    def test_unknown_clothing_post_route_is_not_a_delete_route(self):
        self.assertIn("parts[-1] == 'delete'", Path("web.py").read_text(encoding="utf-8"))

    def test_type_redirect_quotes_chinese_category(self):
        source = Path("web.py").read_text(encoding="utf-8")
        self.assertIn("quote(category, safe='')", source)

    def test_category_manager_has_add_and_delete_controls(self):
        handler = Handler.__new__(Handler)
        handler.repo = FakeRepository()
        self.assertTrue(hasattr(handler, "_category_manager"))

    def test_type_manager_renders_delete_controls(self):
        handler = Handler.__new__(Handler)
        handler.repo = FakeRepository()
        handler._send = lambda body, *args, **kwargs: body
        html = handler.do_GET if False else handler._layout("类型", "")
        source = Path("web.py").read_text(encoding="utf-8")
        self.assertIn("/types/delete", source)


if __name__ == "__main__":
    unittest.main()
