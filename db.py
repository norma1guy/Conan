import traceback
from psycopg.pq import PGconn,ExecStatus


class DB(PGconn):

    def __init__(self,db_name,user):
        super.__init__()
        self.conn_str = f"dbname={db_name} user={user}"
        self.connect(bytes(self.conn_str))
        self.query = None
        self.chunk_size = None


    def _begin_stream(self,query,chunk_size) -> bool:
        self.query = query
        self.chunk_size = chunk_size
        self.send_query(query)
        if self.set_chunked_rows_mode(chunk_size):
            print("Streaming table============")
            return True

        else :
            print("Chunking failed============")
            return False

    def collect_data(self,query,chunk_size):

        if(self._begin_stream(query,chunk_size)):
            chunk = self.get_result()
            while(chunk):
                #perform creation
                chunk = self.get_result()
                

        else :
            traceback.print_exc()
        


