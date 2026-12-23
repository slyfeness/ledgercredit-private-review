"""Combine concurrent exact-search requests while preserving each request's result order."""
from concurrent.futures import Future
from queue import Queue, Empty
from threading import Thread
from time import monotonic

class RetrievalBatcher:
    def __init__(self,retrieve,wait_seconds=0.002,max_queries=128):
        self.retrieve=retrieve
        self.max_queries=max_queries
        self.wait_seconds=wait_seconds
        self.requests=Queue()
        self.worker=Thread(target=self.serve,daemon=True)
        self.worker.start()

    def __call__(self,query_list,num=None,return_score=False):
        reply=Future()
        self.requests.put((list(query_list),num,return_score,reply))
        return reply.result()

    def serve(self):
        pending=None
        while True:
            request=self.requests.get() if pending is None else pending
            pending=None
            queries,num,score,_=request
            chunks=[request]
            count=len(queries)
            deadline=monotonic()+self.wait_seconds
            while count<self.max_queries:
                remaining=deadline-monotonic()
                if remaining<=0:
                    break
                try:
                    item=self.requests.get(timeout=remaining)
                except Empty:
                    break
                if (item[1],item[2])!=(num,score) or count+len(item[0])>self.max_queries:
                    pending=item
                    break
                chunks.append(item)
                count+=len(item[0])
            try:
                result=self.retrieve([q for c in chunks for q in c[0]],num,score)
                columns=result if score else (result,)
                if any(len(column)!=count for column in columns):
                    raise ValueError("Exact retriever returned the wrong number of rows")
                offset=0
                for queries,_,_,promise in chunks:
                    end=offset+len(queries)
                    parts=tuple(column[offset:end] for column in columns)
                    promise.set_result(parts if score else parts[0])
                    offset=end
            except Exception as error:
                for _,_,_,promise in chunks:
                    if not promise.done():
                        promise.set_exception(error)
