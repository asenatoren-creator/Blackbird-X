import os,json,time

def save_report(data):
    folder=os.path.join(os.path.expanduser('~'),'blackcore_reports'); os.makedirs(folder,exist_ok=True)
    path=os.path.join(folder,'blackcore_'+time.strftime('%Y%m%d_%H%M%S')+'.json')
    with open(path,'w',encoding='utf-8') as f: json.dump(data,f,ensure_ascii=False,indent=2)
    return path
