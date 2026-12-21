import argparse
from pathlib import Path
from db import ClothingRepository
from web import make_server

def create_app(data_dir='data'):
    root=Path(data_dir); root.mkdir(parents=True,exist_ok=True); (root/'photos').mkdir(exist_ok=True)
    return ClothingRepository(root/'clothing.db'), root

def main():
    p=argparse.ArgumentParser(description='学生衣物管理'); p.add_argument('--data-dir',default='data'); p.add_argument('--host',default='127.0.0.1'); p.add_argument('--port',type=int,default=8765); a=p.parse_args()
    repo,root=create_app(a.data_dir); server=make_server(a.host,a.port,repo,root/'photos'); print(f'学生衣物管理已启动: http://{a.host}:{a.port}')
    try: server.serve_forever()
    except KeyboardInterrupt: pass
    finally: repo.close(); server.server_close()
if __name__=='__main__': main()
