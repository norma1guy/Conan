
import osmium
import psycopg
import argparse

from collections import defaultdict
from math import radians, sin, cos, sqrt, atan2

ROADS = {
        'motorway', 'trunk', 'motorway_link', 'trunk_link',
        'primary', 'primary_link', 'secondary', 'secondary_link',
        'tertiary', 'tertiary_link', 'unclassified',
        'residential', 'residential_link', 'service',
        'living_street', 'pedestrian', 'cycleway',
        'footway', 'steps', 'path'
    }


def haversine(lon1, lat1, lon2, lat2):

    R = 6371008.8

    lon1, lat1, lon2, lat2 = map(
        radians, [lon1, lat1, lon2, lat2]
    )

    dlon = lon2 - lon1
    dlat = lat2 - lat1

    a = (
        sin(dlat / 2) ** 2
        + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
    )

    return 2 * R * atan2(sqrt(a), sqrt(1 - a))




class VertexCounter(osmium.SimpleHandler):

    def __init__(self,node_way_counts,endpoints):
        self.node_way_counts = node_way_counts
        self.endpoints = endpoints

    def way(self, w):

        if w.tags.get("highway") not in ROADS:
            return

        nodes = list(w.nodes)
        if len(nodes) < 2:
            return

        for ref in {n.ref for n in nodes}:
            self.node_way_counts[ref] += 1

        self.endpoints.add(nodes[0].ref)
        self.endpoints.add(nodes[-1].ref)



class RoadHandler(osmium.SimpleHandler):

    def __init__(self,vertices,cursor):
        self.graph_vertices = vertices
        self.cur = cursor

    def way(self, w):

        if w.tags.get("highway") not in ROADS:
            return

        nodes = list(w.nodes)

        if len(nodes) < 2:
            return

        segment_start = None
        segment_distance = 0.0
        previous = None

        for i, node in enumerate(nodes):

            if not node.location.valid():
                previous = None
                segment_start = None
                segment_distance = 0.0
                continue

            lon = node.location.lon
            lat = node.location.lat

            if previous is not None:

                segment_distance += haversine(
                    previous[0],
                    previous[1],
                    lon,
                    lat
                )

            current = (node.ref, lon, lat)
            if node.ref not in self.graph_vertices:
                previous = (lon, lat)
                continue

            self.cur.execute("""
                INSERT INTO osm_vertices (id, geom)
                VALUES (
                    %s,
                    ST_SetSRID(ST_MakePoint(%s, %s), 4326)
                )
                ON CONFLICT (id) DO NOTHING
            """, (node.ref, lon, lat))

            if segment_start is None:

                segment_start = current
                segment_distance = 0.0

            else:

                if segment_distance > 0:

                    self.cur.execute("""
                        INSERT INTO osm_edges
                            (osm_id, source, target, geom, length)
                        VALUES (
                            %s, %s, %s,
                            ST_SetSRID(
                                ST_MakeLine(
                                    ST_MakePoint(%s, %s),
                                    ST_MakePoint(%s, %s)
                                ),
                                4326
                            ),
                            %s
                        )
                    """, (
                        w.id,
                        segment_start[0],
                        node.ref,
                        segment_start[1],
                        segment_start[2],
                        lon,
                        lat,
                        segment_distance
                    ))

                segment_start = current
                segment_distance = 0.0

            previous = (lon, lat)

class DB:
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


    def create_tables(self):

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

def to_graph(file: str,db: str,user: str,vertex_table: str,edge_table: str,drop: bool=False)->None:

    OSM_FILE = file
    conn = psycopg.connect(dbname=db,user=user)
    cur = conn.cursor()

    db = DB(vertex_table,edge_table)
    if drop :
        db.drop_tables()
    db.create_tables()

    node_way_counts = defaultdict(int)
    endpoints = set()
    counter = VertexCounter(node_way_counts,endpoints)

    print("Pass 1: Counting road node references...")
    counter.apply_file(OSM_FILE)
    graph_vertices = endpoints | {
        ref for ref, count in node_way_counts.items()
        if count >= 2
    }

    print("Total referenced nodes:", len(node_way_counts))
    print("Graph vertices:", len(graph_vertices))
    print("Intermediate nodes:", len(node_way_counts) - len(graph_vertices))
    handler = RoadHandler(graph_vertices,cur)

    print("Pass 2: Building simplified graph...")

    handler.apply_file(OSM_FILE, locations=True)
    conn.commit()
    cur.close()
    conn.close()
    print("Graph construction complete")    


if __name__ == '__main__':

    parser = argparse.ArgumentParser()
    parser.add_argument("--file","-f", required=True,help="File path of osm file to work on")
    parser.add_argument("--database","-d", required=True,help="Name of database in postgres where tables are present")
    parser.add_argument("--user","-u", required=True,help="User to connect to postgres with")
    parser.add_argument("--vertex_table","-v", required=True,help="Name for table storing vertices")
    parser.add_argument("--edge_table","-e", required=True,help="Name for table storing edges")
    parser.add_argument("--drop_tables","-del", required=False,help="Drop the vertex and edge table before converting to graph")
    args = parser.parse_args()
    to_graph(**vars(parser.parse_args()))

    