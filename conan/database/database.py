import psycopg

from functools import cached_property
from torch_geometric.data import Database
from psycopg import Connection,Cursor
from typing import Any, Dict, List, Optional, Sequence, Tuple, Union
from torch import Tensor


Schema = Union[Any, Dict[str,Any], Tuple[Any], List[Any]]


class PostgresDatabase(Database):

    def __init__(self, path: str, name: str, schema:Schema = object) -> None:
        super().__init__(schema)
        self.path = path
        self.name = name
        self._connection: Optional[Connection] = None
        self._cursor = Optional[Cursor] = None
        self.connect()


    def connect(self) -> None:
        self._connection = self._connection.connect(self.path)
        self._cursor = self._connection.cursor()

    def close(self) -> None:

        if self._connection is not None:
            self._connection.commit()
            self._connection.close()
            self._connection = None
            self._cursor = None

    @cached_property
    def _col_names(self) -> List[str]:
        return [f'COL_{key}' for key in self.schema.keys()]

    @cached_property
    def _joined_col_names(self) -> str:
        return ', '.join(self._col_names)

    @property
    def connection(self) -> Connection:
        if self._connection is None:
            raise RuntimeError("No open database connection")
        return self._connection

    @property
    def cursor(self) -> Cursor:
        if self._cursor is None:
            raise RuntimeError("No open database connection")
        return self._cursor

    def insert(self, index: int, data: Any) -> None:
        raise NotImplementedError("This method is not available on the database")

    def multi_insert(self, indices: Union[Sequence[int], Tensor, slice, range], 
                     data_list: Sequence[Any], 
                     batch_size: Optional[int] = None, 
                     log: bool = False
                    ) -> None:

        raise NotImplementedError("This method is not available on the database")

    def get(self, index: int) -> Any:
        pass


class ArrestDB:
    def __init__(self,connection: psycopg.Connection, arrest_table: str):
        self.conn = connection.pgconn
        self.table = arrest_table

    def _begin_stream(self,query,chunk_size) -> bool:
        self.query = query
        self.chunk_size = chunk_size
        self.conn.send_query(query)
        if self.conn.set_chunked_rows_mode(chunk_size):
            print("Streaming table============")
            return True

        else :
            print("Chunking failed============")
            return False

    def collect_data(self,query,chunk_size):

        if(self._begin_stream(query,chunk_size)):
            chunk = self.conn.get_result()
            while(chunk):
                #perform creation
                chunk = self.conn.get_result()

    
class GraphDB:

    def __init__(self,cursor : psycopg.Cursor, edge_table: str,vertex_table: str):
        self.cur = cursor
        self.edge_table = edge_table
        self.vertex_table = vertex_table


    def _exists(self):

        query = '''
                SELECT EXISTS (
                    SELECT 1
                    FROM information_schema.tables
                    WHERE table_schema = 'public'
                        AND table_name IN ({0},{1})
                );
                '''

        self.cur.execute(query.format(self.edge_table,self.vertex_table))


    def create_tables(self) -> None:

        if self._exists():
            raise Exception("Tables with the given name already exist. Please drop by passing -del as a parameter or choose a different name")
        
        query = '''
                CREATE TABLE {0} (
                    id BIGINT PRIMARY KEY,
                    geom geometry(Point, 4326)
                );

                CREATE TABLE {1} (
                    id BIGSERIAL PRIMARY KEY,
                    osm_id BIGINT NOT NULL,
                    source BIGINT NOT NULL,
                    target BIGINT NOT NULL,
                    geom geometry(LineString, 4326)
                );

                CREATE INDEX {1}_source_idx ON {1}(source);
                CREATE INDEX {1}_target_idx ON {1}(target);

                CREATE INDEX {1}_geom_idx
                ON {1} USING GIST(geom);
                '''
        self.cur.execute(query.format(self.vertex_table,self.edge_table))

    def drop_tables(self)->None:
        self.cur.execute("DROP TABLE IF EXISTS {0},{1};".format(self.vertex_table,self.edge_table))






        
