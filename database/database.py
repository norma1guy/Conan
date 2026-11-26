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

    





        
