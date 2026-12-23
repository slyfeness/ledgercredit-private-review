import os
if __name__=='__main__':
 import json
 from concurrent.futures import ThreadPoolExecutor
 from storage import read_half
 with ThreadPoolExecutor(1) as p:
  f=p.submit(read_half,json.load(open('fast/layout.json')))
  from live import configure,upstream
  app=configure(f)
 upstream.uvicorn.run(app,host='127.0.0.1',port=int(os.getenv('PORT','8000')),access_log=False)
else:
 from live import Corpus
