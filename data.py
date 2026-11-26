import typing
import datetime

from torch_geometric.data import Dataset

class Arrest:
    key : str
    date : datetime.datetime
    pd_cd : int
    pd_desc : str
    ky_cd : int
    ofns_desc : str
    law_cd : str
    law_cat_cd : str
    boro : str
    precinct : int
    jurd_cd : int
    age_grp : str
    sex : str
    race : str
    lat : float
    long : float
    penal: str

    def __init__(self,key,lat,long,penal,
                date = None,pd_cd = None,pd_desc = None,ky_cd = None,
                ofns_desc = None,law_cd = None,law_cat_cd = None,
                boro = None,precinct = None,jurd_cd = None,age_grp = None,
                sex = None,race = None):

        self.key = key
        self.date = date
        self.pd_cd = pd_cd
        self.pd_desc = pd_desc
        self.ky_cd = ky_cd
        self.ofns_desc = ofns_desc
        self.law_cd = law_cd
        self.law_cat_cd = law_cat_cd
        self.boro = boro
        self.precinct = precinct
        self.jurd_cd = jurd_cd
        self.age_grp = age_grp
        self.sex = sex
        self.race = race
        self.lat = lat
        self.long = long
        self.penal = penal


class OSM:
    id : int
    amenity : str
    boundary : str
    bicycle : str
    bridge : str
    building : str
    lat : float
    long : float
    name : str
    natural : str
    population : str
    railway : str
    route : str
    shop : str
    tourism : str
    water : str
    waterway : str
    wetland : str

    def __init__(self,id,lat,long,amenity = None,boundary = None,bicycle = None,
                 bridge = None,building = None,name = None,natural = None,
                 population = None,railway = None,route = None,shop = None,
                 tourism = None,water = None,waterway = None,wetland = None):

        self.id = id
        self.lat = lat
        self.long = long
        self.amenity = amenity
        self.boundary = boundary
        self.bicycle = bicycle
        self.bridge = bridge
        self.building = building
        self.name = name
        self.natural = natural
        self.population = population
        self.railway = railway
        self.route = route
        self.shop = shop
        self.tourism = tourism
        self.water = water
        self.waterway = waterway
        self.wetland = wetland
        
    
        

class CrimeGraph(Dataset):
    def __init__(self, root = None, transform = None, pre_transform = None, pre_filter = None, log = True, force_reload = False):
        super().__init__(root, transform, pre_transform, pre_filter, log, force_reload)

    



