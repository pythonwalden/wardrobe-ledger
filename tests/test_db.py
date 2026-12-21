import tempfile
import unittest
from datetime import date
from db import ClothingRepository
from models import ClothingItem

class DbTest(unittest.TestCase):
    def test_create_filter_update_delete(self):
        with tempfile.TemporaryDirectory() as d:
            repo=ClothingRepository(f'{d}/x.db')
            item=ClothingItem(name='黑色球衣',category='球衣',color_group='dark',location='衣柜',status='worn',wear_count=2,reminder_threshold=2,photo_path='x.jpg')
            repo.create(item); self.assertEqual(repo.list_items(category='球衣',color_group='dark',query='球')[0].name,'黑色球衣')
            item.location='书包'; repo.update(item); self.assertEqual(repo.get(item.id).location,'书包'); repo.delete(item.id); self.assertIsNone(repo.get(item.id)); repo.close()

    def test_custom_types_and_item_type_persist(self):
        with tempfile.TemporaryDirectory() as d:
            repo=ClothingRepository(f'{d}/x.db')
            repo.add_type('衣服', '羽绒服')
            self.assertIn('羽绒服', repo.types('衣服'))
            item=ClothingItem(name='冬季外套',category='衣服',item_type='羽绒服',color_group='dark',location='衣柜',photo_path='coat.jpg')
            repo.create(item)
            self.assertEqual(repo.get(item.id).item_type, '羽绒服')
            repo.close()

    def test_custom_categories_can_be_added_but_not_deleted_when_used(self):
        with tempfile.TemporaryDirectory() as d:
            repo = ClothingRepository(f'{d}/x.db')
            repo.add_category('家居服')
            self.assertIn('家居服', repo.categories())
            item = ClothingItem(name='家居套装', category='家居服', color_group='light', location='衣柜', photo_path='home.jpg')
            repo.create(item)
            with self.assertRaises(ValueError):
                repo.delete_category('家居服')
            repo.delete(item.id)
            self.assertTrue(repo.delete_category('家居服'))
            self.assertNotIn('家居服', repo.categories())
            repo.close()

    def test_empty_default_categories_can_be_deleted(self):
        with tempfile.TemporaryDirectory() as d:
            repo = ClothingRepository(f'{d}/x.db')
            self.assertTrue(repo.delete_category('衣服'))
            self.assertNotIn('衣服', repo.categories())
            repo.close()

            reopened = ClothingRepository(f'{d}/x.db')
            self.assertNotIn('衣服', reopened.categories())
            reopened.close()

    def test_types_can_be_deleted_when_unused_but_not_when_used(self):
        with tempfile.TemporaryDirectory() as d:
            repo = ClothingRepository(f'{d}/x.db')
            repo.add_type('衣服', '短袖睡衣')
            self.assertTrue(repo.delete_type('衣服', '短袖睡衣'))
            self.assertNotIn('短袖睡衣', repo.types('衣服'))
            item = ClothingItem(name='外套', category='衣服', item_type='卫衣', color_group='dark', location='衣柜', photo_path='coat.jpg')
            repo.create(item)
            with self.assertRaises(ValueError):
                repo.delete_type('衣服', '卫衣')
            repo.close()

            reopened = ClothingRepository(f'{d}/x.db')
            self.assertNotIn('短袖睡衣', reopened.types('衣服'))
            reopened.close()

    def test_deleted_default_type_stays_deleted_after_reopen(self):
        with tempfile.TemporaryDirectory() as d:
            repo = ClothingRepository(f'{d}/x.db')
            self.assertTrue(repo.delete_type('衣服', '卫衣'))
            repo.close()

            reopened = ClothingRepository(f'{d}/x.db')
            self.assertNotIn('卫衣', reopened.types('衣服'))
            reopened.close()

    def test_legacy_database_missing_default_type_is_not_recreated(self):
        with tempfile.TemporaryDirectory() as d:
            repo = ClothingRepository(f'{d}/x.db')
            repo.conn.execute('DELETE FROM clothing_types WHERE category=? AND name=?', ('衣服', '卫衣'))
            repo.conn.commit()
            repo.close()

            reopened = ClothingRepository(f'{d}/x.db')
            self.assertNotIn('卫衣', reopened.types('衣服'))
            reopened.close()

    def test_mark_clean_resets_wear_count_when_saved(self):
        with tempfile.TemporaryDirectory() as d:
            repo = ClothingRepository(f'{d}/x.db')
            item = ClothingItem(name='待洗T恤', category='衣服', color_group='dark', location='衣柜', status='worn', wear_count=5, photo_path='shirt.jpg')
            repo.create(item)
            item.status = 'clean'
            item.wear_count = 0
            repo.update(item)
            saved = repo.get(item.id)
            self.assertEqual((saved.status, saved.wear_count), ('clean', 0))
            repo.close()

    def test_new_worn_item_is_counted_as_needing_processing(self):
        with tempfile.TemporaryDirectory() as d:
            repo = ClothingRepository(f'{d}/x.db')
            item = ClothingItem(name='刚穿的T恤', category='衣服', color_group='dark',
                                location='衣柜', status='worn', wear_count=0,
                                reminder_threshold=3, photo_path='shirt.jpg')
            repo.create(item)
            self.assertEqual(repo.counts()['due'], 1)
            repo.close()

    def test_location_update_persists_after_reopen(self):
        with tempfile.TemporaryDirectory() as d:
            path = f'{d}/x.db'
            repo = ClothingRepository(path)
            item = ClothingItem(name='外套', category='衣服', color_group='dark',
                                location='衣柜', photo_path='coat.jpg')
            repo.create(item)
            item.location = '宿舍收纳箱'
            repo.update(item)
            repo.close()

            reopened = ClothingRepository(path)
            self.assertEqual(reopened.get(item.id).location, '宿舍收纳箱')
            reopened.close()

if __name__=='__main__': unittest.main()
