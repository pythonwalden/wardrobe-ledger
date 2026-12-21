import sqlite3
from datetime import date, datetime
from pathlib import Path
from models import ClothingItem, CATEGORIES, is_due_for_washing

DEFAULT_TYPES={'衣服':['T恤','外套','卫衣','衬衫'],'裤子':['长裤','短裤','运动裤'],'内裤':['平角','三角'],'袜子':['短袜','长袜','运动袜'],'球衣':['足球','篮球'],'毛巾':['面巾','浴巾']}

class ClothingRepository:
    def __init__(self, path):
        self.path=Path(path); self.path.parent.mkdir(parents=True,exist_ok=True)
        self.conn=sqlite3.connect(self.path, check_same_thread=False); self.conn.row_factory=sqlite3.Row
        existing_tables={r[0] for r in self.conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        fresh_categories='clothing_categories' not in existing_tables
        fresh_types='clothing_types' not in existing_tables
        self.conn.execute('CREATE TABLE IF NOT EXISTS clothing_items (id INTEGER PRIMARY KEY AUTOINCREMENT,name TEXT NOT NULL,photo_path TEXT NOT NULL,category TEXT NOT NULL,item_type TEXT NOT NULL DEFAULT "",color_group TEXT NOT NULL,location TEXT NOT NULL,status TEXT NOT NULL,last_washed_at TEXT,wear_count INTEGER NOT NULL DEFAULT 0,reminder_type TEXT NOT NULL,reminder_threshold INTEGER NOT NULL,created_at TEXT NOT NULL,updated_at TEXT NOT NULL)')
        self.conn.execute('CREATE TABLE IF NOT EXISTS clothing_types (id INTEGER PRIMARY KEY AUTOINCREMENT, category TEXT NOT NULL, name TEXT NOT NULL, is_builtin INTEGER NOT NULL DEFAULT 0, UNIQUE(category,name))')
        self.conn.execute('CREATE TABLE IF NOT EXISTS clothing_categories (name TEXT PRIMARY KEY, is_builtin INTEGER NOT NULL DEFAULT 0)')
        try: self.conn.execute('ALTER TABLE clothing_items ADD COLUMN item_type TEXT NOT NULL DEFAULT ""')
        except sqlite3.OperationalError: pass
        try: self.conn.execute('ALTER TABLE clothing_types ADD COLUMN is_builtin INTEGER NOT NULL DEFAULT 0')
        except sqlite3.OperationalError: pass
        if fresh_categories:
            for category in CATEGORIES:
                self.conn.execute('INSERT OR IGNORE INTO clothing_categories(name,is_builtin) VALUES(?,1)',(category,))
        if fresh_types:
            for category,names in DEFAULT_TYPES.items():
                for name in names:
                    self.conn.execute('INSERT OR IGNORE INTO clothing_types(category,name,is_builtin) VALUES(?,?,1)',(category,name))
        self.conn.commit()
    def _item(self,row):
        if row is None:return None
        return ClothingItem(id=row['id'],name=row['name'],photo_path=row['photo_path'],category=row['category'],item_type=row['item_type'],color_group=row['color_group'],location=row['location'],status=row['status'],last_washed_at=date.fromisoformat(row['last_washed_at']) if row['last_washed_at'] else None,wear_count=row['wear_count'],reminder_type=row['reminder_type'],reminder_threshold=row['reminder_threshold'])
    def create(self,item):
        item.validate()
        if item.category not in self.categories(): raise ValueError('category is invalid')
        now=datetime.now().isoformat(timespec='seconds'); cur=self.conn.execute('INSERT INTO clothing_items (name,photo_path,category,item_type,color_group,location,status,last_washed_at,wear_count,reminder_type,reminder_threshold,created_at,updated_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)',(item.name.strip(),item.photo_path or '',item.category,item.item_type,item.color_group,item.location.strip(),item.status,item.last_washed_at.isoformat() if item.last_washed_at else None,item.wear_count,item.reminder_type,item.reminder_threshold,now,now)); self.conn.commit(); item.id=cur.lastrowid; return item
    def get(self,item_id): return self._item(self.conn.execute('SELECT * FROM clothing_items WHERE id=?',(item_id,)).fetchone())
    def list_items(self,category=None,item_type=None,color_group=None,status=None,query=None):
        clauses=[]; params=[]
        for key,value in (('category',category),('item_type',item_type),('color_group',color_group),('status',status)):
            if value: clauses.append(key+'=?'); params.append(value)
        if query: clauses.append('(name LIKE ? OR location LIKE ?)'); params += ['%'+query+'%']*2
        sql='SELECT * FROM clothing_items'+((' WHERE '+' AND '.join(clauses)) if clauses else '')+' ORDER BY updated_at DESC'; items=[self._item(r) for r in self.conn.execute(sql,params).fetchall()]
        return sorted(items,key=lambda x:(not is_due_for_washing(x),x.name))
    def types(self, category): return [r['name'] for r in self.conn.execute('SELECT name FROM clothing_types WHERE category=? AND is_builtin >= 0 ORDER BY name',(category,))]
    def is_builtin_type(self, category, name):
        row=self.conn.execute('SELECT is_builtin FROM clothing_types WHERE category=? AND name=?',(category,name)).fetchone()
        return bool(row and row['is_builtin'])
    def categories(self): return [r['name'] for r in self.conn.execute('SELECT name FROM clothing_categories WHERE is_builtin >= 0 ORDER BY is_builtin DESC, name')]
    def add_category(self, name):
        name=name.strip()
        if not name: raise ValueError('类别名称不能为空')
        row=self.conn.execute('SELECT is_builtin FROM clothing_categories WHERE name=?',(name,)).fetchone()
        if row is None: self.conn.execute('INSERT INTO clothing_categories(name,is_builtin) VALUES(?,0)',(name,))
        elif row['is_builtin'] < 0: self.conn.execute('UPDATE clothing_categories SET is_builtin=0 WHERE name=?',(name,))
        self.conn.commit()
    def delete_category(self, name):
        row=self.conn.execute('SELECT is_builtin FROM clothing_categories WHERE name=?',(name,)).fetchone()
        if row is None: raise ValueError('类别不存在')
        used=self.conn.execute('SELECT 1 FROM clothing_items WHERE category=? LIMIT 1',(name,)).fetchone()
        if used: raise ValueError('该类别已有衣物，不能删除')
        self.conn.execute('UPDATE clothing_categories SET is_builtin=-1 WHERE name=?',(name,))
        self.conn.execute('UPDATE clothing_types SET is_builtin=-1 WHERE category=? AND is_builtin=1',(name,))
        self.conn.execute('DELETE FROM clothing_types WHERE category=? AND is_builtin=0',(name,))
        self.conn.commit(); return True
    def add_type(self, category, name):
        name=name.strip()
        if name:
            row=self.conn.execute('SELECT is_builtin FROM clothing_types WHERE category=? AND name=?',(category,name)).fetchone()
            if row is None: self.conn.execute('INSERT INTO clothing_types(category,name) VALUES(?,?)',(category,name))
            elif row['is_builtin'] < 0: self.conn.execute('UPDATE clothing_types SET is_builtin=0 WHERE category=? AND name=?',(category,name))
            self.conn.commit()
    def delete_type(self, category, name):
        row=self.conn.execute('SELECT is_builtin FROM clothing_types WHERE category=? AND name=?',(category,name)).fetchone()
        if row is None: raise ValueError('类型不存在')
        used=self.conn.execute('SELECT 1 FROM clothing_items WHERE category=? AND item_type=? LIMIT 1',(category,name)).fetchone()
        if used: raise ValueError('该类型已有衣物，不能删除')
        if row['is_builtin'] == 1:
            self.conn.execute('UPDATE clothing_types SET is_builtin=-1 WHERE category=? AND name=?',(category,name))
        else:
            self.conn.execute('DELETE FROM clothing_types WHERE category=? AND name=?',(category,name))
        self.conn.commit(); return True
    def update(self,item):
        item.validate()
        if item.category not in self.categories(): raise ValueError('category is invalid')
        now=datetime.now().isoformat(timespec='seconds'); self.conn.execute('UPDATE clothing_items SET name=?,photo_path=?,category=?,item_type=?,color_group=?,location=?,status=?,last_washed_at=?,wear_count=?,reminder_type=?,reminder_threshold=?,updated_at=? WHERE id=?',(item.name.strip(),item.photo_path or '',item.category,item.item_type,item.color_group,item.location.strip(),item.status,item.last_washed_at.isoformat() if item.last_washed_at else None,item.wear_count,item.reminder_type,item.reminder_threshold,now,item.id)); self.conn.commit(); return item
    def delete(self,item_id): self.conn.execute('DELETE FROM clothing_items WHERE id=?',(item_id,)); self.conn.commit()
    def counts(self):
        counts={'total':0,'clean':0,'worn':0,'washing':0,'due':0}
        for r in self.conn.execute('SELECT status,COUNT(*) count FROM clothing_items GROUP BY status'): counts[r['status']]=r['count']; counts['total']+=r['count']
        counts['due']=sum(is_due_for_washing(x) for x in self.list_items()); return counts
    def close(self): self.conn.close()
