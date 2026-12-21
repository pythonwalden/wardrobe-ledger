from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, quote, urlparse
from html import escape
from datetime import date
import json
from models import ClothingItem, CATEGORIES, STATUSES, mark_clean
from storage import save_photo, delete_photo

LABELS={'clean':'干净','worn':'已穿待洗','washing':'洗涤中'}
COLORS={'dark':'深色','light':'浅色'}
class Handler(BaseHTTPRequestHandler):
    def setup_context(self,repo,photo_dir): self.repo=repo; self.photo_dir=photo_dir
    def _send(self,body,status=200,content_type='text/html; charset=utf-8'):
        data=body.encode('utf-8') if isinstance(body,str) else body; self.send_response(status); self.send_header('Content-Type',content_type); self.send_header('Content-Length',str(len(data))); self.end_headers(); self.wfile.write(data)
    def _layout(self,title,body):
        css='''
        :root{--ink:#2e2430;--muted:#7d6f7a;--line:#f0dfe8;--paper:#fff;--wash:#fff7fa;--pink:#d94f86;--pink-dark:#b9386c;--pink-soft:#fff0f5;--orange:#c56b19;--shadow:0 16px 36px rgba(102,47,75,.10)}
        *{box-sizing:border-box} body{font-family:"Segoe UI","Microsoft YaHei",Arial,sans-serif;background:linear-gradient(135deg,#fff8fb 0%,#fff 52%,#fff4f8 100%);color:var(--ink);margin:0}
        header{height:72px;background:rgba(255,255,255,.94);border-bottom:1px solid var(--line);display:flex;align-items:center;justify-content:space-between;padding:0 max(24px,calc((100vw - 1320px)/2));position:sticky;top:0;z-index:2;backdrop-filter:blur(10px)}
        header strong{font-size:18px;letter-spacing:.2px} header strong:before{content:"衣";display:inline-flex;align-items:center;justify-content:center;width:34px;height:34px;border-radius:11px;background:var(--pink);color:#fff;margin-right:10px;font-size:14px;box-shadow:0 7px 16px rgba(217,79,134,.25)}
        header a,.primary,.actions button{background:var(--pink);color:#fff;border:0;border-radius:9px;padding:11px 17px;text-decoration:none;cursor:pointer;font-weight:700;box-shadow:0 7px 16px rgba(217,79,134,.20);white-space:nowrap}
        header a:hover,.primary:hover,.actions button:hover{background:var(--pink-dark)} main{max-width:1320px;margin:0 auto;padding:42px 28px 72px} h1{font-size:34px;line-height:1.18;margin:0 0 8px;letter-spacing:.2px} h2{font-size:19px;margin:0 0 18px} h3{font-size:17px;margin:14px 0 8px}.muted{color:var(--muted)}
        .eyebrow{font-size:12px;color:var(--pink);text-transform:uppercase;letter-spacing:1.5px;font-weight:800;margin-bottom:11px}.hero-row{display:flex;align-items:flex-end;justify-content:space-between;gap:20px;margin-bottom:30px}.stats{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:14px;margin-bottom:34px}
        .stat,.card,form,.panel{background:rgba(255,255,255,.94);border:1px solid var(--line);border-radius:14px;box-shadow:var(--shadow)}.stat{padding:18px 19px;min-height:108px;text-decoration:none;color:var(--ink);transition:transform .18s,border-color .18s,box-shadow .18s}.stat:hover{border-color:#e9a8c1;transform:translateY(-2px);box-shadow:0 18px 34px rgba(102,47,75,.14)}.stat strong{font-size:29px;display:block;margin-top:13px}.stat .label{font-size:13px;color:var(--muted);font-weight:600}.stat.alert strong{color:var(--orange)}
        .toolbar{display:flex;justify-content:space-between;align-items:center;margin:0 0 18px;gap:18px}.toolbar h2{white-space:nowrap;margin:0}.toolbar form{display:flex;align-items:center;gap:9px;padding:0;background:transparent;border:0;box-shadow:none;flex:1}.toolbar input,.toolbar select{margin:0;max-width:none;height:48px}.toolbar input{flex:1;min-width:180px}.toolbar select{flex:0 1 190px}.toolbar .primary{height:48px;min-width:64px;padding:0 18px}.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(235px,1fr));gap:20px;align-items:start}
        .card{padding:11px;overflow:hidden;transition:transform .18s,box-shadow .18s}.card:hover{transform:translateY(-3px);box-shadow:0 20px 40px rgba(102,47,75,.15)}.card img,.card>div:first-child{width:100%;height:205px;object-fit:cover;border-radius:10px}.card h3,.card p,.card .badge,.card>a,.card>span{margin-left:6px;margin-right:6px}.card p{font-size:13px;line-height:1.7;margin-top:12px}.badge{display:inline-block;padding:5px 9px;border-radius:7px;background:#fff1f6;color:#6e5965;font-size:12px;margin-top:2px}.due{display:block;width:fit-content;white-space:nowrap;color:var(--orange);font-size:12px;font-weight:800;margin-left:6px}.location-editor{display:flex;align-items:center;gap:7px;margin:12px 6px 0;padding:8px;border:1px solid #f3dce6;border-radius:9px;background:#fff9fb;box-shadow:none}.location-editor input{min-width:0;height:34px;padding:7px 9px;margin:0;border-color:#edd3df;font-size:12px}.location-editor button{height:34px;padding:0 10px;border:0;border-radius:7px;background:#f7d1df;color:var(--pink-dark);font:inherit;font-size:12px;font-weight:700;cursor:pointer;white-space:nowrap}.location-editor button:hover{background:#efb8ce}.card-actions{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:7px;margin:15px 6px 4px}.card-actions form{display:flex;min-width:0;border:0;box-shadow:none;background:transparent}.card-actions button{width:100%;min-width:0;padding:8px 6px;border:0;border-radius:8px;background:var(--pink);color:#fff;font:inherit;font-size:12px;font-weight:700;cursor:pointer;white-space:nowrap}.card-actions button:hover{background:var(--pink-dark)}.card-actions .danger{background:#d64655}.card-actions .danger:hover{background:#b52f3c}
        .empty{grid-column:1/-1;text-align:center;padding:70px 20px;border:1px dashed #cfd4df;border-radius:12px;background:#fff}.empty p{color:var(--muted)}.form-shell{max-width:850px;margin:0 auto}.form-shell form{padding:28px}.form-shell form:before{content:"衣物资料";display:block;font-size:18px;font-weight:700;margin-bottom:22px}.form-grid{display:grid;grid-template-columns:1fr 1fr;gap:0 22px}.form-grid .full{grid-column:1/-1}.photo-field{background:#f7f8fb;border:1px dashed #c6cedd;border-radius:10px;padding:18px;margin-bottom:6px}.photo-field input{background:#fff} label{display:block;margin-top:18px;font-size:13px;font-weight:700}input,select{display:block;width:100%;padding:12px 13px;margin-top:7px;border:1px solid #d5d9e2;border-radius:8px;background:#fff;color:var(--ink);font:inherit}input:focus,select:focus{outline:3px solid rgba(49,94,251,.14);border-color:var(--blue)}.actions{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin-top:26px}.actions a{padding:11px 16px;color:var(--muted);text-decoration:none}.actions .danger{background:#dc2626}.actions .danger:hover{background:#b91c1c}
        .workspace{display:grid;grid-template-columns:238px minmax(0,1fr);gap:30px;align-items:start}.sidebar{background:rgba(255,255,255,.94);border:1px solid var(--line);border-radius:16px;padding:14px;position:sticky;top:92px;box-shadow:var(--shadow)}.sidebar-title{display:flex;align-items:center;gap:8px;font-size:13px;color:var(--ink);font-weight:800;padding:7px 10px 13px}.sidebar-title:before{content:"目录";display:inline-flex;align-items:center;justify-content:center;background:var(--pink-soft);color:var(--pink);border-radius:7px;font-size:10px;padding:5px 7px}.category-entry{position:relative}.category-link{display:grid;grid-template-columns:32px 1fr auto;align-items:center;column-gap:10px;padding:11px 9px;border-radius:10px;color:var(--ink);text-decoration:none;font-size:14px;margin:3px 0}.category-link:hover{background:#fff2f6}.category-link.active{background:var(--pink-soft);color:var(--pink-dark);font-weight:800}.category-link .category-icon{width:29px;height:29px;display:flex;align-items:center;justify-content:center;background:#f8eef2;border-radius:9px;font-size:13px}.category-link.active .category-icon{background:#ffdbe8}.category-link .category-count{min-width:25px;text-align:center;border-radius:99px;background:#f8f1f4;color:var(--muted);font-size:11px;padding:4px 6px}.category-link.active .category-count{background:#fff;color:var(--pink-dark)}.category-delete{position:absolute;right:2px;top:8px;border:0;background:transparent;color:#c73c59;font-weight:800;cursor:pointer;opacity:0}.category-entry:hover .category-delete{opacity:1}.content-area{min-width:0}.type-row{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin:20px 0 26px}.type-chip-wrap{display:inline-flex;align-items:center;gap:2px}.type-chip{padding:8px 12px;border-radius:8px;border:1px solid var(--line);background:#fff;color:#6e5965;text-decoration:none;font-size:13px}.type-chip:hover{border-color:#e9a8c1}.type-chip.active{background:var(--pink);border-color:var(--pink);color:#fff}.type-delete{border:0;background:transparent;color:#c73c59;font-weight:800;cursor:pointer;padding:0 3px}.type-add{margin-left:auto;color:var(--pink-dark);font-size:13px;text-decoration:none;font-weight:700}.type-manager{max-width:560px;margin:0 auto}.type-manager form{padding:28px}.danger-link{border:0;background:transparent;color:#c73c59;cursor:pointer}.photo-required{position:relative}.photo-required:after{content:"必传";position:absolute;right:12px;top:12px;background:var(--ink);color:#fff;border-radius:7px;padding:4px 7px;font-size:11px}
        @media(max-width:1100px){main{padding-left:22px;padding-right:22px}.stats{grid-template-columns:repeat(3,minmax(0,1fr))}.toolbar{align-items:stretch}.toolbar form{flex-wrap:wrap}.toolbar input,.toolbar select{flex:1}}@media(max-width:900px){.workspace{grid-template-columns:190px minmax(0,1fr)}.grid{grid-template-columns:repeat(2,minmax(0,1fr))}.stats{grid-template-columns:repeat(2,minmax(0,1fr))}.stat:last-child{grid-column:1/-1}}@media(max-width:600px){header{padding:0 16px}main{padding:28px 16px 48px}.workspace{display:block}.sidebar{position:static;display:flex;overflow:auto;margin-bottom:20px;padding:10px;scrollbar-width:none}.sidebar::-webkit-scrollbar{display:none}.sidebar-title{display:none}.category-link{white-space:nowrap;display:flex;gap:8px}.category-link .category-count{display:none}.category-link .category-icon{width:24px;height:24px}.hero-row{align-items:flex-start;flex-direction:column}.toolbar{align-items:stretch;flex-direction:column}.toolbar form{flex-wrap:wrap}.toolbar input,.toolbar select{max-width:none;flex:1;min-width:130px}.toolbar .primary{width:100%}.grid{gap:12px}.card img,.card>div:first-child{height:145px}h1{font-size:26px}.form-grid{display:block}}
        '''
        script='''<script>document.addEventListener("DOMContentLoaded",()=>{const category=document.querySelector("#category-select");const type=document.querySelector("#type-select");const typeLink=document.querySelector("#add-type-link");if(!category||!type)return;const refresh=async()=>{const current=type.dataset.current||"";const response=await fetch("/api/types?category="+encodeURIComponent(category.value));const names=await response.json();type.innerHTML="<option value=\\"\\">未分类</option>"+names.map(name=>`<option value="${name.replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;")}">${name.replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;")}</option>`).join("");if(names.includes(current))type.value=current;if(typeLink)typeLink.href="/types?category="+encodeURIComponent(category.value)};category.addEventListener("change",refresh);});</script>'''
        script=script.replace('category.addEventListener("change",refresh);', 'category.addEventListener("change",refresh);refresh();')
        return f'<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{escape(title)} · 衣物管理</title><style>{css}</style></head><body><header><strong>衣物管家</strong><a href="/clothing/new">添加衣物</a></header><main>{body}</main>{script}</body></html>'
    def _stat_card(self,label, value, filter_key=None):
        href='/'
        if filter_key == 'due': href='/?due=1'
        elif filter_key: href=f'/?status={filter_key}'
        return f'<a class="stat" href="{href}"><span class="label">{escape(label)}</span><strong>{value}</strong></a>'
    def _card_actions(self,item,return_to='/'):
        back=f'<input type="hidden" name="return_to" value="{escape(return_to)}">'
        return f'<div class="card-actions"><form method="post" action="/clothing/{item.id}/wear">{back}<button type="submit">穿一次</button></form><form method="post" action="/clothing/{item.id}/washing">{back}<button type="submit">开始洗涤</button></form><form method="post" action="/clothing/{item.id}/clean">{back}<button type="submit">标记干净</button></form><form method="post" action="/clothing/{item.id}/delete" onsubmit="return confirm(\'确定删除这件衣物吗？照片也会一并删除。\')">{back}<button type="submit" class="danger">删除衣物</button></form></div>'
    def _card(self,item,include_actions=True,return_to='/'):
        due=' <span class="due">需要洗涤</span>' if self.repo.get(item.id) and __import__('models').is_due_for_washing(item) else ''
        img=f'<img src="/photos/{escape(item.photo_path)}" alt="{escape(item.name)}">' if item.photo_path else '<div style="height:180px;background:#e8ebf0;border-radius:8px"></div>'
        type_badge=f'<span class="badge">{escape(item.item_type)}</span>' if item.item_type else ''
        actions=self._card_actions(item,return_to) if include_actions else ''
        location_form=f'<form class="location-editor" method="post" action="/clothing/{item.id}/location"><input type="hidden" name="return_to" value="{escape(return_to)}"><input name="location" value="{escape(item.location)}" aria-label="物品所在位置" required><button type="submit">保存位置</button></form>' if include_actions else ''
        return f'<article class="card">{img}<h3>{escape(item.name)}</h3><span class="badge">{escape(item.category)}</span>{type_badge}<span class="badge">{COLORS[item.color_group]}</span><span class="badge">{LABELS[item.status]}</span>{due}<p class="muted">位置：{escape(item.location)}<br>上次清洗：{item.last_washed_at or "未记录"}<br>穿着次数：{item.wear_count}</p>{location_form}{actions}</article>'
    def _category_manager(self):
        categories = self.repo.categories()
        rows = ''.join(f'<div class="info-row"><span>{escape(category)}</span><form method="post" action="/categories/delete" onsubmit="return confirm(\'确定删除类别 {escape(category)} 吗？\')"><input type="hidden" name="name" value="{escape(category)}"><button type="submit">删除</button></form></div>' for category in categories if category not in CATEGORIES)
        return f'<div class="type-manager"><a class="muted" href="/">← 返回衣物清单</a><h1 style="margin-top:16px">类别管理</h1><p class="muted">所有类别都可以删除；已有衣物正在使用的类别不能删除。</p><form method="post" action="/categories"><label>新增类别<input name="name" placeholder="例如：家居服" required></label><div class="actions"><button type="submit">添加类别</button></div></form><div class="panel" style="margin-top:18px;padding:18px"><h2>已有类别</h2>{rows or "<p class=muted>还没有类别。</p>"}</div></div>'
    def _detail_actions(self, item):
        return ''
    def do_GET(self):
        parsed=urlparse(self.path); path=parsed.path
        if path.startswith('/photos/'):
            file=(self.photo_dir/path[8:]).resolve()
            if file.parent!=self.photo_dir.resolve() or not file.exists(): return self._send('Not found',404)
            return self._send(file.read_bytes(),content_type='image/*')
        if path=='/api/types':
            category=parse_qs(parsed.query).get('category',[''])[0]
            return self._send(json.dumps(self.repo.types(category),ensure_ascii=False),content_type='application/json; charset=utf-8')
        if path in ('/','/clothing'):
            q=parse_qs(parsed.query); selected_category=q.get('category',[''])[0]; selected_type=q.get('type',[''])[0]; selected_status=q.get('status',[''])[0]; items=self.repo.list_items(category=selected_category,item_type=selected_type,color_group=q.get('color',[''])[0],status=selected_status,query=q.get('q',[''])[0]);
            if q.get('due',[''])[0] == '1': items=[item for item in items if __import__('models').is_due_for_washing(item)]
            cards=''.join(self._card(i,return_to=self.path) for i in items) or '<div class="empty"><h2>还没有衣物记录</h2><p>把常穿的衣物加进来，之后就能快速找到它们。</p><a class="primary" href="/clothing/new">添加第一件衣物</a></div>'
            categories=self.repo.categories()
            category_filter='<select name="category"><option value="">全部类别</option>'+''.join(f'<option>{escape(c)}</option>' for c in categories)+'</select>' if not selected_category else ''
            query_value=escape(q.get('q',[''])[0])
            selected_color=q.get('color',[''])[0]
            color_options='<option value="">深浅色</option><option value="dark" {}>深色</option><option value="light" {}>浅色</option>'.format('selected' if selected_color=='dark' else '', 'selected' if selected_color=='light' else '')
            status_options='<option value="">全部状态</option>'+''.join(f'<option value="{s}" {"selected" if selected_status==s else ""}>{LABELS[s]}</option>' for s in STATUSES)
            filters=f'<form method="get"><input name="q" value="{query_value}" placeholder="搜索名称或位置">{category_filter}<select name="color">{color_options}</select><select name="status">{status_options}</select><button class="primary">筛选</button></form>'
            type_chips=''.join(f'<span class="type-chip-wrap"><a class="type-chip {"active" if selected_type==t else ""}" href="/?category={quote(selected_category, safe="")}&type={quote(t, safe="")}">{escape(t)}</a><form method="post" action="/types/delete" onsubmit="return confirm(\'确定删除类型 {escape(t)} 吗？\')"><input type="hidden" name="category" value="{escape(selected_category)}"><input type="hidden" name="name" value="{escape(t)}"><button class="type-delete" type="submit" title="删除类型">×</button></form></span>' for t in self.repo.types(selected_category)) if selected_category else ''
            icons={'衣服':'上','裤子':'下','内裤':'贴','袜子':'袜','球衣':'球','毛巾':'巾'}
            sidebar='<aside class="sidebar"><div class="sidebar-title">全部类别</div><a class="category-link '+('active' if not selected_category else '')+'" href="/"><span class="category-icon">全</span><span>全部衣物</span><span class="category-count">'+str(self.repo.counts()['total'])+'</span></a>'+''.join(f'<div class="category-entry"><a class="category-link {"active" if selected_category==c else ""}" href="/?category={quote(c, safe="")}"><span class="category-icon">{icons.get(c,"自")}</span><span>{escape(c)}</span><span class="category-count">{len(self.repo.list_items(category=c))}</span></a><form method="post" action="/categories/delete" onsubmit="return confirm(\'确定删除类别 {escape(c)} 吗？\')"><input type="hidden" name="name" value="{escape(c)}"><button class="category-delete" type="submit" title="删除类别">×</button></form></div>' for c in categories)+'<a class="category-link" href="/categories"><span class="category-icon">+</span><span>管理类别</span><span></span></a></aside>'
            type_bar=f'<div class="type-row">{type_chips}<a class="type-add" href="/types?category={escape(selected_category or CATEGORIES[0])}">+ 管理类型</a></div>' if selected_category else ''
            counts=self.repo.counts(); content=f'<div class="hero-row"><div><div class="eyebrow">学生衣物管理</div><h1>{escape(selected_category or "我的衣物")}</h1><p class="muted">浏览每件衣物的照片、位置和清洗状态。</p></div></div><div class="stats">{self._stat_card("全部衣物",counts["total"])}{self._stat_card("干净",counts["clean"],"clean")}{self._stat_card("已穿待洗",counts["worn"],"worn")}{self._stat_card("洗涤中",counts["washing"],"washing")}{self._stat_card("需要处理",counts["due"],"due")}</div>{type_bar}<div class="toolbar"><h2>衣物清单</h2>{filters}</div><div class="grid">{cards}</div>'
            body=f'<div class="workspace">{sidebar}<section class="content-area">{content}</section></div>'
            return self._send(self._layout('我的衣物',body))
        if path=='/clothing/new': return self._form(category=parse_qs(parsed.query).get('category',[CATEGORIES[0]])[0])
        if path=='/categories': return self._send(self._layout('类别管理',self._category_manager()))
        if path=='/types':
            category=parse_qs(parsed.query).get('category',[CATEGORIES[0]])[0]; names=self.repo.types(category); rows=''.join(f'<div class="info-row"><span>{escape(name)}</span><form method="post" action="/types/delete" onsubmit="return confirm(\'确定删除类型 {escape(name)} 吗？\')"><input type="hidden" name="category" value="{escape(category)}"><input type="hidden" name="name" value="{escape(name)}"><button type="submit" class="danger-link">删除</button></form></div>' for name in names)
            body=f'<div class="type-manager"><a class="muted" href="/?category={escape(category)}">← 返回{escape(category)}</a><h1 style="margin-top:16px">{escape(category)}类型</h1><p class="muted">添加后会出现在该类别顶部的类型标签中。</p><form method="post"><input type="hidden" name="category" value="{escape(category)}"><label>新增类型<input name="name" placeholder="例如：羽绒服" required></label><div class="actions"><button type="submit">添加类型</button><a href="/?category={escape(category)}">完成</a></div></form><div class="panel" style="margin-top:18px;padding:18px"><h2>已有类型</h2>{rows or "<p class=muted>还没有自定义类型。</p>"}</div></div>'
            return self._send(self._layout(f'{category}类型',body))
        if path.startswith('/clothing/'):
            try:item=self.repo.get(int(path.rsplit('/',1)[1]))
            except ValueError:item=None
            if not item:return self._send(self._layout('未找到','<h1>找不到这件衣物</h1>'),404)
            body=f'<a href="/">← 返回列表</a><h1>{escape(item.name)}</h1>'+self._card(item,include_actions=False)
            return self._send(self._layout(item.name,body))
        return self._send('Not found',404)
    def _form(self,item=None,error='',category=None):
        action=f'/clothing/{item.id}/edit' if item else '/clothing/new'
        value=lambda k,default='':escape(str(getattr(item,k,default) or ''))
        title='编辑衣物' if item else '添加衣物'
        photo_required='' if item else 'required'
        selected_category=category or getattr(item,'category','衣服')
        types=self.repo.types(selected_category)
        type_options='<option value="">未分类</option>'+''.join('<option {}>{}</option>'.format('selected' if value('item_type')==t else '',t) for t in types)
        category_options=''.join('<option {}>{}</option>'.format('selected' if (value('category') or selected_category)==c else '',c) for c in self.repo.categories())
        status_options=''.join('<option value="{}" {}>{}</option>'.format(s,'selected' if value('status','clean')==s else '',LABELS[s]) for s in STATUSES)
        error_html='<p style="color:#b91c1c">{}</p>'.format(escape(error)) if error else ''
        body='''<div class="form-shell"><a class="muted" href="/">← 返回衣物清单</a><h1 style="margin-top:16px">{title}</h1><p class="muted">把这件衣物的资料记录完整，之后更容易找到和安排清洗。</p>{error}<form method="post" action="{action}" enctype="multipart/form-data"><div class="form-grid"><div class="full photo-field"><label>照片<input type="file" name="photo" accept="image/jpeg,image/png,image/webp" {required}></label></div><label>名称<input name="name" value="{name}" placeholder="例如：黑色运动外套" required></label><label>类别<select id="category-select" name="category">{categories}</select></label><label>类型<select id="type-select" name="item_type" data-current="{current_type}">{types}</select><a id="add-type-link" class="muted" href="/types?category={category}" style="display:inline-block;margin-top:7px;font-size:12px">+ 添加类型</a></label><label>颜色<select name="color_group"><option value="dark">深色</option><option value="light" {light}>浅色</option></select></label><label>位置<input name="location" value="{location}" placeholder="例如：衣柜左侧" required></label><label>状态<select name="status">{statuses}</select></label><label>上次清洗日期<input type="date" name="last_washed_at" value="{washed}"></label><label>提醒方式<select name="reminder_type"><option value="wear_count">穿几次后提醒</option><option value="days_since_wash">多少天后提醒</option></select></label><label>提醒阈值<input type="number" name="reminder_threshold" min="1" value="{threshold}" required></label></div><div class="actions"><button type="submit">保存衣物</button><a href="/">取消</a></div></form></div>'''.format(title=title,error=error_html,action=action,required=photo_required,name=value('name'),categories=category_options,category=escape(value('category') or selected_category),types=type_options,current_type=value('item_type'),light='selected' if value('color_group')=='light' else '',location=value('location'),statuses=status_options,washed=value('last_washed_at'),threshold=value('reminder_threshold',1))
        return self._send(self._layout('添加衣物',body))
    def do_POST(self):
        path=urlparse(self.path).path; length=int(self.headers.get('Content-Length','0')); raw=self.rfile.read(length); fields={}; photo=None; ctype=self.headers.get('Content-Type','')
        if ctype.startswith('multipart/form-data'):
            import email; msg=email.message_from_bytes(b'Content-Type: '+ctype.encode()+b'\r\n\r\n'+raw)
            for part in msg.walk():
                name=part.get_param('name',header='content-disposition'); data=part.get_payload(decode=True) or b''
                if name=='photo' and data: photo=(part.get_content_type(),data)
                elif name: fields[name]=data.decode('utf-8')
        else: fields={k:v[0] for k,v in parse_qs(raw.decode()).items()}
        try:
            if path=='/categories':
                self.repo.add_category(fields.get('name','')); self.send_response(303); self.send_header('Location','/categories'); self.end_headers(); return
            if path=='/categories/delete':
                self.repo.delete_category(fields.get('name','')); self.send_response(303); self.send_header('Location','/categories'); self.end_headers(); return
            if path=='/types/delete':
                category=fields.get('category',CATEGORIES[0]); self.repo.delete_type(category,fields.get('name','')); self.send_response(303); self.send_header('Location','/?category='+quote(category, safe='')); self.end_headers(); return
            if path=='/types':
                category=fields.get('category',CATEGORIES[0])
                self.repo.add_type(category,fields.get('name','')); self.send_response(303); self.send_header('Location','/?category='+quote(category, safe='')); self.end_headers(); return
            if path=='/clothing/new':
                photo_path=save_photo(self.photo_dir,*photo) if photo else (_ for _ in ()).throw(ValueError('必须上传照片'))
                category=fields.get('category',''); item_type=fields.get('item_type','')
                if item_type and item_type not in self.repo.types(category):
                    raise ValueError('所选类型与类别不匹配，请重新选择')
                item=ClothingItem(name=fields.get('name',''),category=category,item_type=item_type,color_group=fields.get('color_group','dark'),location=fields.get('location',''),status=fields.get('status','clean'),last_washed_at=date.fromisoformat(fields['last_washed_at']) if fields.get('last_washed_at') else None,reminder_type=fields.get('reminder_type','wear_count'),reminder_threshold=int(fields.get('reminder_threshold','1')),photo_path=photo_path); self.repo.create(item)
            else:
                parts=path.strip('/').split('/'); item=self.repo.get(int(parts[1]));
                if parts[-1] == 'location':
                    if item is None:
                        raise ValueError('衣物不存在')
                    location = fields.get('location', '').strip()
                    if not location:
                        raise ValueError('物品所在位置不能为空')
                    item.location = location
                    self.repo.update(item)
                elif parts[-1] in ('wear','washing','clean'):
                    if item is None:
                        raise ValueError('衣物不存在')
                    if parts[-1] == 'wear': item.increment_wear()
                    elif parts[-1] == 'clean': mark_clean(item)
                    else: item.status = 'washing'
                    self.repo.update(item)
                elif parts[-1] == 'delete':
                    self.repo.delete(item.id); delete_photo(self.photo_dir,item.photo_path)
                else:
                    raise ValueError('未知操作')
            return_to=fields.get('return_to','/')
            if not return_to.startswith('/') or return_to.startswith('//'): return_to='/'
            self.send_response(303); self.send_header('Location',return_to); self.end_headers()
        except (ValueError,KeyError) as exc: self._send(self._layout('输入有误',f'<h1>输入有误</h1><p>{escape(str(exc))}</p><a href="/clothing/new">返回</a>'),400)

def make_server(host,port,repo,photo_dir):
    class BoundHandler(Handler):
        def __init__(self, request, client_address, server):
            self.repo = repo
            self.photo_dir = photo_dir
            super().__init__(request, client_address, server)
    return ThreadingHTTPServer((host,port),BoundHandler)
