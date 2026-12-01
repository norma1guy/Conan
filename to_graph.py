import argparse

from conan.graph import to_graph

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

    