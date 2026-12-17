import os
from dotenv import load_dotenv

load_dotenv()

#MONGO
MONGO_PORT=os.getenv("MONGO_PORT",27017)
MONGO_DOMAIN=os.getenv("MONGO_DOMAIN","localhost")
MONGO_USERNAME=os.getenv("MONGO_USERNAME","mongo-user")
MONGO_PASSWORD=os.getenv("MONGO_PASSWORD","mongo-password")
MONGO_DB=os.getenv("MONGO_DB","lestounes")
MONGO_AUTHSOURCE=os.getenv("MONGO_AUTHSOURCE","admin")
#Music Library
MUSIC_ROOT=os.getenv("MUSIC_ROOT","./music")
#Heatmap settings
HEATMAP_NUMBER_OF_MEASUREMENTS=int(os.getenv("HEATMAP_NUMBER_OF_MEASUREMENTS",20))